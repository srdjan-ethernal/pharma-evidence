import copy,http.cookiejar,json,tempfile,threading,time,unittest,urllib.request,urllib.error,uuid
from pathlib import Path
from auth import Accounts,AuthError,RateLimited,password_hash,password_matches,project_document,actor_name,IDLE_SECONDS,ABSOLUTE_SECONDS
from server import Store,create_server

PASSWORD='Only for isolated tests 2026!'
class ActorTests(unittest.TestCase):
    def test_valid_long_account_names_fit_reviewer_fields_without_losing_username(self):
        user={'username':'r'*64,'display_name':'Researcher '*9+'Name'}
        label=actor_name(user);self.assertLessEqual(len(label),100);self.assertTrue(label.endswith(' (@'+'r'*64+')'))

class AccountTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'accounts.sqlite3');self.at=[1000.0]
        self.accounts=Accounts(self.store,clock=lambda:self.at[0]);self.user=self.accounts.create_user('researcher','Researcher','reviewer-a',PASSWORD)
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def test_passwords_use_independent_salts_and_verify_without_storing_plaintext(self):
        first=self.store.db.execute('SELECT password_hash FROM auth_users').fetchone()[0];second=password_hash(PASSWORD)
        self.assertNotEqual(first,second);self.assertNotIn(PASSWORD,first);self.assertTrue(password_matches(PASSWORD,first));self.assertFalse(password_matches('incorrect',first))
        with self.assertRaises(ValueError):self.accounts.create_user('short','Short','coordinator','short')
    def test_sessions_expire_at_idle_and_absolute_deadlines_and_store_only_token_hash(self):
        login=self.accounts.login('researcher',PASSWORD);token=login['token']
        self.assertNotEqual(token,self.store.db.execute('SELECT token_hash FROM auth_sessions').fetchone()[0]);self.assertIsNotNone(self.accounts.session(token))
        self.at[0]+=IDLE_SECONDS;self.assertIsNone(self.accounts.session(token))
        login=self.accounts.login('researcher',PASSWORD);start=self.at[0]
        for offset in range(1700,ABSOLUTE_SECONDS,1700):self.at[0]=start+offset;self.assertIsNotNone(self.accounts.session(login['token']))
        self.at[0]=start+ABSOLUTE_SECONDS;self.assertIsNone(self.accounts.session(login['token']))
    def test_password_change_disable_and_logout_revoke_sessions(self):
        first=self.accounts.login('researcher',PASSWORD);self.accounts.set_password('researcher','Another isolated passphrase!')
        self.assertIsNone(self.accounts.session(first['token']))
        second=self.accounts.login('researcher','Another isolated passphrase!');self.accounts.logout(second['token']);self.assertIsNone(self.accounts.session(second['token']))
        third=self.accounts.login('researcher','Another isolated passphrase!');self.accounts.disable('researcher');self.assertIsNone(self.accounts.session(third['token']))
        with self.assertRaises(AuthError):self.accounts.login('researcher','Another isolated passphrase!')
    def test_failed_login_limit_and_generic_errors(self):
        for _ in range(5):
            with self.assertRaises(AuthError) as failure:self.accounts.login('researcher','incorrect')
        message=str(failure.exception)
        with self.assertRaises(RateLimited):self.accounts.login('researcher',PASSWORD)
        self.at[0]+=301
        self.assertIsNotNone(self.accounts.login('researcher',PASSWORD)['user'])
        with self.assertRaises(AuthError) as missing:self.accounts.login('not-a-user','incorrect')
        self.assertEqual(message,str(missing.exception))
    def test_projection_withholds_partner_old_rounds_and_working_annotations(self):
        doc={'id':'doc','title':'Source','source':'Fiction','text':'A fictional source for testing.','language':'en','synthetic':True,'status':'review','version':2,'createdAt':'2026-12-23T00:00:00Z','updatedAt':'2026-12-23T00:00:00Z',
          'category':'P','fields':{'drug':{'value':'SECRET_FIELD'}},'notes':'SECRET_MAIN','reviewer':'SECRET_MAIN_REVIEWER','restoredFrom':{'category':'SECRET_REFERENCE'},
          'pilot':{'round':2,'reviews':{'A':{'reviewer':'A','category':'P','notes':'SECRET_A','userId':'a'}},'adjudication':None,'history':[{'reviews':{'A':{'notes':'SECRET_OLD'}}}]}}
        b=project_document(doc,{'role':'reviewer-b'});encoded=json.dumps(b)
        for secret in ('SECRET_FIELD','SECRET_MAIN','SECRET_A','SECRET_OLD','SECRET_REFERENCE'):self.assertNotIn(secret,encoded)
        self.assertEqual(b['category'],'U');self.assertEqual(b['pilot']['reviews'],{});self.assertTrue(b['pilot']['submitted']['A'])
        doc['pilot']['reviews']['B']={'reviewer':'B','category':'N','notes':'B rationale','userId':'b'}
        paired=project_document(doc,{'role':'reviewer-b'});self.assertEqual(paired['pilot']['reviews']['A']['notes'],'SECRET_A');self.assertEqual(paired['fields'],{})
        self.assertEqual(project_document(doc,{'role':'coordinator'}),doc)

