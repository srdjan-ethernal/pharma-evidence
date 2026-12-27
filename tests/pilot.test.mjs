import test from 'node:test';
import assert from 'node:assert/strict';
import {makeDocument,csvEncode} from '../dist/core.js';
import {applyPilotAction,pilotMetrics,pilotView,pilotExportRows} from '../dist/pilot.js';
import {prepareRestore} from '../dist/workspace.js';
const doc=()=>makeDocument({title:'Fictional pilot document',text:'A synthetic laboratory narrative with no clinical events or participants.'});
const vote=(d,slot,reviewer,category='N')=>applyPilotAction(d,{type:'submit',version:d.version,slot,reviewer,category,notes:'Independent review of the fictional source.',confirmed:true}).doc;
const decision=(d,overrides={})=>({type:'adjudicate',version:d.version,reviewer:'Third researcher',category:'N',reason:'The source is fictional and contains no clinical safety observations.',confirmed:true,...overrides});

test('submitted A and B categories lock and do not approve or reclassify the main record',()=>{
 const original=doc(),a=vote(original,'A','Researcher One','P'),b=vote(a,'B','Researcher Two','N');
 assert.equal(original.pilot,undefined);assert.equal(b.category,'U');assert.equal(b.status,'new');assert.equal(b.version,3);
 assert.throws(()=>vote(b,'A','Another name'),/already been submitted/);
 assert.throws(()=>vote(a,'B','  RESEARCHER  ONE  '),/different/);
 const final=applyPilotAction(b,decision(b)).doc;
 assert.equal(final.pilot.adjudication.category,'N');assert.equal(final.category,'U');assert.equal(final.reviewConfirmed,false);
});
test('adjudication requires both votes, a distinct third name, justification and a decided category',()=>{
 const a=vote(doc(),'A','One');assert.throws(()=>applyPilotAction(a,decision(a)),/Both assessments/);
 const b=vote(a,'B','Two');
 assert.throws(()=>applyPilotAction(b,decision(b,{reviewer:'one'})),/third reviewer/);
 assert.throws(()=>applyPilotAction(b,decision(b,{category:'U'})),/P, S or N/);
 assert.throws(()=>applyPilotAction(b,decision(b,{reason:'short'})),/20-4000/);
 assert.throws(()=>applyPilotAction(b,decision(b,{confirmed:false})),/Confirm/);
 const final=applyPilotAction(b,decision(b)).doc;assert.throws(()=>applyPilotAction(final,decision(final)),/already been adjudicated/);
});
test('new rounds retain previous assessments and decisions in export',()=>{
 const paired=vote(vote(doc(),'A','One'),'B','Two');const final=applyPilotAction(paired,decision(paired)).doc;
 const next=applyPilotAction(final,{type:'new-round',version:final.version,reviewer:'Coordinator',reason:'Repeat after a protocol clarification.',confirmed:true}).doc;
 assert.equal(next.pilot.round,2);assert.deepEqual(next.pilot.reviews,{});assert.equal(next.pilot.history[0].adjudication.category,'N');
 assert.equal(pilotMetrics([next]).paired,0);
 const rows=pilotExportRows([next]);assert.equal(rows.length,2);assert.equal(rows[1][4],'NO');assert.equal(rows[1][11],'N');
 assert.throws(()=>applyPilotAction(next,{type:'new-round',version:next.version,reviewer:'Coordinator',reason:'Another repeat.',confirmed:true}),/no previous assessments/);
});
test('descriptive agreement excludes incomplete and undecided pairs and has no zero-sample score',()=>{
 const same=vote(vote(doc(),'A','One','N'),'B','Two','N');
 const different=vote(vote(doc(),'A','One','P'),'B','Two','S');
 const unclear=vote(vote(doc(),'A','One','U'),'B','Two','U');
 const partial=vote(doc(),'A','One');
 const m=pilotMetrics([same,different,unclear,partial]);
 assert.equal(m.paired,3);assert.equal(m.decidedPairs,2);assert.equal(m.matched,1);assert.equal(m.agreement,.5);assert.equal(m.uncertainPairs,1);
 assert.equal(pilotMetrics([]).agreement,null);
});
test('UI withholds the other vote until both are submitted and escapes source and names',()=>{
 const d=doc();d.text+='<img src=x onerror="alert(1)">';
 const a=vote(d,'A','<Hidden Name>','P');a.pilot.reviews.A.notes='SECRET_A_NOTE';
 const before=pilotView([a],a.id,'B');assert.ok(!before.includes('SECRET_A_NOTE'));assert.ok(!before.includes('<Hidden Name>'));
 assert.ok(!before.includes('<img src=x'));assert.ok(before.includes('&lt;img'));
 const b=vote(a,'B','Two','N'),after=pilotView([b],b.id,'B');assert.ok(after.includes('SECRET_A_NOTE'));assert.ok(after.includes('&lt;Hidden Name&gt;'));
});
test('stale writes, unconfirmed reviews and annotation of approved records are rejected',()=>{
 const d=doc(),data={type:'submit',slot:'A',version:d.version,reviewer:'One',category:'N',notes:'A sufficiently long rationale.',confirmed:true};
 assert.throws(()=>applyPilotAction(d,{...data,version:0}),/has changed/);
 assert.throws(()=>applyPilotAction(d,{...data,confirmed:false}),/Confirm/);
 d.status='approved';assert.throws(()=>applyPilotAction(d,data),/Reopen/);
});
test('pilot CSV retains synthetic labels and neutralizes spreadsheet formulas',()=>{
 const d=doc();d.synthetic=true;d.title='=HYPERLINK("bad")';const a=vote(d,'A','One');
 const rows=pilotExportRows([a]);assert.equal(rows[1][2],'YES');assert.ok(csvEncode(rows).includes("'=HYPERLINK"));
});
test('backup import does not silently activate old pilot assessments',()=>{
 const d=vote(vote(doc(),'A','One'),'B','Two');const final=applyPilotAction(d,decision(d)).doc;
 const plan=prepareRestore({schemaVersion:1,docs:[final]});
 assert.equal(plan.docs[0].pilot,undefined);assert.equal(plan.docs[0].status,'review');assert.equal(final.pilot.adjudication.category,'N');
});
