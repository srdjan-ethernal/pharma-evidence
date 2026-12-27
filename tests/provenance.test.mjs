import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';
import {analysisRunView} from '../dist/provenance.js';
import {makeDocument} from '../dist/core.js';
import {prepareRestore} from '../dist/workspace.js';

const run=()=>({schemaVersion:1,runId:'isolated-test-run',requestedModel:'Mock requested model',reportedModel:'Mock returned label',declaredRevision:'operator revision',declaredQuantization:'bf16',declaredRuntime:'mock runtime',adapterVersion:'0.6.0',promptVersion:'pv-extraction-v1',inputDocumentVersion:1,completedAt:'2026-12-25T07:00:00Z',parameters:{temperature:0,max_tokens:2400},prediction:{category:'P',fields:{drug:{value:'ORIGINAL_MOCK_PREDICTION',evidence:'fictional source'}},warnings:['A structural warning']}});
const doc=()=>makeDocument({title:'Fictional fixture',text:'A fictional source for a local metadata display test.'});

test('model provenance view keeps the original cleaned prediction distinct from manual edits',()=>{
 const d=doc();d.analysisRun=run();d.fields.drug={value:'MANUAL_CORRECTION',evidence:'fictional source'};d.category='N';
 const html=analysisRunView(d);assert.ok(html.includes('ORIGINAL_MOCK_PREDICTION'));assert.ok(!html.includes('MANUAL_CORRECTION'));
 assert.ok(html.includes('Category: P'));assert.ok(html.includes('temperature=0; max_tokens=2400'));assert.ok(html.includes('Mock returned label'));
 assert.ok(html.includes('do not confirm which weights were actually loaded'));assert.equal(d.analysisRun.prediction.category,'P');
});
test('provenance labels and predictions are escaped and missing or malformed legacy metadata stays explicit',()=>{
 const d=doc();assert.equal(analysisRunView(d),'');d.analysisSource='medgemma';assert.match(analysisRunView(d),/was not recorded/);
 d.analysisRun=run();d.analysisRun.requestedModel='<img src=x onerror=alert(1)>';d.analysisRun.prediction.fields.drug.value='<script>bad()</script>';d.analysisRun.completedAt='invalid date';
 const html=analysisRunView(d);assert.ok(!html.includes('<img'));assert.ok(!html.includes('<script>'));assert.ok(html.includes('&lt;script&gt;'));assert.ok(html.includes('Not recorded'));
});
test('additive browser import strips supplied model metadata instead of activating a forged prediction',()=>{
 const d=doc();d.analysisRun=run();d.analysisSource='medgemma';
 const restored=prepareRestore({schemaVersion:1,docs:[d]}).docs[0];
 assert.equal(restored.analysisRun,undefined);assert.equal(restored.analysisSource,'backup-import');assert.equal(restored.reviewConfirmed,false);
});
test('shipped standalone review renders recorded provenance without fetching or fabricating model results',async()=>{
 const html=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8'),script=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1];
 const elements=new Map(),memory=new Map();let fetches=0;
 const item=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',querySelectorAll:()=>[],elements:{},classList:{add(){},remove(){}}});return elements.get(id);};
 const context=createContext({document:{querySelector:item,querySelectorAll:()=>[]},window:{addEventListener(){},scrollTo(){}},localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},fetch:()=>{fetches++;throw new Error('Unexpected network');},TextEncoder,AbortSignal,structuredClone,console,Intl,Date,setTimeout:()=>0,clearTimeout(){}});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 const d=doc();d.analysisRun=run();d.analysisSource='medgemma';
 runInContext(`state.docs=[${JSON.stringify(d)}];state.selected=state.docs[0].id;state.view='review';render()`,context);
 assert.ok(item('#app').innerHTML.includes('ORIGINAL_MOCK_PREDICTION'));assert.ok(item('#app').innerHTML.includes('Model output provenance'));assert.equal(fetches,0);
});
