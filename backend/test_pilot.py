import tempfile,unittest
from pathlib import Path
from server import Store,ValidationError,ConflictError
import test_server as base_tests

class PilotStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'pilot.sqlite3')
        self.doc=self.store.create({'title':'Pilot fictional document','text':'A synthetic laboratory example with no clinical participants or events.'})
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def vote(self,doc,slot,reviewer,category='N'):
        return self.store.pilot_action(doc['id'],{'type':'submit','version':doc['version'],'slot':slot,'reviewer':reviewer,'category':category,'notes':'Independent category assessment of the source.','confirmed':True})
    def test_votes_adjudication_and_restart_retain_history_and_actor(self):
        a=self.vote(self.doc,'A','One','P');b=self.vote(a,'B','Two','N')
        data={'type':'adjudicate','version':b['version'],'reviewer':'Third','category':'N','reason':'The source is synthetic and contains no clinical observations.','confirmed':True}
        final=self.store.pilot_action(b['id'],data)
        self.assertEqual(final['category'],'U');self.assertEqual(final['status'],'new');self.assertEqual(final['pilot']['adjudication']['category'],'N')
        next=self.store.pilot_action(final['id'],{'type':'new-round','version':final['version'],'reviewer':'Coordinator','reason':'Repeat after clarification of scope.','confirmed':True})
        self.assertEqual(next['pilot']['round'],2);self.assertEqual(next['pilot']['history'][0]['reviews']['A']['category'],'P')
        self.assertEqual(next['pilot']['reviews'],{})
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],5)
        self.assertIn('Third',[event['actor'] for event in self.store.audit()])
    def test_repeat_name_locked_vote_and_stale_version_do_not_write(self):
        a=self.vote(self.doc,'A','One')
        with self.assertRaises(ConflictError):self.vote(self.doc,'B','Two')
        with self.assertRaises(ValidationError):self.vote(a,'B',' ONE ')
        with self.assertRaises(ValidationError):self.vote(a,'A','Different')
        self.assertEqual(self.store.get(a['id'])['version'],2)
    def test_adjudication_requires_third_name_and_final_category(self):
        a=self.vote(self.doc,'A','One');b=self.vote(a,'B','Two')
        data={'type':'adjudicate','version':b['version'],'reviewer':'One','category':'N','reason':'Long enough documented reasoning for the assessment.','confirmed':True}
        with self.assertRaises(ValidationError):self.store.pilot_action(b['id'],data)
        data.update(reviewer='Third',category='U')
        with self.assertRaises(ValidationError):self.store.pilot_action(b['id'],data)
        self.assertEqual(self.store.get(b['id'])['version'],3)
    def test_normal_update_cannot_inject_pilot_data_and_approved_records_are_locked(self):
        data=dict(self.doc,category='N',reviewer='Final researcher',reviewConfirmed=True,approve=True,pilot={'fake':True})
        approved=self.store.update(data['id'],data);self.assertNotIn('pilot',approved)
        with self.assertRaises(ValidationError):self.vote(approved,'A','One')

class PilotAPItests(unittest.TestCase):
    setUp=base_tests.APItests.setUp
    tearDown=base_tests.APItests.tearDown
    request=base_tests.APItests.request
    def test_pilot_endpoint_uses_versions_and_keeps_other_slot(self):
        _,doc=self.request('/api/documents','POST',{'title':'Pilot','text':'A fictional narrative used solely for application testing.'})
        data={'type':'submit','version':doc['version'],'slot':'A','reviewer':'One','category':'P','notes':'First independent assessment.','confirmed':True}
        status,a=self.request('/api/documents/'+doc['id']+'/pilot','POST',data);self.assertEqual(status,200)
        data.update(slot='B',reviewer='Two')
        self.assertEqual(self.request('/api/documents/'+doc['id']+'/pilot','POST',data)[0],409)
        data['version']=a['version'];status,b=self.request('/api/documents/'+doc['id']+'/pilot','POST',data)
        self.assertEqual(status,200);self.assertEqual(len(b['pilot']['reviews']),2)
        self.assertEqual(self.request('/api/audit/export','POST',{'action':'export.pilot.csv'})[0],200)

if __name__=='__main__':unittest.main()
