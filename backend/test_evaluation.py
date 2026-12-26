import copy,json,tempfile,unittest
from pathlib import Path
from evaluation import freeze,verify,main,read_json
from server import Store

class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.store=Store(self.root/'test.sqlite3')
        self.doc=self.store.create({'title':'PRIVATE_TITLE','source':'10.1234/example','text':'PRIVATE_SOURCE: an entirely fictional laboratory narrative for evaluation-tool tests.'})
        self.doc['pilot']={'round':1,'reviews':{slot:{'userId':slot,'reviewer':'PRIVATE_NAME','category':'N','notes':'PRIVATE_RATIONALE long enough for review.','at':'2026-12-25T07:00:00Z'} for slot in ('A','B')},'adjudication':{'userId':'C','reviewer':'PRIVATE_THIRD','category':'N','reason':'PRIVATE_REASON: a sufficiently long final rationale.','at':'2026-12-25T07:01:00Z'},'history':[]}
        self.backup={'schemaVersion':1,'docs':[self.doc]};self.assignments={self.doc['id']:'test'}
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def manifest(self):return freeze(self.backup,self.assignments,'pilot-protocol-v1',at='2026-12-25T08:00:00Z')
    def test_round_trip_and_no_source_names_or_model_predictions_in_manifest(self):
        self.doc['analysisRun']={'prediction':'PRIVATE_MODEL_OUTPUT'};m=self.manifest();self.assertEqual(verify(self.backup,m)['test'],1)
        encoded=json.dumps(m)
        for marker in ('PRIVATE_SOURCE','PRIVATE_NAME','PRIVATE_TITLE','PRIVATE_RATIONALE','PRIVATE_REASON','PRIVATE_MODEL_OUTPUT'):self.assertNotIn(marker,encoded)
        self.doc['category']='P';self.doc['version']+=1;self.assertEqual(verify(self.backup,m)['test'],1)
    def test_changes_to_source_reference_or_manifest_are_detected(self):
        m=self.manifest()
        for mutate in (lambda d:d.update(text=d['text']+' Changed.'),lambda d:d.update(source='10.1234/new'),lambda d:d['pilot']['adjudication'].update(category='P'),lambda d:d['pilot']['reviews']['A'].update(notes='Another sufficiently long rationale.')):
            altered=copy.deepcopy(self.backup);mutate(altered['docs'][0])
            with self.assertRaises(ValueError):verify(altered,m)
        changed=copy.deepcopy(m);changed['records'][0]['partition']='development'
        with self.assertRaises(ValueError):verify(self.backup,changed)
    def test_partition_coverage_unknown_values_and_empty_corpus_fail(self):
        for assignments in ({},{'extra':'test'},{self.doc['id']:'unknown'}):
            with self.assertRaises(ValueError):freeze(self.backup,assignments,'v1')
        with self.assertRaises(ValueError):freeze({'schemaVersion':1,'docs':[]},{},'v1')
    def test_account_bound_complete_reference_required(self):
        for mutate in (lambda p:p.update(adjudication=None),lambda p:p['reviews']['A'].pop('userId'),lambda p:p['adjudication'].update(userId='A'),lambda p:p['adjudication'].update(category='U')):
            b=copy.deepcopy(self.backup);mutate(b['docs'][0]['pilot'])
            with self.assertRaises(ValueError):freeze(b,self.assignments,'v1')
    def test_synthetic_is_opt_in_and_recorded(self):
        self.doc['synthetic']=True
        with self.assertRaises(ValueError):self.manifest()
        m=freeze(self.backup,self.assignments,'synthetic-test',True);self.assertTrue(m['records'][0]['synthetic']);self.assertTrue(m['allowSynthetic'])
    def test_transitive_doi_and_text_duplicate_groups_cannot_cross_partitions(self):
        b=copy.deepcopy(self.doc);b['id']='b';b['text']+=' Different text.';b['source']='https://doi.org/10.1234/EXAMPLE'
        c=copy.deepcopy(b);c['id']='c';c['source']='Another source'
        backup={'schemaVersion':1,'docs':[self.doc,b,c]};a={self.doc['id']:'development','b':'development','c':'test'}
        with self.assertRaises(ValueError):freeze(backup,a,'v1')
        a['c']='development';m=freeze(backup,a,'v1');self.assertEqual(len({r['groupSha256'] for r in m['records']}),1)
    def test_cli_exclusive_output_and_verification(self):
        workspace=self.root/'workspace.json';assignments=self.root/'assignments.json';output=self.root/'manifest.json'
        workspace.write_text(json.dumps(self.backup));assignments.write_text(json.dumps(self.assignments))
        args=['freeze','--workspace',str(workspace),'--assignments',str(assignments),'--protocol','v1','--output',str(output)]
        self.assertEqual(main(args),0);first=output.read_bytes();self.assertEqual(main(args),1);self.assertEqual(output.read_bytes(),first)
        self.assertEqual(main(['verify','--workspace',str(workspace),'--manifest',str(output)]),0)
    def test_duplicate_json_keys_and_duplicate_manifest_ids_rejected(self):
        p=self.root/'duplicate.json';p.write_text('{"id":"test","id":"development"}')
        with self.assertRaises(ValueError):read_json(p)
        m=self.manifest();m['records'].append(copy.deepcopy(m['records'][0]))
        with self.assertRaises(ValueError):verify(self.backup,m)

    def test_doi_identity_preserves_distinct_suffixes_before_partition_grouping(self):
        from workspace import doi,duplicates
        pairs=json.loads((Path(__file__).resolve().parents[1]/'tests/fixtures/doi-identity.synthetic.json').read_text(encoding='utf-8'))['pairs']
        for left,right,equal in pairs:
            with self.subTest(left=left,right=right):
                self.assertTrue(doi(left));self.assertTrue(doi(right));self.assertEqual(doi(left)==doi(right),equal)
                a=copy.deepcopy(self.doc);a['source']=left
                b=copy.deepcopy(self.doc);b.update(id='other',source=right,title='Second fictional item',text=self.doc['text']+' Another distinct narrative.')
                self.assertEqual(len(duplicates([a],b)),int(equal))
                backup={'schemaVersion':1,'docs':[a,b]};assignments={a['id']:'development',b['id']:'test'}
                if equal:
                    with self.assertRaisesRegex(ValueError,'particija'):freeze(backup,assignments,'identity-test')
                else:
                    manifest=freeze(backup,assignments,'identity-test')
                    self.assertEqual(len({r['groupSha256'] for r in manifest['records']}),2)
                    self.assertEqual(verify(backup,manifest)['test'],1)

if __name__=='__main__':unittest.main(verbosity=2)
