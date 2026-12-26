"""Local pilot accounts using stdlib scrypt and opaque, revocable sessions.

This supports the loopback research server; it is not an internet deployment stack.
"""
import base64,copy,hashlib,hmac,re,secrets,time,uuid

ROLES=('coordinator','reviewer-a','reviewer-b','adjudicator')
COOKIE_NAME='pharma_session'
IDLE_SECONDS=30*60
ABSOLUTE_SECONDS=8*60*60
class AuthError(Exception):pass
class Forbidden(Exception):pass
class RateLimited(Exception):pass

def password_hash(password):
    if not isinstance(password,str) or not 15<=len(password)<=128:raise ValueError('Lozinka mora imati 15-128 znakova.')
    salt=secrets.token_bytes(16)
    derived=hashlib.scrypt(password.encode('utf-8'),salt=salt,n=131072,r=8,p=1,maxmem=256*1024*1024,dklen=32)
    return 'scrypt$131072$8$1$'+base64.b64encode(salt).decode()+'$'+base64.b64encode(derived).decode()
def password_matches(password,encoded):
    if not isinstance(password,str) or len(password)>128:return False
    try:
        kind,n,r,p,salt,digest=encoded.split('$')
        if (kind,n,r,p)!=('scrypt','131072','8','1'):return False
        salt=base64.b64decode(salt,validate=True);expected=base64.b64decode(digest,validate=True)
        if len(salt)!=16 or len(expected)!=32:return False
        actual=hashlib.scrypt(password.encode('utf-8'),salt=salt,n=131072,r=8,p=1,maxmem=256*1024*1024,dklen=32)
        return hmac.compare_digest(actual,expected)
    except (ValueError,TypeError):return False
def token_hash(token):return hashlib.sha256(token.encode('ascii')).hexdigest()
def actor_name(user):
    suffix=f" (@{user['username']})"
    return user['display_name'][:100-len(suffix)].rstrip()+suffix
def public_user(row):return dict(zip(('id','username','display_name','role'),row[:4]))

class Accounts:
    def __init__(self,store,clock=time.time):
        self.store=store;self.clock=clock;self.failures={};self.global_failures=[]
        self.dummy=password_hash(secrets.token_urlsafe(32))
        with store.lock,store.db:
            store.db.executescript('''CREATE TABLE IF NOT EXISTS auth_users(
              id TEXT PRIMARY KEY,username TEXT UNIQUE NOT NULL,display_name TEXT NOT NULL,role TEXT NOT NULL,
              password_hash TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1);
              CREATE TABLE IF NOT EXISTS auth_sessions(
              token_hash TEXT PRIMARY KEY,user_id TEXT NOT NULL,csrf TEXT NOT NULL,created REAL NOT NULL,last_seen REAL NOT NULL);
              CREATE INDEX IF NOT EXISTS auth_sessions_user ON auth_sessions(user_id);''')
    def create_user(self,username,display_name,role,password):
        username=username.strip().lower() if isinstance(username,str) else ''
        if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{2,63}',username):raise ValueError('Korisničko ime: 3-64 mala slova, brojevi, tačka, crtica ili donja crta.')
        if not isinstance(display_name,str) or not 2<=len(display_name.strip())<=100:raise ValueError('Ime mora imati 2-100 znakova.')
        if role not in ROLES:raise ValueError('Nepoznata uloga.')
        encoded=password_hash(password);id=str(uuid.uuid4())
        with self.store.lock,self.store.db:
            self.store.db.execute('INSERT INTO auth_users VALUES(?,?,?,?,?,1)',(id,username,display_name.strip(),role,encoded))
        return {'id':id,'username':username,'display_name':display_name.strip(),'role':role}
    def list_users(self):
        with self.store.lock:return [dict(zip(('id','username','display_name','role','active'),r)) for r in self.store.db.execute('SELECT id,username,display_name,role,active FROM auth_users ORDER BY username')]
    def set_password(self,username,password):
        encoded=password_hash(password)
        with self.store.lock,self.store.db:
            row=self.store.db.execute('SELECT id FROM auth_users WHERE username=?',(username.strip().lower(),)).fetchone()
            if not row:raise ValueError('Nalog nije pronađen.')
            self.store.db.execute('UPDATE auth_users SET password_hash=? WHERE id=?',(encoded,row[0]))
            self.store.db.execute('DELETE FROM auth_sessions WHERE user_id=?',(row[0],))
    def disable(self,username):
        with self.store.lock,self.store.db:
            row=self.store.db.execute('SELECT id FROM auth_users WHERE username=?',(username.strip().lower(),)).fetchone()
            if not row:raise ValueError('Nalog nije pronađen.')
            self.store.db.execute('UPDATE auth_users SET active=0 WHERE id=?',(row[0],))
            self.store.db.execute('DELETE FROM auth_sessions WHERE user_id=?',(row[0],))
    def login(self,username,password):
        if not isinstance(username,str) or len(username)>64 or not isinstance(password,str) or len(password)>128:raise AuthError('Neispravno korisničko ime ili lozinka.')
        username=username.strip().lower();at=self.clock()
        with self.store.lock,self.store.db:
            self.failures={key:[t for t in times if at-t<300] for key,times in self.failures.items() if any(at-t<300 for t in times)}
            self.global_failures=[t for t in self.global_failures if at-t<300]
            if len(self.failures.get(username,[]))>=5 or len(self.global_failures)>=30:raise RateLimited('Previše neuspešnih pokušaja. Pokušaj kasnije.')
            row=self.store.db.execute('SELECT id,username,display_name,role,password_hash,active FROM auth_users WHERE username=?',(username,)).fetchone()
            matches=password_matches(password,row[4] if row else self.dummy)
            if not row or not row[5] or not matches:
                self.failures.setdefault(username,[]).append(at);self.global_failures.append(at)
                raise AuthError('Neispravno korisničko ime ili lozinka.')
            self.failures.pop(username,None)
            token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(32)
            self.store.db.execute('DELETE FROM auth_sessions WHERE created<=? OR last_seen<=?',(at-ABSOLUTE_SECONDS,at-IDLE_SECONDS))
            self.store.db.execute('INSERT INTO auth_sessions VALUES(?,?,?,?,?)',(token_hash(token),row[0],csrf,at,at))
            user=public_user(row);self.store.event('auth.login',actor=actor_name(user))
            return {'user':user,'csrf':csrf,'token':token,'expiresAt':at+ABSOLUTE_SECONDS}
    def session(self,token):
        if not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43}',token):return None
        with self.store.lock,self.store.db:
            row=self.store.db.execute('''SELECT u.id,u.username,u.display_name,u.role,s.csrf,s.created,s.last_seen,u.active
              FROM auth_sessions s JOIN auth_users u ON s.user_id=u.id WHERE s.token_hash=?''',(token_hash(token),)).fetchone()
            if not row:return None
            at=self.clock()
            if not row[7] or at-row[5]>=ABSOLUTE_SECONDS or at-row[6]>=IDLE_SECONDS:
                self.store.db.execute('DELETE FROM auth_sessions WHERE token_hash=?',(token_hash(token),));return None
            self.store.db.execute('UPDATE auth_sessions SET last_seen=? WHERE token_hash=?',(at,token_hash(token)))
            return {'user':public_user(row),'csrf':row[4],'expiresAt':row[5]+ABSOLUTE_SECONDS}
    def logout(self,token):
        if isinstance(token,str) and re.fullmatch(r'[A-Za-z0-9_-]{43}',token):
            with self.store.lock,self.store.db:self.store.db.execute('DELETE FROM auth_sessions WHERE token_hash=?',(token_hash(token),))

    def revoke_all_sessions(self):
        """Explicit host-admin action; does not change credentials or activation."""
        with self.store.lock,self.store.db:
            count=self.store.db.execute('DELETE FROM auth_sessions').rowcount
            self.store.event('auth.sessions.revoked',detail='Sesije: '+str(count),actor='Lokalni administrator')
            return count

