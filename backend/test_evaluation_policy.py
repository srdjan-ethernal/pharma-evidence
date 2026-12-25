import copy,json,unittest,uuid
import test_prediction_matching as fixtures
from evaluation import freeze,digest
from evaluation_policy import policy_report,main,validate_policy

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.fixture=fixtures.MatchingTests();self.fixture.setUp()
        self.reference=self.fixture.reference;self.manifest=self.fixture.manifest;self.predictions=self.fixture.predictions
        self.policy={'schemaVersion':1,'label':'software-test-policy','protocol':self.manifest['protocol'],'manifestSha256':digest(self.manifest),
          'partitions':['test'],'positiveCategories':['P','S'],'minimumDecidedCoverage':1,'abstentions':'separate','missing':'separate'}
    def tearDown(self):self.fixture.tearDown()
    def report(self):return policy_report(self.reference,self.manifest,self.predictions,self.policy)
    def test_u_is_not_removed_from_denominator_or_reclassified(self):
        report=self.report();self.assertEqual(report['decidedCoverage'],{'numerator':0,'denominator':1,'value':0})
        self.assertEqual(report['categoryCounts']['N']['U'],1);self.assertEqual(report['counts']['matched'],1)
        self.assertEqual(report['status'],'insufficient_coverage');self.assertFalse(report['modelAccuracyMeasured'])
    def test_missing_run_is_separate_and_every_record_remains_counted(self):
        self.predictions['docs'][0].pop('analysisRun');r=self.report()
        self.assertEqual(r['categoryCounts']['N']['MISSING'],1);self.assertEqual(r['exclusionCounts'],{'missing_run':1});self.assertEqual(r['counts']['total'],1)
    def test_policy_mapping_is_explicit_and_changes_only_grouped_counts(self):
        run=self.predictions['docs'][0]['analysisRun'];run['prediction'].update(category='S',warnings=[])
        broad=self.report();self.policy['positiveCategories']=['P'];narrow=self.report()
        self.assertEqual(broad['categoryCounts'],narrow['categoryCounts']);self.assertEqual(broad['groupedCounts']['negative']['positive'],1)
        self.assertEqual(narrow['groupedCounts']['negative']['negative'],1);self.assertNotEqual(broad['policySha256'],narrow['policySha256'])
        self.assertEqual(broad['policy']['positiveCategories'],['P','S'])
    def test_empty_partition_has_no_numeric_coverage_and_cannot_pass(self):
        self.policy['partitions']=['development'];self.policy['minimumDecidedCoverage']=0;r=self.report()
        self.assertEqual(r['status'],'no_records');self.assertIsNone(r['decidedCoverage']['value']);self.assertEqual(r['counts']['omittedByPartition'],1)
    def test_invalid_or_unbound_policy_rejected(self):
        for key,value in [('manifestSha256','0'*64),('positiveCategories',[]),('positiveCategories',['N']),('partitions',['test','test']),('minimumDecidedCoverage',True),('minimumDecidedCoverage',float('nan')),('missing','exclude'),('abstentions','drop')]:
            p=copy.deepcopy(self.policy);p[key]=value
            with self.assertRaises(ValueError):validate_policy(p,self.manifest)
    def test_all_category_cells_reconcile_with_coverage_and_grouped_totals(self):
        base_ref=copy.deepcopy(self.reference['docs'][0]);base_pred=copy.deepcopy(self.predictions['docs'][0]);refs=[];preds=[]
        for expected in ('P','S','N'):
            for actual in ('P','S','N','U','MISSING'):
                ref=copy.deepcopy(base_ref);ref['id']=expected+'-'+actual;ref['pilot']['adjudication']['category']=expected;refs.append(ref)
                pred=copy.deepcopy(base_pred);pred['id']=ref['id'];pred['analysisRun']['runId']=str(uuid.uuid4())
                if actual=='MISSING':pred.pop('analysisRun')
                else:pred['analysisRun']['prediction'].update(category=actual,warnings=[])
                preds.append(pred)
        self.reference={'schemaVersion':1,'docs':refs};self.predictions={'schemaVersion':1,'docs':preds}
        self.manifest=freeze(self.reference,{r['id']:'test' for r in refs},self.policy['protocol']);self.policy['manifestSha256']=digest(self.manifest)
        r=self.report();self.assertEqual(r['counts']['total'],15);self.assertEqual(r['counts']['decided'],9);self.assertEqual(r['counts']['abstentions'],3);self.assertEqual(r['counts']['missing'],3)
        self.assertEqual(r['decidedCoverage']['value'],.6)
        for cells in r['categoryCounts'].values():self.assertEqual(set(cells.values()),{1})
        self.assertEqual(sum(sum(v.values()) for v in r['groupedCounts'].values()),15)
        self.policy['minimumDecidedCoverage']=.6;self.assertEqual(self.report()['status'],'coverage_met')
    def test_report_contains_no_source_fields_or_review_identities(self):
        encoded=json.dumps(self.report())
        for marker in ('PRIVATE_SOURCE','PRIVATE_TITLE','PRIVATE_NAME','PRIVATE_RATIONALE','PRIVATE_REASON'):self.assertNotIn(marker,encoded)
        self.assertNotIn('records',self.report())
    def test_cli_exclusive_output_and_saved_policy(self):
        root=self.fixture.fixture.root;values={'reference':self.reference,'manifest':self.manifest,'predictions':self.predictions,'policy':self.policy};args=[]
        for key,value in values.items():
            path=root/(key+'.json');path.write_text(json.dumps(value),encoding='utf-8');args.extend(['--'+('reference-workspace' if key=='reference' else key),str(path)])
        output=root/'policy-report.json';args.extend(['--output',str(output)])
        self.assertEqual(main(args),0);raw=output.read_bytes();self.assertEqual(main(args),1);self.assertEqual(output.read_bytes(),raw)
        self.assertEqual(json.loads(raw)['policy'],self.policy)

if __name__=='__main__':unittest.main(verbosity=2)
