"""Temporary authenticated HTTP workflow rehearsal; synthetic sources, no browser/model."""
import argparse,http.cookiejar,json,secrets,sys,tempfile,threading,urllib.request,urllib.error
from pathlib import Path
from server import create_server

class Client:
    def __init__(self,base):
        self.base=base;self.jar=http.cookiejar.CookieJar();self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(self.jar));self.csrf=None;self.user=None
    def request(self,path,method='GET',body=None,csrf=True,headers=None):
        fields={'Content-Type':'application/json','X-Pharma-Request':'1'}
        if csrf and self.csrf:fields['X-Pharma-CSRF']=self.csrf
        fields.update(headers or {})
        req=urllib.request.Request(self.base+path,None if body is None else json.dumps(body).encode(),fields,method=method)
        try:
            with self.opener.open(req,timeout=15) as response:return response.status,json.load(response),response.headers
        except urllib.error.HTTPError as error:return error.code,json.load(error),error.headers

def run_rehearsal():
    checks=[]
    def check(condition,label):
        if not condition:raise ValueError('Failed check: '+label)
        checks.append({'check':label,'passed':True})
    def expect(client,path,status,label,method='GET',body=None,**kwargs):
        actual,result,headers=client.request(path,method,body,**kwargs);check(actual==status,label);return result,headers
    with tempfile.TemporaryDirectory(prefix='pharma-auth-rehearsal-') as temporary:
        http=create_server(0,Path(temporary)/'temporary.sqlite3',auth_required=True)
        http.RequestHandlerClass=type('QuietRehearsalHandler',(http.RequestHandlerClass,),{'log_message':lambda self,*args:None})
        thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
        try:
            base=f'http://127.0.0.1:{http.server_port}';anonymous=Client(base);clients={}
            expect(anonymous,'/api/documents',401,'anonymous documents denied')
            expect(anonymous,'/api/audit',401,'anonymous audit denied')
            for role in ('coordinator','reviewer-a','reviewer-b','adjudicator'):
                password=secrets.token_urlsafe(32);username='rehearsal-'+role
                http.accounts.create_user(username,'Temporary rehearsal '+role,role,password)
                client=Client(base);session,headers=expect(client,'/api/auth/login',200,'login '+role,'POST',{'username':username,'password':password})
                client.csrf=session['csrf'];client.user=session['user'];clients[role]=client
                check(client.user['role']==role,'account role '+role)
                cookie=headers.get('Set-Cookie','');check(all(flag in cookie for flag in ('HttpOnly','SameSite=Strict','Path=/api')),'cookie attributes '+role)
            coordinator=clients['coordinator'];a=clients['reviewer-a'];b=clients['reviewer-b'];judge=clients['adjudicator']
            docs,_=expect(coordinator,'/api/documents',200,'coordinator source read')
            check(len(docs)==5 and all(d['synthetic'] is True for d in docs),'five bundled synthetic documents')
            doc=sorted(docs,key=lambda d:d['id'])[0];path='/api/documents/'+doc['id']+'/pilot'
            def vote(version,slot):return {'type':'submit','version':version,'slot':slot,'reviewer':'FORGED CLIENT ACTOR','category':'N','notes':'SYNTHETIC_A_ONLY_MARKER: scripted rehearsal rationale, not clinical assessment.' if slot=='A' else 'Synthetic B rationale for a software rehearsal only.','confirmed':True}
            expect(a,'/api/audit',403,'reviewer audit denied')
            expect(a,'/api/audit/export',403,'reviewer export denied','POST',{'action':'export.pilot.summary.csv'})
            expect(a,path,403,'wrong reviewer slot denied','POST',vote(doc['version'],'B'))
            expect(a,path,403,'missing CSRF denied','POST',vote(doc['version'],'A'),csrf=False)
            saved,_=expect(a,path,200,'A submission','POST',vote(doc['version'],'A'))
            entry=saved['pilot']['reviews']['A'];check(entry['userId']==a.user['id'] and entry['reviewer']!='FORGED CLIENT ACTOR','A actor bound to authenticated account')
            expect(a,path,400,'locked A submission denied','POST',vote(saved['version'],'A'))
            for role,client in [('B',b),('adjudicator',judge)]:
                visible,_=expect(client,'/api/documents',200,'projected source read '+role);visible=next(d for d in visible if d['id']==doc['id'])
                check('SYNTHETIC_A_ONLY_MARKER' not in json.dumps(visible) and visible['fields']=={} and visible['category']=='U','peer and working fields withheld '+role)
            expect(b,path,409,'stale B version denied','POST',vote(doc['version'],'B'))
            paired,_=expect(b,path,200,'B submission','POST',vote(saved['version'],'B'))
            check(paired['pilot']['reviews']['B']['userId']==b.user['id'] and 'SYNTHETIC_A_ONLY_MARKER' in json.dumps(paired),'paired votes visible after both submissions')
            command={'type':'adjudicate','version':paired['version'],'reviewer':'FORGED CLIENT ACTOR','category':'N','reason':'Synthetic final decision for an isolated software workflow; no clinical interpretation.','confirmed':True}
            expect(a,path,403,'reviewer adjudication denied','POST',command)
            final,_=expect(judge,path,200,'adjudicator decision','POST',command)
            check(final['pilot']['adjudication']['userId']==judge.user['id'],'adjudicator actor bound to account')
            current,_=expect(coordinator,'/api/documents',200,'coordinator final read');current=next(d for d in current if d['id']==doc['id'])
            check(current['status']==doc['status'] and current['category']==doc['category'],'pilot does not approve or reclassify main record')
            expect(coordinator,'/api/audit/export',200,'coordinator summary export event','POST',{'action':'export.pilot.summary.csv'})
            restarted,_=expect(coordinator,path,200,'coordinator new round','POST',{'type':'new-round','version':current['version'],'reviewer':'FORGED CLIENT ACTOR','reason':'Synthetic repetition for workflow verification only.','confirmed':True})
            check(restarted['pilot']['round']==2 and len(restarted['pilot']['history'])==1,'prior round preserved')
            visible,_=expect(b,'/api/documents',200,'new round projected read');visible=next(d for d in visible if d['id']==doc['id'])
            check(visible['pilot']['history']==[] and 'SYNTHETIC_A_ONLY_MARKER' not in json.dumps(visible),'prior peer content withheld in new round')
            for role,client in clients.items():
                old_cookie='; '.join(c.name+'='+c.value for c in client.jar)
                expect(client,'/api/auth/logout',200,'logout '+role,'POST',{})
                expect(anonymous,'/api/documents',401,'revoked session replay denied '+role,headers={'Cookie':old_cookie})
            return {'syntheticRehearsal':True,'authenticatedHttpTested':True,'browserTested':False,'realModelUsed':False,'clinicalValidation':False,
              'persistentAccountsCreated':False,'credentialsExported':False,'checksPassed':len(checks),'checks':checks}
        finally:http.shutdown();http.server_close();thread.join(timeout=5);http.store.close()

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path);args=parser.parse_args(argv)
    try:
        if args.output and args.output.exists():raise FileExistsError('Choose a new output file.')
        result=run_rehearsal()
        if args.output:
            with args.output.open('x',encoding='utf-8') as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
        print(json.dumps(result));return 0
    except (ValueError,OSError,KeyError) as error:print('Authenticated rehearsal: '+str(error),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