def authorize_pilot(user,command,doc):
    role=user['role'];kind=command.get('type')
    allowed=(role=='reviewer-a' and kind=='submit' and command.get('slot')=='A') or (role=='reviewer-b' and kind=='submit' and command.get('slot')=='B') or (role=='adjudicator' and kind=='adjudicate') or (role=='coordinator' and kind=='new-round')
    if not allowed:raise Forbidden('Ova pilot radnja nije dozvoljena za tvoju ulogu.')
    p=doc.get('pilot',{});reviews=p.get('reviews',{})
    if kind!='new-round' and any(not v.get('userId') for v in reviews.values()):raise Forbidden('Ovaj krug sadrži ranije procene bez naloga. Koordinator treba da pokrene novi krug.')
    if kind=='submit':
        other=reviews.get('B' if command['slot']=='A' else 'A',{})
        if other.get('userId')==user['id']:raise Forbidden('Isti nalog ne može predati obe procene.')
    if kind=='adjudicate' and any(v.get('userId')==user['id'] for v in reviews.values()):raise Forbidden('Usaglašavanje zahteva drugi nalog.')
    return {**command,'reviewer':actor_name(user)}

def project_document(doc,user):
    if user['role']=='coordinator':return copy.deepcopy(doc)
    safe={key:copy.deepcopy(doc[key]) for key in ('id','title','source','text','language','synthetic','status','version','createdAt','updatedAt')}
    safe.update(category='U',fields={},reviewer='',notes='',reviewConfirmed=False,analysisSource='manual')
    p=doc.get('pilot')
    if p:
        reviews=p['reviews'];paired=bool(reviews.get('A') and reviews.get('B'))
        slot={'reviewer-a':'A','reviewer-b':'B'}.get(user['role'])
        visible=reviews if paired else ({slot:reviews[slot]} if slot in reviews else {})
        safe['pilot']={'round':p['round'],'reviews':copy.deepcopy(visible),'adjudication':copy.deepcopy(p['adjudication']) if paired else None,
          'history':copy.deepcopy(p['history']) if paired else [],'historyCount':len(p['history']),'legacy':any(not v.get('userId') for v in reviews.values()),'submitted':{k:k in reviews for k in ('A','B')}}
    return safe
