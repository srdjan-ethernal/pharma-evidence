"""Synthetic component-and-CLI rehearsal. No real model, accounts or clinical data."""
import argparse,json,subprocess,sys,tempfile,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from server import Store,model_request
from evaluation import digest,read_json

ROOT=Path(__file__).resolve().parents[1]
REFERENCES=('P','S','N','N','P')
PREDICTIONS=('P','S','N','U',None)

class SyntheticInference(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=512000:raise ValueError()
            payload=json.loads(self.rfile.read(length));source=payload['messages'][-1]['content']
            category=self.server.outputs[source]
            self.server.calls+=1
            result={'category':category,'fields':{}}
            body={'model':'SYNTHETIC-MOCK-ONLY','choices':[{'message':{'content':json.dumps(result)}}]}
            raw=json.dumps(body).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        except (KeyError,ValueError,TypeError):self.send_error(400,'Unknown synthetic request')
    def log_message(self,*args):pass

def write_json(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')

def tool(script,*args):
    result=subprocess.run([sys.executable,str(ROOT/'backend'/script),*map(str,args)],cwd=ROOT,capture_output=True,text=True)
    if result.returncode:raise RuntimeError(script+' failed: '+result.stderr.strip())
    return json.loads(result.stdout)

def run_rehearsal(output):
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False)
    users={role:{'id':'synthetic-account-'+role,'username':'synthetic-'+role,'display_name':'Synthetic rehearsal '+role,'role':role}
      for role in ('reviewer-a','reviewer-b','adjudicator')}
    with tempfile.TemporaryDirectory(prefix='pharma-synthetic-rehearsal-') as temporary:
        store=Store(Path(temporary)/'temporary.sqlite3')
        try:
            store.seed();docs=sorted(store.all(),key=lambda d:d['id'])
            if len(docs)!=5 or not all(d.get('synthetic') is True for d in docs):raise ValueError('Rehearsal requires exactly five bundled synthetic examples.')
            for doc,category in zip(docs,REFERENCES):
                for slot,role in [('A','reviewer-a'),('B','reviewer-b')]:
                    current=store.get(doc['id']);store.pilot_action(doc['id'],{'type':'submit','version':current['version'],'slot':slot,'category':category,
                      'notes':'Synthetic software rehearsal label; not an expert clinical assessment.','confirmed':True},user=users[role])
                current=store.get(doc['id']);store.pilot_action(doc['id'],{'type':'adjudicate','version':current['version'],'category':category,
                  'reason':'Synthetic software rehearsal decision supplied by the fixture; not clinical evidence.','confirmed':True},user=users['adjudicator'])
            reference={'schemaVersion':1,'docs':store.all(),'audit':store.audit()}
            write_json(output/'reference-workspace.json',reference)
            assignments={doc['id']:'test' for doc in docs};write_json(output/'assignments.json',assignments)
            steps=[]
            tool('evaluation.py','freeze','--workspace',output/'reference-workspace.json','--assignments',output/'assignments.json',
              '--protocol','SYNTHETIC-REHEARSAL-ONLY','--output',output/'manifest.json','--allow-synthetic');steps.append('freeze')
            tool('evaluation.py','verify','--workspace',output/'reference-workspace.json','--manifest',output/'manifest.json');steps.append('verify')
            manifest=read_json(output/'manifest.json')
            # Declare this fixture policy before obtaining any mock predictions.
            policy={'schemaVersion':1,'label':'SYNTHETIC-REHEARSAL-ONLY','protocol':manifest['protocol'],'manifestSha256':digest(manifest),
              'partitions':['test'],'positiveCategories':['P','S'],'minimumDecidedCoverage':1,'abstentions':'separate','missing':'separate'}
            write_json(output/'policy.json',policy)
            http=ThreadingHTTPServer(('127.0.0.1',0),SyntheticInference)
            http.outputs={'SOURCE DOCUMENT:\n'+doc['text']:category for doc,category in zip(docs,PREDICTIONS) if category is not None};http.calls=0
            thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
            try:
                config={'url':f'http://127.0.0.1:{http.server_port}/v1/chat/completions','name':'SYNTHETIC-MOCK-ONLY','token':'',
                  'revision':'fixture-v1','quantization':'not-a-real-model','runtime':'synthetic-python-http-fixture'}
                for doc,category in zip(docs,PREDICTIONS):
                    if category is None:continue
                    current=store.get(doc['id']);result=model_request(current['text'],config)
                    # Exercise the adapter/store components directly. The application UI/API intentionally
                    # routes synthetic documents to authored reference annotations instead of live inference.
                    store.apply_analysis(doc['id'],current['version'],result,'medgemma')
                calls=http.calls
            finally:http.shutdown();http.server_close();thread.join(timeout=5)
            write_json(output/'prediction-workspace.json',{'schemaVersion':1,'docs':store.all(),'audit':store.audit()});steps.append('mock-adapter')
            tool('prediction_matching.py','--reference-workspace',output/'reference-workspace.json','--manifest',output/'manifest.json',
              '--predictions',output/'prediction-workspace.json','--output',output/'matching.json');steps.append('match')
            tool('evaluation_policy.py','--reference-workspace',output/'reference-workspace.json','--manifest',output/'manifest.json',
              '--predictions',output/'prediction-workspace.json','--policy',output/'policy.json','--output',output/'policy-report.json');steps.append('report')
            report=read_json(output/'policy-report.json');matching=read_json(output/'matching.json')
            expected={'total':5,'matched':4,'decided':3,'abstentions':1,'missing':1,'synthetic':5,'omittedByPartition':0,'extraPredictionRecords':0}
            if report['counts']!=expected or report['status']!='insufficient_coverage' or report['decidedCoverage']!={'numerator':3,'denominator':5,'value':.6} or matching['exclusionCounts']!={'missing_run':1} or calls!=4:
                raise ValueError('Synthetic rehearsal did not produce the expected workflow counts.')
            summary={'syntheticRehearsal':True,'realModelUsed':False,'clinicalValidation':False,'uiTested':False,'authenticationServiceTested':False,
              'simulatedIdentityClaims':True,'steps':steps,'mockRequests':calls,'counts':report['counts'],'status':report['status'],'decidedCoverage':report['decidedCoverage']}
            write_json(output/'rehearsal-summary.json',summary)
            with (output/'README.txt').open('x',encoding='utf-8') as stream:
                stream.write('SYNTHETIC SOFTWARE REHEARSAL ONLY\nNo actual MedGemma model or real expert identities were used.\n3/5 decided coverage is a scripted fixture outcome, not model accuracy.\nSee REHEARSAL.md in the repository for the scope and CLI replay steps.\n')
            return summary
        finally:store.close()

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True);args=parser.parse_args(argv)
    try:print(json.dumps(run_rehearsal(args.output)));return 0
    except (ValueError,OSError,RuntimeError) as error:print('Synthetic rehearsal: '+str(error),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
