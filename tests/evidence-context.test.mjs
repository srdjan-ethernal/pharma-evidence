import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';
import {makeDocument} from '../dist/core.js';

async function harness(text,quotes){
 const script=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8').match(/<script type="module">([\s\S]*?)<\/script>/)[1];
 const elements=new Map(),memory=new Map(),buttons=Object.entries(quotes).map(([key])=>({dataset:{evidence:key}}));const steps=[{dataset:{evidenceStep:'-1'}},{dataset:{evidenceStep:'1'}}];let fetches=0;
 const item=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',querySelectorAll:selector=>selector==='[data-evidence]'?buttons:selector==='[data-evidence-step]'?steps:[],elements:{},classList:{add(){},remove(){}},scrollIntoView(){}});return elements.get(id);};
 const context=createContext({document:{querySelector:item,querySelectorAll:()=>[]},window:{addEventListener(){},scrollTo(){}},localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},fetch:()=>{fetches++;throw new Error('Unexpected network');},TextEncoder,AbortSignal,structuredClone,console,Intl,Date,setTimeout:()=>0,clearTimeout(){}});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 const d=makeDocument({title:'Fictional citation context fixture',text});
 for(const [key,evidence] of Object.entries(quotes))d.fields[key]={value:'Fictional annotation',evidence};
 runInContext(`state.docs=[${JSON.stringify(d)}];state.selected=state.docs[0].id;state.view='review';render()`,context);
 return {context,item,steps,step:direction=>steps.find(b=>Number(b.dataset.evidenceStep)===direction).onclick(),click:key=>buttons.find(b=>b.dataset.evidence===key).onclick(),fetches:()=>fetches};
}

test('shipped review warns when identical evidence can refer to different fictional subjects',async()=>{
 const app=await harness('Osoba Alfa: događaj X. Osoba Beta: događaj X.',{event:'događaj X'});
 assert.match(app.item('#app').innerHTML,/id="evidence-context"[^>]*role="status"/);
 const before=runInContext('JSON.stringify(state.docs[0])',app.context);
 app.click('event');
 assert.match(app.item('#evidence-context').textContent,/2 times/);
 assert.match(app.item('#evidence-context').textContent,/first occurrence/);
 assert.match(app.item('#evidence-context').textContent,/context and person/);
 assert.equal(app.item('#source-text').innerHTML,'Osoba Alfa: <mark id="active-evidence">događaj X</mark>. Osoba Beta: događaj X.');
 assert.equal(runInContext('JSON.stringify(state.docs[0])',app.context),before);
 assert.equal(runInContext('state.dirty',app.context),false);assert.equal(app.fetches(),0);
});

test('citation status updates for unique and missing evidence while source HTML stays escaped',async()=>{
 const quote='<img src=x onerror=alert(1)>';
 const app=await harness(`${quote} ${quote} Jedinstveni tekst.`,{event:quote,drug:'Jedinstveni tekst',patient:'Nepostojeći citat'});
 app.click('event');assert.match(app.item('#evidence-context').textContent,/2 times/);
 assert.ok(app.item('#source-text').innerHTML.includes('&lt;img'));assert.ok(!app.item('#source-text').innerHTML.includes('<img'));
 assert.ok(!app.item('#evidence-context').textContent.includes(quote));
 app.click('drug');assert.match(app.item('#evidence-context').textContent,/once/);assert.ok(!app.item('#evidence-context').textContent.includes('2 times'));
 app.click('patient');assert.match(app.item('#evidence-context').textContent,/not found/);assert.ok(!app.item('#source-text').innerHTML.includes('<mark'));
});

test('manual linking reports overlapping matches and rerenders without inventing a location',async()=>{
 const app=await harness('aaaa i izmišljeni zapis.',{});
 assert.equal(runInContext('evidenceContext(state.docs[0])',app.context),'');
 runInContext("state.quote='aa'",app.context);app.item('#quote-field').value='event';
 await runInContext("action('link-quote')",app.context);
 assert.match(app.item('#app').innerHTML,/3 times/);
 assert.equal(runInContext('state.docs[0].fields.event.evidence',app.context),'aa');
 assert.deepEqual(JSON.parse(runInContext('JSON.stringify(Object.keys(state.docs[0].fields.event).sort())',app.context)),['evidence','value']);
 runInContext("state.highlight='';render()",app.context);
 assert.match(app.item('#app').innerHTML,/id="evidence-context"[^>]*><\/div>/);
 assert.equal(app.fetches(),0);
});


