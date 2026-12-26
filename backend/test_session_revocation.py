import secrets, sqlite3, subprocess, sys, tempfile, unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from auth import Accounts, ROLES
from server import Store

class SessionRevocationTests(unittest.TestCase):
    def command(self,path,*args):
        return subprocess.run([sys.executable,str(Path(__file__).with_name('manage_users.py')),'--db',str(path),*args],capture_output=True,text=True,timeout=30)

    def test_cli_revokes_every_role_and_duplicate_login_preserving_accounts_and_study_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'fictional # č.sqlite3';store=Store(path)
            try:
                accounts=Accounts(store);passwords={r:secrets.token_urlsafe(32) for r in ROLES}
                users={r:accounts.create_user('fixture-'+str(i),'Fictional '+r,r,passwords[r]) for i,r in enumerate(ROLES)}
                sessions=[accounts.login(u['username'],passwords[r]) for r,u in users.items()]
                sessions.append(accounts.login(users['coordinator']['username'],passwords['coordinator']))
                accounts.create_user('inactive-fixture','Fictional inactive','reviewer-a',secrets.token_urlsafe(32))
                accounts.disable('inactive-fixture')
                with patch.object(store,'event',side_effect=RuntimeError('Fictional audit failure')):
                    with self.assertRaises(RuntimeError):accounts.revoke_all_sessions()
                self.assertEqual(store.db.execute('SELECT count(*) FROM auth_sessions').fetchone()[0],5)
                for session in sessions:self.assertIsNotNone(accounts.session(session['token']))
                store.create({'title':'Fictional revocation fixture','text':'Entirely fictional source for a local session revocation test.'})
                tables=('auth_users','documents','revisions')
                before={t:store.db.execute('SELECT * FROM '+t+' ORDER BY rowid').fetchall() for t in tables}
                for attempt,count in enumerate((5,0)):
                    result=self.command(path,'revoke-sessions','--all')
                    self.assertEqual(result.returncode,0,result.stdout+result.stderr)
                    self.assertIn('Opozvane sesije: '+str(count),result.stdout)
                    for secret in list(passwords.values())+[s[k] for s in sessions for k in ('token','csrf')]:
                        self.assertNotIn(secret,result.stdout+result.stderr)
                    self.assertEqual(store.db.execute('SELECT count(*) FROM auth_sessions').fetchone()[0],0)
                    for session in sessions:self.assertIsNone(accounts.session(session['token']))
                    self.assertEqual(sum(e['action']=='auth.sessions.revoked' for e in store.audit()),attempt+1)
                    for t,rows in before.items():self.assertEqual(store.db.execute('SELECT * FROM '+t+' ORDER BY rowid').fetchall(),rows)
                for r,u in users.items():
                    fresh=accounts.login(u['username'],passwords[r])
                    self.assertEqual(fresh['user']['id'],u['id']);self.assertEqual(fresh['user']['role'],r)
            finally:store.close()

    def test_explicit_all_and_existing_database_are_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing=Path(tmp)/'missing'/'db.sqlite3'
            self.assertNotEqual(self.command(missing,'revoke-sessions','--all').returncode,0)
            self.assertFalse(missing.parent.exists())
            path=Path(tmp)/'existing.sqlite3';store=Store(path)
            try:
                Accounts(store);audit=store.audit()
                self.assertNotEqual(self.command(path,'revoke-sessions').returncode,0)
                self.assertEqual(store.audit(),audit)
            finally:store.close()

    def test_incompatible_files_are_rejected_before_schema_or_content_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for kind in ('unrelated','no-accounts','wrong-columns','not-sqlite','empty-file'):
                with self.subTest(kind=kind):
                    path=Path(tmp)/(kind+'.sqlite3')
                    if kind=='unrelated':
                        with closing(sqlite3.connect(path)) as db:
                            db.execute('CREATE TABLE unrelated(value TEXT)')
                            db.execute('INSERT INTO unrelated VALUES (?)',('fictional sentinel',));db.commit()
                    elif kind in ('no-accounts','wrong-columns'):
                        store=Store(path)
                        try:
                            if kind=='wrong-columns':
                                Accounts(store)
                                store.db.execute('ALTER TABLE auth_sessions RENAME COLUMN csrf TO wrong_column');store.db.commit()
                        finally:store.close()
                    else:path.write_bytes(b'not a SQLite database' if kind=='not-sqlite' else b'')
                    before=path.read_bytes()
                    result=self.command(path,'revoke-sessions','--all')
                    self.assertNotEqual(result.returncode,0)
                    self.assertNotIn('Traceback',result.stderr)
                    self.assertEqual(path.read_bytes(),before)

if __name__=='__main__':unittest.main()
