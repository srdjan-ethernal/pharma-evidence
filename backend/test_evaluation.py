import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from evaluation import freeze,verify,main,read_json,digest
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

    def test_manifest_verification_preserves_scalar_types_but_ignores_object_key_order(self):
        m=self.manifest()
        changes=[('schemaVersion',lambda x,v:x.update(schemaVersion=v),(True,1.0)),
          ('count-one',lambda x,v:x['counts'].update(test=v),(True,1.0)),
          ('count-zero',lambda x,v:x['counts'].update(development=v),(False,0.0)),
          ('synthetic',lambda x,v:x['records'][0].update(synthetic=v),(0,0.0)),
          ('round',lambda x,v:x['records'][0]['reference'].update(round=v),(True,1.0))]
        for name,mutate,values in changes:
            for value in values:
                with self.subTest(field=name,value=value):
                    altered=copy.deepcopy(m);mutate(altered,value)
                    with self.assertRaises(ValueError):verify(self.backup,altered)
        def reorder(value):
            if isinstance(value,dict):return {k:reorder(v) for k,v in reversed(list(value.items()))}
            if isinstance(value,list):return [reorder(v) for v in value]
            return value
        p=self.root/'reordered.json';p.write_text(json.dumps(reorder(m),indent=4),encoding='utf-8')
        self.assertEqual(verify(self.backup,read_json(p)),m['counts'])

    def test_verify_match_and_policy_clis_reject_type_changed_manifest_before_output(self):
        m=self.manifest();m['records'][0]['reference']['round']=True
        policy={'schemaVersion':1,'label':'fictional-type-test','protocol':m['protocol'],'manifestSha256':digest(m),
          'partitions':['test'],'positiveCategories':['P','S'],'minimumDecidedCoverage':1,'abstentions':'separate','missing':'separate'}
        workspace=self.root/'workspace.json';manifest=self.root/'manifest.json';policy_path=self.root/'policy.json';output=self.root/'report.json'
        for p,value in ((workspace,self.backup),(manifest,m),(policy_path,policy)):p.write_text(json.dumps(value),encoding='utf-8')
        before={p:p.read_bytes() for p in (workspace,manifest,policy_path)}
        commands=[('evaluation.py',['verify','--workspace',str(workspace),'--manifest',str(manifest)]),
          ('prediction_matching.py',['--reference-workspace',str(workspace),'--manifest',str(manifest),'--predictions',str(workspace),'--output',str(output)]),
          ('evaluation_policy.py',['--reference-workspace',str(workspace),'--manifest',str(manifest),'--predictions',str(workspace),'--policy',str(policy_path),'--output',str(output)])]
        for script,args in commands:
            with self.subTest(script=script):
                if output.exists():output.unlink()
                result=subprocess.run([sys.executable,str(Path(__file__).resolve().parent/script),*args],capture_output=True,text=True,timeout=10)
                self.assertEqual(result.returncode,1);self.assertEqual(result.stdout,'');self.assertNotIn('Traceback',result.stderr)
                self.assertNotIn('PRIVATE_',result.stderr);self.assertFalse(output.exists())
                self.assertEqual({p:p.read_bytes() for p in before},before)

    def test_offline_reader_rejects_nonstandard_number_tokens_but_preserves_strings(self):
        p=self.root/'input.json'
        for token in ('NaN','Infinity','-Infinity'):
            for raw in (token,'[0,{"probe":'+token+'}]','{"probe":{"nested":['+token+']}}'):
                with self.subTest(token=token,raw=raw):
                    p.write_text(raw,encoding='utf-8');before=p.read_bytes()
                    with self.assertRaisesRegex(ValueError,'Nestandardni JSON broj'):read_json(p)
                    self.assertEqual(p.read_bytes(),before)
        control={'words':['NaN','Infinity','-Infinity'],'values':[None,True,False,0,-2,1.25,1e20],'text':'Fiktivni tekst: č ć 🧪'}
        p.write_text(json.dumps(control,ensure_ascii=False),encoding='utf-8')
        self.assertEqual(read_json(p),control)

    def test_offline_reader_reports_parser_nesting_capacity_as_validation_error(self):
        p=self.root/'nested.json';p.write_text('['*10000+'0'+']'*10000,encoding='utf-8');before=p.read_bytes()
        with self.assertRaisesRegex(ValueError,'dubina'):read_json(p)
        self.assertEqual(p.read_bytes(),before)

    def test_offline_clis_reject_bad_json_in_every_input_before_writing(self):
        manifest=self.manifest()
        policy={'schemaVersion':1,'label':'fictional-parser-test','protocol':manifest['protocol'],'manifestSha256':digest(manifest),
          'partitions':['test'],'positiveCategories':['P','S'],'minimumDecidedCoverage':1,'abstentions':'separate','missing':'separate'}
        values={'workspace':self.backup,'assignments':self.assignments,'manifest':manifest,'predictions':self.backup,'policy':policy}
        paths={key:self.root/(key+'.json') for key in values};output=self.root/'result.json'
        scripts=Path(__file__).resolve().parent
        commands=[('evaluation.py',['freeze','--protocol','fictional-parser-test'],{'workspace':'workspace','assignments':'assignments'},True),
          ('evaluation.py',['verify'],{'workspace':'workspace','manifest':'manifest'},False),
          ('prediction_matching.py',[],{'reference-workspace':'workspace','manifest':'manifest','predictions':'predictions'},True),
          ('evaluation_policy.py',[],{'reference-workspace':'workspace','manifest':'manifest','predictions':'predictions','policy':'policy'},True)]
        for script,initial,inputs,writes_output in commands:
            args=[sys.executable,str(scripts/script),*initial]
            for flag,key in inputs.items():args.extend(['--'+flag,str(paths[key])])
            if writes_output:args.extend(['--output',str(output)])
            for key in inputs.values():
                for deep,error in ((False,'Nestandardni JSON broj'),(True,'dubina')):
                    for existing in (False,True):
                        with self.subTest(script=script,input=key,deep=deep,existing=existing):
                            for name,value in values.items():paths[name].write_text(json.dumps(value),encoding='utf-8')
                            raw='['*10000+'0'+']'*10000 if deep else '{"parserProbe":[NaN],'+json.dumps(values[key])[1:]
                            paths[key].write_text(raw,encoding='utf-8')
                            before={name:path.read_bytes() for name,path in paths.items()}
                            if output.exists():output.unlink()
                            if existing:output.write_bytes(b'EXISTING_FICTIONAL_OUTPUT')
                            result=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',timeout=10)
                            self.assertEqual(result.returncode,1);self.assertEqual(result.stdout,'');self.assertIn(error,result.stderr)
                            self.assertNotIn('Traceback',result.stderr);self.assertNotIn('PRIVATE_',result.stderr)
                            self.assertEqual({name:path.read_bytes() for name,path in paths.items()},before)
                            if existing:self.assertEqual(output.read_bytes(),b'EXISTING_FICTIONAL_OUTPUT')
                            else:self.assertFalse(output.exists())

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
