import copy, datetime, json, tempfile, threading, unittest, urllib.error, urllib.request, uuid
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from auth import project_document
from provenance import ADAPTER_VERSION, PROMPT_VERSION, text_digest
from server import Store, ConflictError, ValidationError, create_server, decode_model_json, model_request

SOURCE='An explicitly fictional source mentions apixaban for an isolated laboratory demonstration.'
AMBIGUOUS_CONTENT={
    'duplicate-category':'{"category":"N","category":"P","fields":{}}',
    'duplicate-escaped-category':r'{"category":"N","\u0063ategory":"P","fields":{}}',
    'duplicate-evidence':'{"category":"P","fields":{"drug":{"value":"apixaban","evidence":"NOT_IN_SOURCE","evidence":"apixaban"}}}',
    'duplicate-field':'{"category":"P","fields":{"drug":{},"drug":{"value":"apixaban","evidence":"apixaban"}}}',
}
ENVELOPE_DUPLICATES=('duplicate-envelope-model','duplicate-envelope-choices','duplicate-envelope-finish')
NON_JSON_CONSTANTS=('NaN','Infinity','-Infinity')
DEEP_RESPONSES=('deep-content','deep-envelope')
NESTED_FIXTURE='['*10000+'0'+']'*10000
STRICT_FAILURES=tuple(AMBIGUOUS_CONTENT)+ENVELOPE_DUPLICATES+tuple(scope+'-'+value for scope in ('constant-content','constant-envelope') for value in NON_JSON_CONSTANTS)+DEEP_RESPONSES

class FakeInference(BaseHTTPRequestHandler):
    def do_POST(self):
        request=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.received.append({'request':request,'authorization':self.headers.get('Authorization')})
        result={'category':'P','fields':{'drug':{'value':'apixaban','evidence':'apixaban'},'dose':{'value':'999 mg','evidence':'NOT_IN_SOURCE'}},'analysisRun':{'runId':'FORGED_MODEL_METADATA'}}
        content='not JSON' if request['model']=='malformed-test' else json.dumps(result)
        if request['model'] in AMBIGUOUS_CONTENT:content=AMBIGUOUS_CONTENT[request['model']]
        if request['model']=='deep-content':content='{"category":"P","fields":{},"unused":'+NESTED_FIXTURE+'}'
        if request['model'].startswith('constant-content-'):
            content='{"category":"P","fields":{},"unused":'+request['model'][len('constant-content-'):]+ '}'
        body={'model':'mock-served-revision','choices':[{'message':{'content':content}}],'extra':'UNUSED_SERVICE_CONTENT'}
        if request['model'].startswith('finish-'):
            reason=request['model'][7:]
            body['choices'][0]['finish_reason']=None if reason=='null' else reason
        raw=json.dumps(body)
        if request['model']=='duplicate-envelope-model':raw='{"model":"first",'+raw[1:]
        if request['model']=='deep-envelope':raw='{"unused":'+NESTED_FIXTURE+','+raw[1:]
        if request['model']=='duplicate-envelope-choices':raw='{"choices":[], '+raw[1:]
        if request['model']=='duplicate-envelope-finish':
            body['choices'][0]['finish_reason']='stop'
            raw=json.dumps(body).replace('"finish_reason": "stop"','"finish_reason":"length","finish_reason":"stop"')
        if request['model'].startswith('constant-envelope-'):
            raw='{"unused":'+request['model'][len('constant-envelope-'):]+','+raw[1:]
        raw=raw.encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def log_message(self,*args):pass

@contextmanager
def inference():
    http=ThreadingHTTPServer(('127.0.0.1',0),FakeInference);http.received=[]
    threading.Thread(target=http.serve_forever,daemon=True).start()
    config={'url':f'http://127.0.0.1:{http.server_port}/v1/chat/completions?key=ENDPOINT_SECRET','name':'mock-requested-model','token':'TEST_HEADER_SECRET','revision':'operator-revision-1','quantization':'mock-bf16','runtime':'isolated-test-runtime'}
    try:yield http,config
    finally:http.shutdown();http.server_close()

