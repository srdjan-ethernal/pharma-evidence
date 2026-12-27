import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';
import {accountActor,accountPilotAccess,accountSummary,loginView} from '../dist/accounts.js';
import {pilotView} from '../dist/pilot.js';
import {makeDocument} from '../dist/core.js';

const USER={id:'account-a',username:'rater-a',display_name:'Pilot researcher',role:'reviewer-a'};
test('account UI exposes the assigned workstation and escapes account names',()=>{
 const d=makeDocument({title:'Fictional','text':'A sufficiently long fictional source without clinical data.'});
 const html=pilotView([d],d.id,'A',accountPilotAccess(USER));
 assert.match(html,/id="pilot-slot" disabled/);assert.match(html,/readonly/);assert.ok(!html.includes('data-action="pilot-export"'));
 const coord=pilotView([d],d.id,'A',{role:'coordinator',actor:'Coordinator'});assert.ok(!coord.includes('id="pilot-vote-form"'));
 assert.ok(accountSummary({...USER,display_name:'<script>bad</script>'}).includes('&lt;script&gt;'));
 assert.match(loginView(),/autocomplete="current-password" maxlength="256"/);
 const long=accountActor({...USER,username:'r'.repeat(64),display_name:'🎓'.repeat(100)});assert.equal(Array.from(long).length,100);assert.ok(long.endsWith(' (@'+'r'.repeat(64)+')'));
});

