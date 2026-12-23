import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';

async function appHarness(){
 const html=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8');
 const script=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1];
 const elements=new Map(),memory=new Map();let failStorage=false;
 const element=id=>{
   if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',querySelectorAll:()=>[],querySelector:()=>({disabled:false}),
     classList:{add(){},remove(){}},elements:{}});
   return elements.get(id);
 };
 const context=createContext({document:{querySelector:element,querySelectorAll:()=>[]},window:{addEventListener(){},scrollTo(){}},
   localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>{if(failStorage)throw new Error('Storage quota exceeded');memory.set(k,v);}},
   fetch:()=>{throw new Error('Unexpected network');},TextEncoder,AbortSignal,structuredClone,console,
   setTimeout:()=>0,clearTimeout(){},Intl,Date});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 await runInContext("navigate('pilot','demo-002')",context);
 const fill=(id,values)=>{element(id).elements=Object.fromEntries(Object.entries(values).map(([key,value])=>[key,key==='confirmed'?{checked:value}:{value}]));};
 const submit=id=>element(id).onsubmit({preventDefault(){}});
 const saved=()=>JSON.parse(memory.get('pharma-evidence-v1')).docs.find(d=>d.id==='demo-002');
 return {context,element,fill,submit,saved,failStorage:()=>{failStorage=true;}};
}
test('shipped app handlers submit both assessments and adjudicate without changing the main category',async()=>{
 const app=await appHarness();
 app.fill('#pilot-vote-form',{reviewer:'Pilot One',category:'P',notes:'First source-only category assessment.',confirmed:true});
 await app.submit('#pilot-vote-form');assert.equal(app.saved().pilot.reviews.A.category,'P');
 runInContext("state.pilotSlot='B';render()",app.context);
 app.fill('#pilot-vote-form',{reviewer:'Pilot Two',category:'N',notes:'Second source-only category assessment.',confirmed:true});
 await app.submit('#pilot-vote-form');assert.equal(app.saved().pilot.reviews.B.category,'N');
 app.fill('#pilot-adjudicate-form',{reviewer:'Pilot Third',category:'N',reason:'The fictional source is outside the selected clinical scope.',confirmed:true});
 await app.submit('#pilot-adjudicate-form');
 assert.equal(app.saved().pilot.adjudication.category,'N');assert.equal(app.saved().category,'S');assert.equal(app.saved().status,'new');
 assert.match(app.element('#app').innerHTML,/Usaglašena kategorija: N/);
});
test('shipped browser path leaves current and saved assessments unchanged on storage failure',async()=>{
 const app=await appHarness();app.failStorage();
 app.fill('#pilot-vote-form',{reviewer:'Pilot One',category:'N',notes:'A complete source-only assessment.',confirmed:true});
 await app.submit('#pilot-vote-form');
 assert.equal(app.saved().pilot,undefined);assert.equal(runInContext('currentDoc().pilot',app.context),undefined);
 assert.match(app.element('#pilot-error').textContent,/Storage quota/);
});
