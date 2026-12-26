import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import {makeDocument} from '../dist/core.js';
import {normalizeDoi,prepareRestore,mergeRestoredWorkspace,findDuplicates,filterDocuments,nextOpenDocument} from '../dist/workspace.js';
const source='This fictional source describes a tablet in a laboratory experiment.';
const doc=()=>makeDocument({title:'Original example',source:'10.1234/example',text:source});
const backup=docs=>({schemaVersion:1,docs,audit:[{action:'forged.approval'}]});

test('a restored approval becomes a review draft with provenance and no imported audit',()=>{
 const d=doc();Object.assign(d,{status:'approved',category:'N',reviewer:'Old reviewer',reviewConfirmed:true,version:7});
 const plan=prepareRestore(backup([d]));
 assert.equal(plan.docs[0].status,'review');assert.equal(plan.docs[0].reviewConfirmed,false);assert.equal(plan.docs[0].reviewer,'');
 assert.equal(plan.docs[0].restoredFrom.reviewer,'Old reviewer');assert.equal(plan.docs[0].version,1);
 const merged=mergeRestoredWorkspace([],[],plan);
 assert.deepEqual(merged.audit.map(a=>a.action),['workspace.restored']);assert.equal(d.status,'approved');
});
test('existing IDs never overwrite current data, including conflicting source text',()=>{
 const d=doc(),changed=structuredClone(d);changed.text+=' A different source.';
 const conflict=prepareRestore(backup([changed]),[d]);assert.equal(conflict.added,0);assert.equal(conflict.conflicts.length,1);
 const same=prepareRestore(backup([d]),[d]);assert.equal(same.skipped,1);
 assert.equal(mergeRestoredWorkspace([d],[],conflict).docs[0],d);
});
test('whole import is rejected on invalid citations, duplicate IDs and unsupported formats',()=>{
 const a=doc(),b=doc();b.fields.drug={value:'invented',evidence:'not present'};
 assert.throws(()=>prepareRestore(backup([a,b])),/Citat/);
 assert.throws(()=>prepareRestore(backup([a,a])),/ID/);
 assert.throws(()=>prepareRestore({schemaVersion:2,docs:[]}),/schemaVersion/);
 b.fields.drug={value:'valid draft without quote',evidence:''};assert.equal(prepareRestore(backup([b])).added,1);
 b.createdAt='garbage';assert.throws(()=>prepareRestore(backup([b])),/datum/);
});
test('duplicates are suggested by DOI, text or title without claiming certainty',()=>{
 const a=doc();
 assert.equal(findDuplicates([a],{title:'Different',text:'Another text',source:'https://doi.org/10.1234/EXAMPLE'}).at(0).reason,'Isti DOI');
 assert.equal(findDuplicates([a],{title:'Different',source:'',text:source}).at(0).reason,'Isti izvorni tekst');
 assert.equal(findDuplicates([a],{title:'  ORIGINAL EXAMPLE ',source:'',text:'Different'}).at(0).reason,'Isti naslov');
 assert.deepEqual(findDuplicates([a],a),[]);
});
test('category and status filters compose; queue skips approved and current records',()=>{
 const a=doc(),b=doc(),c=doc();a.category='P';b.category='N';c.category='P';b.status='approved';
 b.title='A';a.title='Z';c.title='B';const docs=[a,b,c];
 assert.deepEqual(filterDocuments(docs,{category:'P',sort:'title'}).map(d=>d.id),[c.id,a.id]);
 assert.equal(nextOpenDocument([a,b,c],a.id).id,c.id);assert.equal(nextOpenDocument([a,b],a.id),null);
 assert.equal(docs[0].id,a.id);
});
test('shipped standalone HTML boots and renders new controls without external resources',async()=>{
 const html=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8');
 const script=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1];
 const elements=new Map(),memory=new Map();
 const element=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',querySelectorAll:()=>[],classList:{add(){},remove(){}}});return elements.get(id);};
 runInNewContext(script,{document:{querySelector:element,querySelectorAll:()=>[]},window:{addEventListener(){}},
   localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},fetch:()=>{throw new Error('Unexpected network');},TextEncoder,
   AbortSignal,structuredClone,console,setTimeout,clearTimeout,Intl,Date});
 await new Promise(resolve=>setImmediate(resolve));
 assert.match(element('#app').innerHTML,/Rezervne kopije/);assert.match(element('#app').innerHTML,/category-filter/);
 assert.equal(JSON.parse(memory.get('pharma-evidence-v1')).docs.length,5);
});

const doiPairs=JSON.parse(readFileSync(new URL('./fixtures/doi-identity.synthetic.json',import.meta.url),'utf8')).pairs;
test('DOI comparison preserves non-ASCII code points and suffix punctuation',()=>{
 for(const [left,right,equal] of doiPairs){
  assert.ok(normalizeDoi(left));assert.ok(normalizeDoi(right));
  assert.equal(normalizeDoi(left)===normalizeDoi(right),equal,JSON.stringify([left,right]));
  const a={id:'a',source:left,title:'First fictional item',text:'First distinct source'};
  assert.equal(findDuplicates([a],{id:'b',source:right,title:'Second fictional item',text:'Second distinct source'}).length,equal?1:0);
 }
});
