import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from auth_rehearsal import main

class AuthRehearsalTests(unittest.TestCase):
    def test_real_http_login_roles_and_revocation_rehearsal(self):
        script=Path(__file__).with_name('auth_rehearsal.py')
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'summary.json';result=subprocess.run([sys.executable,str(script),'--output',str(output)],capture_output=True,text=True,timeout=120)
            self.assertEqual(result.returncode,0,result.stderr);summary=json.loads(result.stdout)
            self.assertTrue(summary['authenticatedHttpTested']);self.assertFalse(summary['browserTested']);self.assertFalse(summary['realModelUsed'])
            self.assertFalse(summary['credentialsExported']);self.assertFalse(summary['persistentAccountsCreated']);self.assertGreaterEqual(summary['checksPassed'],40)
            self.assertTrue(all(c['passed'] for c in summary['checks']));self.assertEqual(json.loads(output.read_text()),summary)
            for forbidden in ('csrf','Set-Cookie','token','password_hash','SYNTHETIC_A_ONLY_MARKER','FORGED CLIENT ACTOR'):self.assertNotIn(forbidden,json.dumps(summary))
            self.assertEqual(len(list(Path(tmp).iterdir())),1)
    def test_existing_summary_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'existing.json';path.write_text('Keep this file')
            self.assertEqual(main(['--output',str(path)]),1);self.assertEqual(path.read_text(),'Keep this file')

if __name__=='__main__':unittest.main(verbosity=2)
