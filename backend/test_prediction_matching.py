import copy,json,tempfile,unittest,uuid
from pathlib import Path
from evaluation import freeze,digest
import test_evaluation as fixtures
from prediction_matching import match_predictions,main

class MatchingTests(unittest.TestCase):
    def setUp(self):
        # Reuse fictional corpus construction, without inheriting its test methods.
        self.fixture=fixtures.EvaluationTests();self.fixture.setUp();self.reference=self.fixture.backup
        self.manifest=self.fixture.manifest();self.predictions=copy.deepcopy(self.reference)
        doc=self.predictions['docs'][0]
        doc['analysisRun']={'schemaVersion':1,'kind':'model','runId':str(uuid.uuid4()),'inputSha256':digest(doc['text']),'inputCharacters':len(doc['text']),'inputDocumentVersion':1,
          'startedAt':'2026-12-25T08:01:00Z','completedAt':'2026-12-25T08:02:00Z','promptSha256':'a'*64,'promptVersion':'pv-extraction-v1','adapterVersion':'0.6.0',
          'requestedModel':'mock-model','reportedModel':None,'declaredRevision':'mock-revision','declaredQuantization':'mock-bf16','declaredRuntime':'mock-runtime',
          'parameters':{'temperature':0,'max_tokens':2400},'prediction':{'category':'U','warnings':['Fictional structural warning'],
          'fields':{k:{'value':'','evidence':''} for k in doc['fields']}}}
    def tearDown(self):self.fixture.tearDown()
    def report(self):return match_predictions(self.reference,self.manifest,self.predictions)
    def test_uses_original_prediction_and_keeps_abstentions_in_coverage(self):
        self.predictions['docs'][0]['category']='P';r=self.report();self.assertEqual(r['records'][0]['predictionCategory'],'U');self.assertEqual(r['counts']['test'],{'total':1,'matched':1,'excluded':0,'abstentions':1})
        self.assertFalse(r['modelAccuracyMeasured'])
        for marker in ('PRIVATE_SOURCE','PRIVATE_TITLE','PRIVATE_RATIONALE','PRIVATE_NAME'):self.assertNotIn(marker,json.dumps(r))
    def test_missing_document_run_and_source_mismatch_have_explicit_exclusions(self):
        original=copy.deepcopy(self.predictions)
        for expected,mutate in [('missing_prediction_document',lambda p:p.update(docs=[])),('missing_run',lambda p:p['docs'][0].pop('analysisRun')),('source_mismatch',lambda p:p['docs'][0].update(text=p['docs'][0]['text']+' Changed.'))]:
            self.predictions=copy.deepcopy(original);mutate(self.predictions);r=self.report();self.assertEqual(r['exclusionCounts'],{expected:1});self.assertEqual(r['counts']['test']['matched'],0)
    def test_missing_configuration_and_invalid_run_are_not_silently_accepted(self):
        run=self.predictions['docs'][0]['analysisRun'];run['declaredRevision']=None;self.assertEqual(self.report()['records'][0]['reason'],'incomplete_configuration')
        run['declaredRevision']='mock';run['inputSha256']='b'*64;self.assertEqual(self.report()['records'][0]['reason'],'invalid_run')
        run['inputSha256']=self.manifest['records'][0]['inputSha256'];run['prediction']['category']='P';self.assertEqual(self.report()['records'][0]['reason'],'invalid_run')
    def test_changed_frozen_reference_aborts_report(self):
        self.reference['docs'][0]['pilot']['adjudication']['category']='P'
        with self.assertRaises(ValueError):self.report()
    def add_record(self):
        ref=copy.deepcopy(self.reference['docs'][0]);ref['id']='second-record';self.reference['docs'].append(ref)
        pred=copy.deepcopy(self.predictions['docs'][0]);pred['id']=ref['id'];pred['analysisRun']['runId']=str(uuid.uuid4());self.predictions['docs'].append(pred)
        self.manifest=freeze(self.reference,{d['id']:'test' for d in self.reference['docs']},'pilot-protocol-v1')
    def test_mixed_configurations_and_reused_run_ids_abort(self):
        self.add_record();self.predictions['docs'][1]['analysisRun']['parameters']['temperature']=1
        with self.assertRaises(ValueError):self.report()
        self.predictions['docs'][1]['analysisRun']=copy.deepcopy(self.predictions['docs'][0]['analysisRun'])
        with self.assertRaises(ValueError):self.report()
    def test_unknown_prediction_documents_are_counted_separately(self):
        extra=copy.deepcopy(self.predictions['docs'][0]);extra['id']='not-in-manifest';self.predictions['docs'].append(extra)
        r=self.report();self.assertEqual(r['extraPredictionIds'],['not-in-manifest']);self.assertEqual(r['counts']['test']['total'],1)
    def test_invalid_evidence_and_sampling_values_are_excluded(self):
        run=self.predictions['docs'][0]['analysisRun'];run['prediction']['fields']['drug']={'value':'Invented','evidence':'ABSENT_QUOTE'}
        self.assertEqual(self.report()['records'][0]['reason'],'invalid_run');run['prediction']['fields']['drug']={'value':'','evidence':''}
        run['parameters']['temperature']=float('nan');self.assertEqual(self.report()['records'][0]['reason'],'invalid_run')
    def test_cli_writes_only_a_new_report(self):
        root=self.fixture.root;paths={name:root/(name+'.json') for name in ('reference','manifest','predictions','output')}
        for name,value in [('reference',self.reference),('manifest',self.manifest),('predictions',self.predictions)]:paths[name].write_text(json.dumps(value),encoding='utf-8')
        args=['--reference-workspace',str(paths['reference']),'--manifest',str(paths['manifest']),'--predictions',str(paths['predictions']),'--output',str(paths['output'])]
        self.assertEqual(main(args),0);original=paths['output'].read_bytes();self.assertEqual(main(args),1);self.assertEqual(paths['output'].read_bytes(),original)

if __name__=='__main__':unittest.main(verbosity=2)