class AuthAPItests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.http=create_server(0,Path(cls.tmp.name)/'api.sqlite3',seed=False,auth_required=True)
        for username,role in [('coord','coordinator'),('rater-a','reviewer-a'),('rater-b','reviewer-b'),('judge','adjudicator')]:cls.http.accounts.create_user(username,username.title(),role,PASSWORD)
        cls.base=f'http://127.0.0.1:{cls.http.server_port}';threading.Thread(target=cls.http.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls):cls.http.shutdown();cls.http.server_close();cls.http.store.close();cls.tmp.cleanup()
    def client(self,username=None):
        client={'opener':urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())),'csrf':None,'user':None}
        if username:
            status,body,headers=self.request(client,'/api/auth/login','POST',{'username':username,'password':PASSWORD})
            self.assertEqual(status,200);client.update(csrf=body['csrf'],user=body['user'],cookie=headers['Set-Cookie'])
        return client
    def request(self,client,path,method='GET',data=None,csrf=True,extra=None):
        headers={'Content-Type':'application/json','X-Pharma-Request':'1'}
        if csrf and client.get('csrf'):headers['X-Pharma-CSRF']=client['csrf']
        headers.update(extra or {})
        req=urllib.request.Request(self.base+path,None if data is None else json.dumps(data).encode(),headers,method=method)
        try:
            with client['opener'].open(req) as response:return response.status,json.load(response),response.headers
        except urllib.error.HTTPError as ex:return ex.code,json.load(ex),ex.headers
    def document(self):
        coord=self.client('coord');identifier=str(uuid.uuid4())
        status,doc,_=self.request(coord,'/api/documents','POST',{'title':'Fictional '+identifier,'text':'A fictional laboratory source for this isolated workflow '+identifier})
        self.assertEqual(status,201);return coord,doc
    def vote(self,doc,slot):return {'type':'submit','version':doc['version'],'slot':slot,'reviewer':'FORGED NAME','category':'P' if slot=='A' else 'N','notes':'SECRET_A rationale for a fictional source.' if slot=='A' else 'Second independent category rationale.','confirmed':True}
    def test_anonymous_private_reads_require_auth_and_health_does_not_expose_data(self):
        anonymous=self.client();self.assertEqual(self.request(anonymous,'/api/documents')[0],401);self.assertEqual(self.request(anonymous,'/api/audit')[0],401)
        status,health,_=self.request(anonymous,'/api/health');self.assertEqual(status,200);self.assertTrue(health['authRequired']);self.assertFalse(health['modelConfigured'])
    def test_csrf_and_non_coordinator_operations_are_enforced(self):
        coord,doc=self.document();a=self.client('rater-a')
        self.assertEqual(self.request(a,'/api/documents/'+doc['id']+'/pilot','POST',self.vote(doc,'A'),csrf=False)[0],403)
        for path,data in [('/api/documents',{}),('/api/workspace/restore',{}),('/api/audit/export',{'action':'export.json'}),('/api/documents/'+doc['id']+'/reopen',{}),('/api/documents/'+doc['id']+'/analyze',{})]:self.assertEqual(self.request(a,path,'POST',data)[0],403)
        self.assertEqual(self.request(a,'/api/audit')[0],403)
        self.assertEqual(self.request(a,'/api/audit/export','POST',{'action':'export.pilot.summary.csv'})[0],403)
        self.assertEqual(self.request(coord,'/api/audit/export','POST',{'action':'export.pilot.summary.csv'})[0],200)
        events=self.request(coord,'/api/audit')[1]
        self.assertTrue(any(e['action']=='export.pilot.summary.csv' and '@coord' in e['actor'] for e in events))
        self.assertEqual(self.request(coord,'/api/documents','POST',{},extra={'Origin':'https://untrusted.example'})[0],400)
    def test_roles_bind_actor_and_peer_content_is_absent_before_both_submissions(self):
        coord,doc=self.document();a=self.client('rater-a');b=self.client('rater-b');judge=self.client('judge')
        endpoint='/api/documents/'+doc['id']+'/pilot'
        self.assertEqual(self.request(a,endpoint,'POST',self.vote(doc,'B'))[0],403)
        self.assertEqual(self.request(coord,endpoint,'POST',self.vote(doc,'A'))[0],403)
        status,first,_=self.request(a,endpoint,'POST',self.vote(doc,'A'));self.assertEqual(status,200)
        self.assertEqual(first['pilot']['reviews']['A']['userId'],a['user']['id']);self.assertNotEqual(first['pilot']['reviews']['A']['reviewer'],'FORGED NAME')
        status,docs,_=self.request(b,'/api/documents');visible=next(d for d in docs if d['id']==doc['id']);self.assertNotIn('SECRET_A',json.dumps(visible));self.assertNotIn('A',visible['pilot']['reviews'])
        _,waiting,_=self.request(judge,'/api/documents');self.assertEqual(next(d for d in waiting if d['id']==doc['id'])['pilot']['reviews'],{})
        status,paired,_=self.request(b,endpoint,'POST',self.vote(visible,'B'));self.assertEqual(status,200);self.assertIn('SECRET_A',paired['pilot']['reviews']['A']['notes'])
        command={'type':'adjudicate','version':paired['version'],'reviewer':'FORGED','category':'N','reason':'A source-based explanation of the final category.','confirmed':True}
        self.assertEqual(self.request(a,endpoint,'POST',command)[0],403)
        status,final,_=self.request(judge,endpoint,'POST',command);self.assertEqual(status,200);self.assertEqual(final['pilot']['adjudication']['userId'],judge['user']['id'])
        status,_,_=self.request(coord,endpoint,'POST',{'type':'new-round','version':final['version'],'reviewer':'FORGED','reason':'Repeat the round after a protocol clarification.','confirmed':True});self.assertEqual(status,200)
        _,docs,_=self.request(b,'/api/documents');next_round=next(d for d in docs if d['id']==doc['id']);self.assertEqual(next_round['pilot']['history'],[]);self.assertNotIn('SECRET_A',json.dumps(next_round))
    def test_logout_revokes_the_cookie_session_for_reviewer(self):
        a=self.client('rater-a');self.assertIn('HttpOnly',a['cookie']);self.assertIn('SameSite=Strict',a['cookie']);self.assertIn('Path=/api',a['cookie'])
        self.assertEqual(self.request(a,'/api/auth/logout','POST',{})[0],200);self.assertEqual(self.request(a,'/api/documents')[0],401)
    def test_legacy_assessments_require_a_new_account_bound_round(self):
        coord,doc=self.document();legacy=self.http.store.pilot_action(doc['id'],self.vote(doc,'A'));b=self.client('rater-b');endpoint='/api/documents/'+doc['id']+'/pilot'
        self.assertEqual(self.request(b,endpoint,'POST',self.vote(legacy,'B'))[0],403)
        status,new,_=self.request(coord,endpoint,'POST',{'type':'new-round','version':legacy['version'],'reviewer':'ignored','reason':'Migrate self-declared assessments to account-bound review.','confirmed':True});self.assertEqual(status,200)
        status,saved,_=self.request(b,endpoint,'POST',self.vote(new,'B'));self.assertEqual(status,200);self.assertEqual(saved['pilot']['reviews']['B']['userId'],b['user']['id'])

if __name__=='__main__':unittest.main()