test('occurrence controls inspect each fictional subject without changing annotations or unsaved edits',async()=>{
 const app=await harness('Alfa: događaj X. Beta: događaj X. Gama: događaj X.',{event:'događaj X',drug:'Alfa'});
 app.click('event');const original=runInContext('JSON.stringify(state.docs[0])',app.context);
 runInContext("state.dirty=true;state.quote='Nezavršeni izbor'",app.context);
 assert.equal(app.steps[0].disabled,true);assert.equal(app.steps[1].disabled,false);
 app.step(1);assert.match(app.item('#source-text').innerHTML,/Beta: <mark id="active-evidence">događaj X<\/mark>/);
 assert.match(app.item('#evidence-context').textContent,/occurrence 2 of 3/);
 app.step(1);assert.match(app.item('#source-text').innerHTML,/Gama: <mark id="active-evidence">događaj X<\/mark>/);assert.equal(app.steps[1].disabled,true);
 app.step(1);assert.match(app.item('#evidence-context').textContent,/occurrence 3 of 3/);
 app.step(-1);assert.match(app.item('#evidence-context').textContent,/occurrence 2 of 3/);
 assert.equal(runInContext('JSON.stringify(state.docs[0])',app.context),original);
 assert.equal(runInContext('state.dirty',app.context),true);assert.equal(runInContext('state.quote',app.context),'Nezavršeni izbor');assert.equal(app.fetches(),0);
 app.click('drug');assert.equal(app.item('#evidence-navigation').hidden,true);
 app.click('event');assert.match(app.item('#source-text').innerHTML,/Alfa: <mark/);assert.equal(app.steps[0].disabled,true);
});

test('overlapping and Unicode quotes navigate exactly and missing evidence disables both controls',async()=>{
 const app=await harness('aaaa <img> Ž🎓. Ž🎓.',{event:'aa',drug:'Ž🎓',patient:'missing'});
 app.click('event');app.step(1);assert.match(app.item('#source-text').innerHTML,/^a<mark id="active-evidence">aa<\/mark>a/);
 app.step(1);assert.match(app.item('#source-text').innerHTML,/^aa<mark id="active-evidence">aa<\/mark>/);
 app.click('drug');app.step(1);assert.match(app.item('#source-text').innerHTML,/Ž🎓\. <mark id="active-evidence">Ž🎓<\/mark>/);
 assert.ok(app.item('#source-text').innerHTML.includes('&lt;img&gt;'));assert.ok(!app.item('#source-text').innerHTML.includes('<img>'));
 app.click('patient');assert.equal(app.item('#evidence-navigation').hidden,true);assert.ok(app.steps.every(b=>b.disabled));
 app.step(1);assert.ok(!app.item('#source-text').innerHTML.includes('<mark'));
});

test('approved records remain unchanged and changing documents clears the temporary occurrence',async()=>{
 const app=await harness('Alfa: događaj X. Beta: događaj X.',{event:'događaj X'});
 runInContext("state.docs[0].status='approved';render()",app.context);app.click('event');app.step(1);
 const before=runInContext('JSON.stringify(state.docs[0])',app.context);
 app.step(-1);app.step(1);assert.equal(runInContext('JSON.stringify(state.docs[0])',app.context),before);
 assert.equal(runInContext('state.dirty',app.context),false);
 runInContext("state.docs.push({...structuredClone(state.docs[0]),id:'second-document'});",app.context);
 await runInContext("navigate('review','second-document')",app.context);
 assert.equal(runInContext('state.highlightOccurrence',app.context),0);assert.equal(runInContext('state.highlight',app.context),'');
 assert.equal(app.fetches(),0);
});
