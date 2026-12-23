import copy, tempfile, unittest
from pathlib import Path
from server import Store,ValidationError,ConflictError
import test_server as base_tests

class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'restore.sqlite3')
        self.doc=self.store.create({'title':'Original','source':'10.1234/original','text':'A fictional narrative about a tablet in a laboratory experiment.'})
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def backup(self,*docs):return {'schemaVersion':1,'docs':list(docs),'audit':[{'action':'forged.approval'}]}
    def clone(self,id):
        doc=copy.deepcopy(self.doc);doc['id']=id;return doc
    def test_restore_requires_confirmation_and_repeats_without_overwriting(self):
        doc=self.clone('restore-a');doc.update(status='approved',category='N',reviewer='Old reviewer',version=8,reviewConfirmed=True)
        data={'backup':self.backup(doc),'confirmed':True}
        self.assertEqual(self.store.preview_restore(data['backup'])['added'],1)
        with self.assertRaises(ValidationError):self.store.restore({'backup':data['backup']})
        self.assertEqual(self.store.restore(data)['added'],1)
        saved=self.store.get(doc['id']);self.assertEqual(saved['status'],'review');self.assertFalse(saved['reviewConfirmed'])
        self.assertEqual(saved['restoredFrom']['reviewer'],'Old reviewer');self.assertEqual(saved['reviewer'],'')
        self.assertEqual(self.store.restore(data)['skipped'],1)
        doc['text']+=' Changed source.'
        self.assertEqual(len(self.store.restore(data)['conflicts']),1)
        self.assertNotIn('Changed source.',self.store.get(doc['id'])['text'])
        self.assertNotIn('forged.approval',[e['action'] for e in self.store.audit()])
    def test_bad_record_rejects_whole_batch(self):
        a=self.clone('restore-a');b=self.clone('restore-b');b['fields']['drug']={'value':'invented','evidence':'absent quote'}
        with self.assertRaises(ValidationError):self.store.restore({'backup':self.backup(a,b),'confirmed':True})
        self.assertEqual(len(self.store.all()),1)
        with self.assertRaises(ValidationError):self.store.preview_restore(self.backup(a,a))
    def test_write_failure_rolls_back_documents_revisions_and_events(self):
        original=self.store._write;count=0
        def fail_second(doc):
            nonlocal count
            count+=1
            if count==2:raise RuntimeError('Simulated storage failure')
            original(doc)
        self.store._write=fail_second
        with self.assertRaises(RuntimeError):self.store.restore({'backup':self.backup(self.clone('restore-a'),self.clone('restore-b')),'confirmed':True})
        self.assertEqual(len(self.store.all()),1)
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],1)
        self.assertEqual(len(self.store.audit()),1)
    def test_duplicate_check_is_enforced_in_store_and_explicit_override_is_recorded(self):
        data={'title':'Another title','source':'https://doi.org/10.1234/ORIGINAL','text':'A completely different fictional text for this separate import.'}
        with self.assertRaises(ConflictError):self.store.create(data)
        data['allowDuplicate']=True;self.store.create(data)
        self.assertEqual(len(self.store.all()),2)
        self.assertTrue(any('duplikat' in e['detail'] for e in self.store.audit()))

class RestoreAPItests(unittest.TestCase):
    setUp=base_tests.APItests.setUp
    tearDown=base_tests.APItests.tearDown
    request=base_tests.APItests.request
    def test_preview_then_confirmed_import_and_invalid_payload(self):
        _,doc=self.request('/api/documents','POST',{'title':'Fictional','text':'This is a fictional source with enough text for a backup.'})
        doc['id']='restored-api';doc['status']='approved';doc['reviewer']='Previous';doc['reviewConfirmed']=True
        backup={'schemaVersion':1,'docs':[doc]}
        status,plan=self.request('/api/workspace/restore/preview','POST',{'backup':backup})
        self.assertEqual(status,200);self.assertEqual(plan['added'],1);self.assertEqual(len(self.http.store.all()),1)
        self.assertEqual(self.request('/api/workspace/restore','POST',{'backup':backup})[0],400)
        status,plan=self.request('/api/workspace/restore','POST',{'backup':backup,'confirmed':True})
        self.assertEqual(status,200);self.assertEqual(plan['added'],1)
        self.assertEqual(self.http.store.get('restored-api')['status'],'review')
        self.assertEqual(self.request('/api/workspace/restore/preview','POST',{'backup':{'schemaVersion':9,'docs':[]}})[0],400)

if __name__=='__main__':unittest.main()
