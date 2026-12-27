import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';
import {exportRows} from '../dist/core.js';
import {applyPilotAction,pilotExportRows} from '../dist/pilot.js';
import {buildPilotReport,pilotSummaryRows} from '../dist/pilot-report.js';

const html=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8');
const script=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1];
const seeds=JSON.parse(readFileSync(new URL('../dist/demo-data.json',import.meta.url),'utf8'));

async function harness(saved){
 const elements=new Map(),memory=new Map();
 if(saved)memory.set('pharma-evidence-v1',JSON.stringify(saved));
 const item=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',value:'',elements:{},querySelectorAll:()=>[],classList:{add(){},remove(){}}});return elements.get(id);};
 const context=createContext({document:{querySelector:item,querySelectorAll:()=>[]},window:{addEventListener(){},scrollTo(){}},localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},fetch(){throw new Error('Static demo must not need a service');},TextEncoder,AbortSignal,structuredClone,console,Intl,Date,setTimeout:()=>0,clearTimeout(){}});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 return {context,item,memory};
}

test('published standalone boots in English and every navigation destination renders',async()=>{
 assert.match(html,/<html lang="en-GB">/);
 assert.match(html,/<h2 id="import-title">Add a paper for review<\/h2>/);
 assert.match(html,/<h2 id="confirm-title">Confirmation<\/h2>/);
 const app=await harness();
 for(const view of ['inbox','review','pilot','report','quality','audit','backup','settings']){
   await runInContext(`navigate('${view}')`,app.context);
   const rendered=app.item('#app').innerHTML;
   assert.match(rendered,/<h1>/,view);
   assert.match(rendered,/aria-label="Literature"/,view);
   assert.doesNotMatch(rendered,/\b(?:Literatura|Ocenjivač|Sačuvaj|Stručni|Izvezi|Usaglašavanje|SINTETICKI|SINTETIČKI)\b/,view);
 }
 assert.ok(seeds.every(d=>d.language==='en'&&d.source.startsWith('SYNTHETIC EXAMPLE')));
});

test('English interface preserves existing Serbian source content and stored work exactly',async()=>{
 const record=structuredClone(seeds[3]);
 Object.assign(record,{title:'Sačuvani srpski zapis',language:'sr',text:'Originalni izvorni tekst koji se ne menja.',notes:'Prethodna napomena.',fields:{},version:7});
 const saved={docs:[record],audit:[{id:'old',action:'document.saved',title:record.title,actor:'Istraživač',detail:'Prethodna verzija',at:'2026-12-22T10:00:00Z'}]};
 const app=await harness(saved),before=JSON.stringify(saved);
 await runInContext("navigate('review')",app.context);
 assert.match(app.item('#app').innerHTML,/Final expert assessment/);
 assert.match(app.item('#app').innerHTML,/Sačuvani srpski zapis/);
 assert.equal(runInContext('JSON.stringify({docs:state.docs,audit:state.audit})',app.context),before);
 assert.equal(app.memory.get('pharma-evidence-v1'),before);
});

test('all three CSV exports use English labels while category codes stay unchanged',()=>{
 const doc=structuredClone(seeds[0]);doc.status='approved';
 const approved=exportRows([doc]);assert.equal(approved[0][1],'Title');assert.equal(approved[1][7],'YES');assert.equal(approved[1][4],'P');
 doc.status='review';
 const assessed=applyPilotAction(doc,{type:'submit',version:doc.version,slot:'A',reviewer:'Fictional reviewer',category:'U',notes:'More source information is needed.',confirmed:true}).doc;
 const pilot=pilotExportRows([assessed]);assert.equal(pilot[0][5],'Reviewer A');assert.equal(pilot[1][6],'U');
 const summary=pilotSummaryRows(buildPilotReport([assessed]));assert.deepEqual(summary[0],['Section','Measure','Value']);
 assert.ok(summary.some(row=>row.includes('Descriptive reviewer agreement; not model accuracy or clinical validation')));
});