class ProvenanceTests(unittest.TestCase):
    def test_excessive_response_nesting_returns_validation_errors_in_both_layers(self):
        with inference() as (http,config):
            for name in DEEP_RESPONSES:
                with self.subTest(name=name),self.assertRaises(ValidationError):
                    model_request(SOURCE,{**config,'name':name})

    def test_duplicate_members_in_content_and_envelope_are_rejected(self):
        with inference() as (http,config):
            for name in tuple(AMBIGUOUS_CONTENT)+ENVELOPE_DUPLICATES:
                with self.subTest(name=name),self.assertRaises(ValidationError):
                    model_request(SOURCE,{**config,'name':name})

    def test_non_json_numeric_literals_in_content_and_envelope_are_rejected(self):
        with inference() as (http,config):
            for name in STRICT_FAILURES:
                if not name.startswith('constant-'):continue
                with self.subTest(name=name),self.assertRaises(ValidationError):
                    model_request(SOURCE,{**config,'name':name})

    def test_strict_decoder_preserves_ordinary_json_and_string_literals(self):
        expected={'items':[{'value':'NaN'},{'value':'Infinity'},{'value':'-Infinity'}],
                  'text':'quoted "category" text', 'null':None,'bool':True,'number':1.25}
        for raw in (json.dumps(expected),json.dumps(expected).encode()):
            self.assertEqual(decode_model_json(raw),expected)

    def test_parseable_but_abnormal_completions_are_rejected_before_creating_a_run(self):
        with inference() as (http,config):
            for reason in ('length','content_filter','tool_calls','unknown'):
                with self.subTest(reason=reason),self.assertRaisesRegex(ValidationError,'normalan završetak'):
                    model_request(SOURCE,{**config,'name':'finish-'+reason})

    def test_normal_and_legacy_unspecified_finish_reasons_remain_compatible(self):
        with inference() as (http,config):
            for name in ('finish-stop','finish-null','mock-requested-model'):
                with self.subTest(name=name):
                    result=model_request(SOURCE,{**config,'name':name})
                    self.assertEqual(result['analysisRun']['requestedModel'],name)
                    self.assertEqual(result['fields']['drug']['value'],'apixaban')

    def test_adapter_records_exact_request_settings_and_declared_labels_without_credentials_or_raw_output(self):
        with inference() as (http,config):
            result=model_request(SOURCE,config);run=result['analysisRun'];sent=http.received[0]['request']
        uuid.UUID(run['runId']);self.assertEqual(run['adapterVersion'],ADAPTER_VERSION);self.assertEqual(run['promptVersion'],PROMPT_VERSION)
        self.assertEqual(run['inputSha256'],text_digest(SOURCE));self.assertEqual(run['inputCharacters'],len(SOURCE))
        self.assertEqual(run['promptSha256'],text_digest(sent['messages'][0]['content']))
        self.assertEqual(run['parameters'],{'temperature':sent['temperature'],'max_tokens':sent['max_tokens']})
        self.assertEqual(run['parameters'],{'temperature':0,'max_tokens':2400})
        self.assertEqual(run['requestedModel'],config['name']);self.assertEqual(run['reportedModel'],'mock-served-revision')
        for key,config_key in [('declaredRevision','revision'),('declaredQuantization','quantization'),('declaredRuntime','runtime')]:self.assertEqual(run[key],config[config_key])
        self.assertLessEqual(datetime.datetime.fromisoformat(run['startedAt']),datetime.datetime.fromisoformat(run['completedAt']));self.assertGreaterEqual(run['durationMs'],0)
        encoded=json.dumps(run)
        for marker in (config['url'],config['token'],'ENDPOINT_SECRET','UNUSED_SERVICE_CONTENT','FORGED_MODEL_METADATA',SOURCE):self.assertNotIn(marker,encoded)
        self.assertEqual(http.received[0]['authorization'],'Bearer TEST_HEADER_SECRET');self.assertEqual(result['category'],'U');self.assertEqual(result['fields']['dose']['value'],'')

    def test_invalid_declared_labels_fail_before_network_and_missing_labels_stay_unknown(self):
        with patch('server.urllib.request.urlopen') as network:
            for key,value in [('revision','x'*161),('runtime','invalid\nlabel'),('name',[]),('quantization',{'value':'bad'})]:
                with self.assertRaises(ValidationError):model_request(SOURCE,{'url':'http://127.0.0.1:8000/v1/chat/completions','name':'mock','token':'',key:value})
            network.assert_not_called()
        with inference() as (http,config):
            for key in ('revision','quantization','runtime'):config.pop(key)
            run=model_request(SOURCE,config)['analysisRun']
        for key in ('declaredRevision','declaredQuantization','declaredRuntime'):self.assertIsNone(run[key])

    def test_original_prediction_survives_manual_edits_and_cannot_be_replaced_by_client(self):
        with tempfile.TemporaryDirectory() as tmp, inference() as (http,config):
            store=Store(Path(tmp)/'test.sqlite3')
            try:
                doc=store.create({'title':'Fictional provenance','text':SOURCE});result=model_request(SOURCE,config)
                analyzed=store.apply_analysis(doc['id'],doc['version'],result,'medgemma');snapshot=copy.deepcopy(analyzed['analysisRun'])
                self.assertEqual(snapshot['inputDocumentVersion'],doc['version']);self.assertEqual(snapshot['prediction']['category'],'U')
                self.assertEqual(snapshot['prediction']['fields']['dose']['value'],'');self.assertTrue(snapshot['prediction']['warnings'])
                result['analysisRun']['requestedModel']='MUTATED_CALLER';analyzed.update(category='N',analysisRun={'runId':'FORGED_CLIENT'})
                analyzed['fields']['drug']={'value':'Manual correction','evidence':'apixaban'}
                saved=store.update(doc['id'],analyzed)
                self.assertEqual(saved['category'],'N');self.assertEqual(saved['analysisRun'],snapshot);self.assertEqual(saved['analysisRun']['prediction']['fields']['drug']['value'],'apixaban')
                reopened_store=Store(Path(tmp)/'test.sqlite3')
                try:self.assertEqual(reopened_store.get(doc['id'])['analysisRun'],snapshot)
                finally:reopened_store.close()
                next_result=model_request(SOURCE,config)
                newer=store.apply_analysis(doc['id'],saved['version'],next_result,'medgemma');self.assertNotEqual(newer['analysisRun']['runId'],snapshot['runId'])
                historical=json.loads(store.db.execute('SELECT payload FROM revisions WHERE document_id=? AND version=?',(doc['id'],analyzed['version'])).fetchone()[0])
                self.assertEqual(historical['analysisRun'],snapshot)
                # A stale completion may not replace the most recent successful run.
                with self.assertRaises(ConflictError):store.apply_analysis(doc['id'],saved['version'],result,'medgemma')
                self.assertEqual(store.get(doc['id'])['analysisRun'],newer['analysisRun'])
            finally:store.close()

    def test_synthetic_reference_clears_live_run_and_backup_import_does_not_activate_untrusted_metadata(self):
        with tempfile.TemporaryDirectory() as tmp,inference() as (http,config):
            store=Store(Path(tmp)/'test.sqlite3')
            try:
                doc=store.create({'title':'Fictional source','text':SOURCE});result=model_request(SOURCE,config)
                analyzed=store.apply_analysis(doc['id'],doc['version'],result,'medgemma')
                restored=copy.deepcopy(analyzed);restored['id']='restored-metadata'
                plan=store.preview_restore({'schemaVersion':1,'docs':[restored]});self.assertNotIn('analysisRun',plan['docs'][0])
                demo=store.apply_analysis(doc['id'],analyzed['version'],{'fields':{},'category':'N'},'synthetic-reference')
                self.assertNotIn('analysisRun',demo);self.assertEqual(demo['analysisSource'],'synthetic-reference')
            finally:store.close()

    def test_account_projections_withhold_model_run_before_and_after_paired_votes(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store(Path(tmp)/'test.sqlite3')
            try:
                doc=store.create({'title':'Fictional source','text':SOURCE});doc['analysisRun']={'prediction':{'category':'P','fields':{'drug':{'value':'SECRET_MODEL_PREDICTION'}}}}
                doc['pilot']={'round':1,'reviews':{},'adjudication':None,'history':[]}
                for paired in (False,True):
                    if paired:doc['pilot']['reviews']={'A':{'category':'N','userId':'a'},'B':{'category':'N','userId':'b'}}
                    for role in ('reviewer-a','reviewer-b','adjudicator'):
                        safe=project_document(doc,{'role':role});self.assertNotIn('analysisRun',safe);self.assertNotIn('SECRET_MODEL_PREDICTION',json.dumps(safe))
                self.assertEqual(project_document(doc,{'role':'coordinator'})['analysisRun'],doc['analysisRun'])
            finally:store.close()

    def test_real_api_persists_run_and_failed_adapter_response_preserves_it(self):
        with tempfile.TemporaryDirectory() as tmp,inference() as (model,config):
            api=create_server(0,Path(tmp)/'api.sqlite3');threading.Thread(target=api.serve_forever,daemon=True).start()
            def request(path,data):
                req=urllib.request.Request(f'http://127.0.0.1:{api.server_port}'+path,json.dumps(data).encode(),{'Content-Type':'application/json','X-Pharma-Request':'1'},method='POST')
                try:
                    with urllib.request.urlopen(req) as response:return response.status,json.load(response)
                except urllib.error.HTTPError as ex:return ex.code,json.load(ex)
            try:
                status,doc=request('/api/documents',{'title':'API provenance fixture','text':SOURCE});self.assertEqual(status,201)
                with patch('server.model_config',return_value=config):status,saved=request('/api/documents/'+doc['id']+'/analyze',{'version':doc['version']})
                self.assertEqual(status,200);self.assertEqual(saved['analysisRun']['inputDocumentVersion'],1)
                for name in ('malformed-test','finish-length','finish-content_filter','finish-tool_calls','finish-unknown')+STRICT_FAILURES:
                    with self.subTest(name=name):
                        audit_before=api.store.db.execute('SELECT count(*) FROM audit').fetchone()[0]
                        revisions_before=api.store.db.execute('SELECT count(*) FROM revisions').fetchone()[0]
                        bad={**config,'name':name}
                        with patch('server.model_config',return_value=bad):status,error=request('/api/documents/'+doc['id']+'/analyze',{'version':saved['version']})
                        self.assertEqual(status,400);self.assertEqual(api.store.get(doc['id']),saved)
                        self.assertEqual(api.store.db.execute('SELECT count(*) FROM audit').fetchone()[0],audit_before)
                        self.assertEqual(api.store.db.execute('SELECT count(*) FROM revisions').fetchone()[0],revisions_before)
            finally:api.shutdown();api.server_close();api.store.close()

if __name__=='__main__':unittest.main(verbosity=2)
