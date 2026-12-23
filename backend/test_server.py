import copy, json, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from server import Store, ValidationError, ConflictError, approval_errors, create_server, model_request

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'test.sqlite3')
        self.doc=self.store.create({'title':'Test document','text':'The fictional source mentions apixaban. No event was described.'})
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def test_approval_and_reopening_preserve_versions(self):
        data=copy.deepcopy(self.doc);data.update(category='N',reviewer='Expert',reviewConfirmed=True,approve=True)
        approved=self.store.update(self.doc['id'],data)
        self.assertEqual(approved['status'],'approved')
        with self.assertRaises(ValidationError):self.store.update(approved['id'],approved)
        reopened=self.store.reopen(approved['id'],approved['version'])
        self.assertEqual(reopened['status'],'review');self.assertFalse(reopened['reviewConfirmed'])
        self.assertEqual(self.store.db.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],3)
        self.assertIn('document.approved',[x['action'] for x in self.store.audit()])
    def test_reject_stale_writes_and_unverifiable_citations(self):
        saved=self.store.update(self.doc['id'],self.doc)
        with self.assertRaises(ConflictError):self.store.update(self.doc['id'],self.doc)
        saved['fields']['drug']={'value':'wrong','evidence':'not in source'}
        with self.assertRaises(ValidationError):self.store.update(saved['id'],saved)
    def test_cannot_spoof_source_or_synthetic_flag(self):
        data=copy.deepcopy(self.doc);data.update(text='a different source',synthetic=True)
        saved=self.store.update(data['id'],data)
        self.assertEqual(saved['text'],self.doc['text']);self.assertFalse(saved['synthetic'])
    def test_model_result_cannot_overwrite_concurrent_review(self):
        self.store.update(self.doc['id'],self.doc)
        with self.assertRaises(ConflictError):self.store.apply_analysis(self.doc['id'],1,{'fields':{},'category':'U'},'medgemma')
    def test_missing_confirmation_does_not_approve(self):
        data=copy.deepcopy(self.doc);data.update(category='P',reviewer='Expert',approve=True)
        with self.assertRaises(ValidationError):self.store.update(data['id'],data)
        self.assertEqual(self.store.get(data['id'])['status'],'new')

class APItests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.http=create_server(0,Path(self.tmp.name)/'api.sqlite3',seed=False)
        self.thread=threading.Thread(target=self.http.serve_forever,daemon=True);self.thread.start();self.base=f'http://127.0.0.1:{self.http.server_port}'
    def tearDown(self):self.http.shutdown();self.http.server_close();self.http.store.close();self.tmp.cleanup()
    def request(self,path,method='GET',data=None,headers=None):
        h={'Content-Type':'application/json','X-Pharma-Request':'1'};h.update(headers or {})
        req=urllib.request.Request(self.base+path,None if data is None else json.dumps(data).encode(),h,method=method)
        try:
            with urllib.request.urlopen(req) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as ex:return ex.code,json.load(ex)
    def test_complete_review_flow_and_storage(self):
        status,doc=self.request('/api/documents','POST',{'title':'Paper','text':'The source describes a fictional laboratory experiment.'})
        self.assertEqual(status,201)
        doc.update(category='N',reviewer='Researcher',reviewConfirmed=True,approve=True)
        status,saved=self.request('/api/documents/'+doc['id'],'PUT',doc)
        self.assertEqual(status,200);self.assertEqual(saved['status'],'approved')
        self.assertEqual(len(self.request('/api/audit')[1]),2)
        self.assertEqual(len(self.request('/api/documents')[1]),1)
    def test_cross_origin_and_path_traversal_are_rejected(self):
        status,_=self.request('/api/documents','POST',{}, {'Origin':'https://untrusted.example'})
        self.assertEqual(status,400)
        status,_=self.request('/%2e%2e/backend/server.py');self.assertEqual(status,404)
        status,_=self.request('/api/health',headers={'Host':'evil.example'});self.assertEqual(status,403)
    def test_demo_seed_is_additive_and_idempotent(self):
        self.request('/api/demo/seed','POST',{});self.request('/api/demo/seed','POST',{})
        self.assertEqual(len(self.request('/api/documents')[1]),5)

class MockModel(BaseHTTPRequestHandler):
    def do_POST(self):
        self.rfile.read(int(self.headers['Content-Length']))
        result={'category':'P','fields':{'drug':{'value':'apixaban','evidence':'apixaban'},'dose':{'value':'999 mg','evidence':'999 mg'}}}
        raw=json.dumps({'choices':[{'message':{'content':json.dumps(result)}}]}).encode()
        self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def log_message(self,*a):pass

class AdapterTests(unittest.TestCase):
    def test_real_adapter_contract_and_evidence_filter(self):
        http=ThreadingHTTPServer(('127.0.0.1',0),MockModel);threading.Thread(target=http.serve_forever,daemon=True).start()
        try:
            result=model_request('The fictional text mentions apixaban.',{'url':f'http://127.0.0.1:{http.server_port}/v1/chat/completions','name':'mock-contract-test','token':''})
            self.assertEqual(result['fields']['drug']['value'],'apixaban')
            self.assertEqual(result['fields']['dose']['value'],'');self.assertEqual(result['category'],'U');self.assertTrue(result['warnings'])
        finally:http.shutdown();http.server_close()

if __name__=='__main__':unittest.main(verbosity=2)
