import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';
import {makeDocument,csvEncode} from '../dist/core.js';
import {applyPilotAction} from '../dist/pilot.js';
import {pilotReportStage,pilotReportDocuments,buildPilotReport,pilotSummaryRows,pilotReportView} from '../dist/pilot-report.js';

const source=()=>makeDocument({title:'PRIVATE_TITLE',text:'PRIVATE_SOURCE: fictional laboratory study without clinical participants.'});
const vote=(doc,slot,category)=>applyPilotAction(doc,{type:'submit',version:doc.version,slot,category,reviewer:'PRIVATE_NAME_'+slot,notes:'PRIVATE_RATIONALE for an isolated fictional source.',confirmed:true}).doc;
const pair=(a='P',b='N')=>vote(vote(source(),'A',a),'B',b);
const decide=doc=>applyPilotAction(doc,{type:'adjudicate',version:doc.version,category:'N',reviewer:'PRIVATE_THIRD',reason:'The fictional source is outside the scope of the study.',confirmed:true}).doc;

test('report stages distinguish missing assessments, adjudication, completion and account legacy rounds',()=>{
 const docs=[source(),vote(source(),'B','N'),vote(source(),'A','N'),pair(),decide(pair())];
 assert.deepEqual(docs.map(d=>pilotReportStage(d)),['unstarted','waitingA','waitingB','adjudication','completed']);
 assert.equal(pilotReportStage(docs[3],true),'legacy');
 docs[3].pilot.reviews.A.userId='account-a';docs[3].pilot.reviews.B.userId='account-b';
 assert.equal(pilotReportStage(docs[3],true),'adjudication');
});
test('matrix and agreement use only current eligible pairs and keep U out of the denominator',()=>{
 const previous=pair('S','S'),restarted=applyPilotAction(previous,{type:'new-round',version:previous.version,reviewer:'Coordinator',reason:'Repeat under revised research protocol.',confirmed:true}).doc;
 const docs=[pair('P','P'),pair('N','S'),pair('U','N'),vote(source(),'A','P'),restarted];
 const report=buildPilotReport(docs);assert.equal(report.total,5);assert.equal(report.archived,1);
 assert.equal(report.metrics.paired,3);assert.equal(report.metrics.decidedPairs,2);assert.equal(report.metrics.matched,1);assert.equal(report.metrics.agreement,.5);
 assert.equal(report.metrics.uncertainPairs,1);assert.equal(report.matrix.U.N,1);assert.equal(report.matrix.S.S,0);
 assert.equal(Object.values(report.matrix).flatMap(Object.values).reduce((a,b)=>a+b,0),3);
 const legacy=buildPilotReport(docs,{authenticated:true});assert.equal(legacy.stages.legacy,4);assert.equal(legacy.metrics.agreement,null);assert.equal(legacy.metrics.paired,0);
 assert.equal(buildPilotReport([]).metrics.agreement,null);
});
test('cohort selection isolates synthetic counts while queue filters leave cohort summaries intact',()=>{
 const synthetic=pair('P','P');synthetic.synthetic=true;const unmarked=source();unmarked.status='approved';
 const docs=[synthetic,unmarked];assert.equal(buildPilotReport(docs,{cohort:'synthetic'}).total,1);
 const report=buildPilotReport(docs,{cohort:'unmarked'});assert.equal(report.synthetic,0);assert.equal(report.blocked,1);assert.equal(report.stages.unstarted,1);
 assert.deepEqual(pilotReportDocuments(docs,'all','adjudication').map(d=>d.id),[synthetic.id]);
 assert.throws(()=>pilotReportDocuments(docs,'invalid'),/filter/);
});
test('all sixteen A/B category combinations reconcile with pair counts and agreement denominator',()=>{
 const categories=['P','S','N','U'],report=buildPilotReport(categories.flatMap(a=>categories.map(b=>pair(a,b))));
 for(const a of categories)for(const b of categories)assert.equal(report.matrix[a][b],1);
 assert.equal(report.metrics.paired,16);assert.equal(report.metrics.decidedPairs,9);assert.equal(report.metrics.uncertainPairs,7);
 assert.equal(report.metrics.matched,3);assert.equal(report.metrics.disagreements,6);assert.equal(report.metrics.agreement,1/3);
});
test('aggregate CSV has fixed count definitions and no document identities, source text or reviewer notes',()=>{
 const report=buildPilotReport([pair()],{at:'2026-12-25T10:00:00.000Z'}),rows=pilotSummaryRows(report),csv=csvEncode(rows);
 for(const marker of ['PRIVATE_TITLE','PRIVATE_SOURCE','PRIVATE_NAME','PRIVATE_RATIONALE','PRIVATE_THIRD'])assert.ok(!csv.includes(marker));
 assert.ok(csv.includes('2026-12-25T10:00:00.000Z'));assert.equal(rows.filter(r=>r[0]==='Matrica A/B').length,16);
 assert.ok(csv.includes('nije tacnost modela'));assert.ok(csvEncode(pilotSummaryRows(buildPilotReport([]))).includes('Nije izracunato'));
});
test('report queue escapes untrusted title and ID and states that stage filtering only narrows the queue',()=>{
 const doc=source();doc.title='<img src=x onerror=alert(1)>';doc.id='x" onclick="alert(1)';
 const html=pilotReportView([doc],{stage:'unstarted'});assert.ok(!html.includes('<img'));assert.ok(html.includes('&lt;img'));
 assert.ok(!html.includes('data-pilot-open="x" onclick='));assert.ok(html.includes('suzava samo radni red'));assert.ok(html.includes('Prikazano 1 od 1'));
});
test('queue pagination reaches later records without changing complete-cohort totals',()=>{
 const docs=Array.from({length:121},(_,i)=>({...source(),id:'queue-'+i,title:'Fictional queue item '+i}));
 const first=pilotReportView(docs),last=pilotReportView(docs,{page:2});
 assert.ok(first.includes('data-pilot-open="queue-0"'));assert.ok(!first.includes('data-pilot-open="queue-120"'));
 assert.ok(last.includes('data-pilot-open="queue-120"'));assert.ok(last.includes('Prikazano 21 od 121'));assert.ok(last.includes('Strana 3 / 3'));
 assert.ok(pilotReportView(docs,{page:99}).includes('Strana 3 / 3'));assert.equal(buildPilotReport(docs).total,121);
});