async function harness(){
 const script=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8').match(/<script type="module">([\s\S]*?)<\/script>/)[1];
 const memory=new Map(),elements=new Map(),requests=[],timers=new Map();let expire=false,timerId=0;
 const item=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',classList:{add(){},remove(){}},querySelectorAll:()=>[],querySelector:()=>({disabled:false}),elements:{},reset(){for(const field of Object.values(this.elements)){field.value='';field.checked=false;}},close(value){this.open=false;this.returnValue=value;this.onclose?.();}});return elements.get(id);};
 const privateDoc=makeDocument({title:'Private local workspace',text:'PRIVATE_SOURCE_MARKER from an isolated authentication test.'});
 const context=createContext({document:{querySelector:item,querySelectorAll:()=>[]},window:{addEventListener(){},scrollTo(){}},
   localStorage:{getItem:k=>memory.get(k),setItem:(k,v)=>memory.set(k,v)},AbortSignal,TextEncoder,structuredClone,console,Intl,Date,
   setTimeout:(callback,delay)=>{const id=++timerId;timers.set(id,{callback,delay});return id;},clearTimeout:id=>timers.delete(id),fetch:async(path,options={})=>{
     requests.push({path,options});
     let result,status=200;
     if(path==='/api/auth/login')result={user:USER,csrf:'test-csrf-token',expiresAt:Date.now()/1000+28800};
     else if(path==='/api/documents'){if(expire){status=401;result={error:'Session expired'};}else result=[privateDoc];}
     else if(path==='/api/auth/logout')result={ok:true};
     else throw new Error('Unexpected request: '+path);
     return {ok:status===200,status,json:async()=>result};
   }});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 runInContext('state.server=true;state.authRequired=true;clearAccount();render()',context);
 item('#login-form').elements={username:{value:'rater-a'},password:{value:'Isolated test passphrase!'}};
 await item('#login-form').onsubmit({preventDefault(){}});
 return {memory,item,context,requests,expire:()=>{expire=true;},timeout:()=>{const timer=[...timers.values()].find(t=>t.delay>60*1000);assert.ok(timer);timer.callback();}};
}
test('login and logout handlers keep private documents and session tokens out of browser storage',async()=>{
 const app=await harness();
 assert.match(app.item('#app').innerHTML,/id="pilot-vote-form"/);assert.ok(!app.item('#app').innerHTML.includes('data-view="inbox"'));
 assert.ok(![...app.memory.values()].join('').includes('PRIVATE_SOURCE_MARKER'));assert.ok(![...app.memory.values()].join('').includes('test-csrf-token'));
 assert.equal(app.requests.find(r=>r.path==='/api/documents').options.headers['X-Pharma-CSRF'],'test-csrf-token');
 assert.ok(!app.requests.some(r=>r.path==='/api/audit'));
 await runInContext("action('logout')",app.context);
 assert.match(app.item('#app').innerHTML,/id="login-form"/);assert.equal(runInContext('state.docs.length',app.context),0);assert.equal(runInContext('state.csrf',app.context),null);
});
test('expired authenticated requests clear the displayed private workspace without falling back to demo storage',async()=>{
 const app=await harness();app.expire();
 await assert.rejects(runInContext("api('/documents')",app.context),/Session expired/);
 assert.match(app.item('#app').innerHTML,/id="login-form"/);assert.equal(runInContext('state.user',app.context),null);assert.equal(runInContext('state.server',app.context),true);
 assert.ok(![...app.memory.values()].join('').includes('PRIVATE_SOURCE_MARKER'));
});
for(const end of ['logout','401','timer'])test(`session ${end} clears external import fields and cancels pending confirmation`,async()=>{
 const app=await harness();
 app.item('#import-form').elements={title:{value:'Fictional private title'},source:{value:'Private source'},text:{value:'PRIVATE_IMPORT_MARKER'},file:{value:'fixture.txt'},rights:{checked:true}};
 app.item('#import-dialog').open=true;
 app.item('#confirm-dialog').showModal=function(){this.open=true;};
 app.item('#confirm-dialog').addEventListener=function(type,callback){assert.equal(type,'close');this.onclose=callback;};
 app.item('#confirm-dialog').returnValue='confirm';
 const pending=runInContext("confirm('Private confirmation text')",app.context);
 app.item('#import-error').textContent='Private validation text';app.item('#toast').textContent='Private notification';
 if(end==='logout')await runInContext("action('logout')",app.context);
 else if(end==='401'){app.expire();await assert.rejects(runInContext("api('/documents')",app.context),/Session expired/);}
 else app.timeout();
 assert.equal(await pending,false);
 assert.equal(app.item('#import-dialog').open,false);assert.equal(app.item('#confirm-dialog').open,false);
 for(const field of Object.values(app.item('#import-form').elements)){assert.ok(!field.value);assert.ok(!field.checked);}
 for(const id of ['#confirm-message','#import-error'])assert.equal(app.item(id).textContent,'');
 assert.ok(!app.item('#toast').textContent.includes('Private notification'));
 assert.match(app.item('#app').innerHTML,/id="login-form"/);
});
test('server startup failure does not open cached browser documents',async()=>{
 const html=readFileSync(new URL('../docs/index.html',import.meta.url),'utf8');
 const script=html.match(/<script type="module">([\s\S]*?)<\/script>/)[1].replace('const STATIC_BROWSER_DEMO = true;','const STATIC_BROWSER_DEMO = false;');
 const elements=new Map();let reads=0;
 const item=id=>{if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',classList:{add(){},remove(){}},querySelectorAll:()=>[],elements:{}});return elements.get(id);};
 const context=createContext({document:{querySelector:item,querySelectorAll:()=>[]},window:{addEventListener(){}},
   localStorage:{getItem(){reads++;return JSON.stringify({docs:[{text:'PRIVATE_CACHED_DOCUMENT'}],audit:[]});},setItem(){throw new Error('Unexpected write');}},
   fetch:async()=>{throw new Error('Server offline');},AbortSignal,TextEncoder,structuredClone,console,Intl,Date,setTimeout:()=>0,clearTimeout(){}});
 runInContext(script,context);await new Promise(resolve=>setImmediate(resolve));
 assert.equal(reads,0);assert.match(item('#app').innerHTML,/The service is unavailable/);assert.ok(!item('#app').innerHTML.includes('PRIVATE_CACHED_DOCUMENT'));
});

for(const phase of ['response','body','old-401'])test(`late ${phase} cannot refill a cleared workspace or clear a newly logged-in session`,async()=>{
 const app=await harness(),normalFetch=app.context.fetch;
 let release,bodyStarted;
 const delayed=new Promise(resolve=>{release=resolve;}),started=new Promise(resolve=>{bodyStarted=resolve;});
 const response={ok:phase!=='old-401',status:phase==='old-401'?401:200,json:async()=>{bodyStarted();return phase==='body'?delayed:[{id:'STALE_PRIVATE_RECORD'}];}};
 app.context.fetch=async()=>phase==='body'?response:delayed;
 const pending=runInContext('loadServerWorkspace()',app.context);
 const rejected=assert.rejects(pending,/The session has changed/);
 if(phase==='body')await started;
 app.timeout();
 if(phase==='old-401'){
   app.context.fetch=normalFetch;
   app.item('#login-form').elements={username:{value:'rater-a'},password:{value:'Isolated test passphrase!'}};
   await app.item('#login-form').onsubmit({preventDefault(){}});
 }
 release(phase==='body'?[{id:'STALE_PRIVATE_RECORD'}]:response);
 await rejected;
 assert.ok(!runInContext('JSON.stringify(state.docs)',app.context).includes('STALE_PRIVATE_RECORD'));
 if(phase==='old-401'){assert.equal(runInContext('state.user.id',app.context),USER.id);assert.match(app.item('#app').innerHTML,/id="pilot-vote-form"/);}
 else{assert.equal(runInContext('state.docs.length',app.context),0);assert.match(app.item('#app').innerHTML,/id="login-form"/);}
});

test('late text-file reads cannot repopulate the reset import form',async()=>{
 const app=await harness();let finish;
 const file={name:'fictional.txt',size:64,text:()=>new Promise(resolve=>{finish=resolve;})};
 app.item('#import-form').elements={title:{value:''},text:{value:''}};
 const pending=app.item('#file-input').onchange({target:{files:[file]}});
 app.timeout();finish('STALE_FILE_CONTENT');await pending;
 assert.equal(app.item('#import-form').elements.text.value,'');
});

test('a PDF read completed after expiration sends no extraction or document request',async()=>{
 const app=await harness();let finish;
 app.item('#file-input').files=[{name:'fictional.pdf',arrayBuffer:()=>new Promise(resolve=>{finish=resolve;})}];
 const form=app.item('#import-form');form.elements={text:{value:''}};
 const before=app.requests.length;
 const pending=form.onsubmit({preventDefault(){},currentTarget:form});
 app.timeout();finish(new ArrayBuffer(1));await pending;
 assert.equal(app.requests.length,before);assert.equal(form.elements.text.value,'');assert.equal(app.item('#import-error').textContent,'');
});