async function harness(){
 const script=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8').match(/<script type="module">([\s\S]*?)<\/script>/)[1];
 const elements=new Map(),memory=new Map(),requests=[];let offline=false;
 const item=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',value:'',querySelectorAll:()=>[],querySelector:()=>({disabled:false}),elements:{},classList:{add(){},remove(){}}});return elements.get(id);};
 item('#app').querySelectorAll=selector=>{
   const [attribute,key]=selector==='[data-pilot-open]'?['data-pilot-open','pilotOpen']:selector==='[data-report-page]'?['data-report-page','reportPage']:[];
   if(!attribute)return [];
   return [...item('#app').innerHTML.matchAll(new RegExp(attribute+'="([^"]*)"','g'))].map((match,i)=>{
     const el=item(selector+i);el.dataset={[key]:match[1]};return el;
   });
 };
 const fresh=[source(),source(),source()];
 const context=createContext({document:{querySelector:item,querySelectorAll:()=>[]},window:{addEventListener(){},scrollTo(){}},localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},
   fetch:async path=>{requests.push(path);if(offline)throw new Error('Server unavailable');return {ok:true,status:200,json:async()=>path==='/api/documents'?fresh:path==='/api/audit'?[]:{ok:true}};},
   AbortSignal,TextEncoder,structuredClone,console,Intl,Date,setTimeout:()=>0,clearTimeout(){}});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 runInContext('globalThis.downloads=[];download=(name,content,type)=>downloads.push({name,content,type})',context);
 return {context,item,requests,offline:()=>{offline=true;}};
}
test('shipped report filters update the rendered view and coordinator export reloads backend data',async()=>{
 const app=await harness();await runInContext("navigate('report')",app.context);
 assert.match(app.item('#app').innerHTML,/Napredak koji mozes/);
 app.item('#report-cohort').value='synthetic';app.item('#report-cohort').onchange();assert.equal(runInContext('state.reportCohort',app.context),'synthetic');
 app.item('#report-stage').value='waitingA';app.item('#report-stage').onchange();assert.match(app.item('#app').innerHTML,/Nema zapisa za izabranu fazu/);
 app.item('#report-stage').value='all';app.item('#report-stage').onchange();
 const opener=app.item('#app').querySelectorAll('[data-pilot-open]')[0];await opener.onclick();assert.equal(runInContext('state.view',app.context),'pilot');assert.equal(runInContext('state.selected',app.context),opener.dataset.pilotOpen);
 await runInContext("navigate('report')",app.context);
 runInContext("state.server=true;state.authRequired=true;state.user={role:'coordinator',username:'coord',display_name:'Coordinator'};state.reportCohort='all';state.absoluteExpires=Date.now()/1000+3600",app.context);
 await runInContext("action('pilot-summary')",app.context);
 const downloads=runInContext('downloads',app.context);assert.equal(downloads.length,1);assert.ok(downloads[0].content.includes('"Ukupno","3"'));
 assert.ok(app.requests.includes('/api/documents'));assert.ok(app.requests.includes('/api/audit/export'));
});
test('reviewer and adjudicator cannot open or export the coordinator report through shipped handlers',async()=>{
 for(const role of ['reviewer-a','reviewer-b','adjudicator']){
   const app=await harness();runInContext(`state.authRequired=true;state.user={role:${JSON.stringify(role)},username:'reviewer',display_name:'Reviewer'}`,app.context);
   await runInContext("navigate('report')",app.context);await runInContext("action('pilot-summary')",app.context);
   assert.equal(runInContext('state.view',app.context),'pilot');assert.ok(!app.item('#app').innerHTML.includes('data-view="report"'));
   assert.equal(runInContext('downloads.length',app.context),0);assert.match(app.item('#toast').textContent,/koordinatoru/);
 }
});
test('failed server refresh cancels aggregate export without downloading stale data',async()=>{
 const app=await harness();runInContext("state.server=true;state.authRequired=true;state.user={role:'coordinator',username:'coord',display_name:'Coordinator'}",app.context);app.offline();
 await runInContext("action('pilot-summary')",app.context);assert.equal(runInContext('downloads.length',app.context),0);assert.match(app.item('#toast').textContent,/unavailable/);
});
