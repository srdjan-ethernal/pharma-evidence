import {escapeHtml, CATEGORIES, STATUSES} from './core.js';

const pilotName=value=>String(value||'').normalize('NFKC').trim().replace(/\s+/g,' ').toLowerCase();
const pilotEscape=escapeHtml;
function pilotText(value,label,min,max){
 if(typeof value!=='string'||value.trim().length<min||value.length>max)throw new Error(`${label}: requires ${min}-${max} characters.`);
 return value.trim();
}
export function pilotState(doc){return doc.pilot||{round:1,reviews:{},adjudication:null,history:[]};}
export function applyPilotAction(doc,data,at=new Date().toISOString()){
 if(data.version!==doc.version)throw new Error('The record has changed. Refresh before continuing.');
 if(doc.status==='approved')throw new Error('Reopen the approved record in expert review first.');
 const next=structuredClone(doc),p=structuredClone(pilotState(doc));
 const reviewer=pilotText(data.reviewer,'Reviewer name',2,100);
 let action;
 if(data.type==='submit'){
   if(!['A','B'].includes(data.slot))throw new Error('Select reviewer A or B.');
   if(p.reviews[data.slot])throw new Error('This assessment has already been submitted. Start a new round to change it.');
   if(!Object.hasOwn(CATEGORIES,data.category))throw new Error('Select a category.');
   if(data.confirmed!==true)throw new Error('Confirm that you reviewed the source text.');
   const other=p.reviews[data.slot==='A'?'B':'A'];
   if(other&&pilotName(other.reviewer)===pilotName(reviewer))throw new Error('A and B must have different reviewer names.');
   p.reviews[data.slot]={reviewer,category:data.category,notes:pilotText(data.notes,'Rationale',10,4000),at};
   action='pilot.reviewed';
 }else if(data.type==='adjudicate'){
   if(!p.reviews.A||!p.reviews.B)throw new Error('Both assessments are required first.');
   if(p.adjudication)throw new Error('This round has already been adjudicated.');
   if(!['P','S','N'].includes(data.category))throw new Error('The final category must be P, S or N.');
   if(Object.values(p.reviews).some(v=>pilotName(v.reviewer)===pilotName(reviewer)))throw new Error('Adjudication requires a third reviewer.');
   if(data.confirmed!==true)throw new Error('Confirm the final assessment.');
   p.adjudication={reviewer,category:data.category,reason:pilotText(data.reason,'Adjudication rationale',20,4000),at};
   action='pilot.adjudicated';
 }else if(data.type==='new-round'){
   if(!Object.keys(p.reviews).length)throw new Error('There are no previous assessments to archive.');
   if(data.confirmed!==true)throw new Error('Confirm starting a new round.');
   if(p.history.length>=20)throw new Error('The limit of 20 archived rounds has been reached. Export the data before continuing the research.');
   const reason=pilotText(data.reason,'Reason for a new round',10,4000);
   p.history.push({round:p.round,reviews:p.reviews,adjudication:p.adjudication,closedAt:at,closedBy:reviewer,reason});
   p.round++;p.reviews={};p.adjudication=null;action='pilot.restarted';
 }else throw new Error('Unknown pilot action.');
 next.pilot=p;next.version++;next.updatedAt=at;
 return {doc:next,action,actor:reviewer,detail:`Round ${p.round}${data.slot?' · '+data.slot:''}`};
}
export function pilotMetrics(docs){
 const result={started:0,paired:0,decidedPairs:0,uncertainPairs:0,matched:0,disagreements:0,adjudicated:0,agreement:null};
 for(const doc of docs){const p=pilotState(doc),a=p.reviews.A,b=p.reviews.B;
   if(a||b)result.started++;
   if(p.adjudication)result.adjudicated++;
   if(!a||!b)continue;
   result.paired++;
   if(a.category==='U'||b.category==='U'){result.uncertainPairs++;continue;}
   result.decidedPairs++;
   if(a.category===b.category)result.matched++;else result.disagreements++;
 }
 if(result.decidedPairs)result.agreement=result.matched/result.decidedPairs;
 return result;
}
export function pilotExportRows(docs){
 const head=['ID','Title','Synthetic','Round','Active','Reviewer A','A category','A rationale','Reviewer B','B category','B rationale','Adjudicated category','Adjudicator','Reason','Round closed by','Reason for a new round'];
 const rows=[head];
 for(const doc of docs){const p=pilotState(doc);
   if(!Object.keys(p.reviews).length&&!p.history.length)continue;
   for(const round of [...p.history,{...p,active:true}]){
     if(!Object.keys(round.reviews).length)continue;
     rows.push([doc.id,doc.title,doc.synthetic?'YES':'NO',round.round,round.active?'YES':'NO',round.reviews.A?.reviewer||'',round.reviews.A?.category||'',round.reviews.A?.notes||'',round.reviews.B?.reviewer||'',round.reviews.B?.category||'',round.reviews.B?.notes||'',round.adjudication?.category||'',round.adjudication?.reviewer||'',round.adjudication?.reason||'',round.closedBy||'',round.reason||'']);
   }
 }
 return rows;
}
function pilotCategoryOptions(allowU=true){return '<option value="">Select a category</option>'+Object.entries(CATEGORIES).filter(([k])=>allowU||k!=='U').map(([k,v])=>`<option value="${k}">${k} — ${pilotEscape(v)}</option>`).join('');}
function pilotVoteCard(label,v){return `<article class="pilot-vote"><span class="eyebrow">${label}</span><h3>${pilotEscape(v.category)} — ${pilotEscape(CATEGORIES[v.category])}</h3><p>${pilotEscape(v.reviewer)}</p><p>${pilotEscape(v.notes)}</p></article>`;}
export function pilotView(docs,selectedId,slot='A',access={}){
 const authenticated=!!access.role,manage=!authenticated||access.role==='coordinator';
 const doc=docs.find(d=>d.id===selectedId)||docs[0],m=pilotMetrics(docs);
 const metric=(label,value)=>`<article class="stat"><div class="stat-top">${label}</div><div class="stat-value">${value}</div></article>`;
 const heading=`<div class="page-heading"><div><span class="eyebrow">RESEARCH ANNOTATION</span><h1>Two assessments. Traceable adjudication.</h1><p>Separate source category assessments to prepare a reference set.</p></div>${manage?'<button class="button secondary" data-action="pilot-export">Export pilot CSV</button>':''}${authenticated?'<button class="button secondary" data-action="refresh">Refresh data</button>':''}</div><div class="stats">${metric('Started records',m.started)}${metric('Complete pairs',m.paired)}${metric('P/S/N disagreements',m.disagreements)}${metric('Adjudicated records',m.adjudicated)}</div><div class="intro-strip"><div><h3>Category agreement: ${m.agreement===null?'not yet calculated':Math.round(m.agreement*100)+'%'}</h3><p>${m.matched} of ${m.decidedPairs} pairs with a definite P/S/N category. Pairs containing U: ${m.uncertainPairs}. This is not a measure of model accuracy.</p></div></div>`;
 if(!doc)return heading+'<section class="content-card"><p>Add literature to start pilot assessments.</p></section>';
 const p=pilotState(doc),paired=!!(p.reviews.A&&p.reviews.B),own=p.reviews[slot],locked=doc.status==='approved';
 const legacy=authenticated&&(p.legacy||Object.values(p.reviews).some(v=>!v.userId));
 const canVote=(!authenticated||['reviewer-a','reviewer-b'].includes(access.role))&&!legacy;
 const canDecide=(!authenticated||access.role==='adjudicator')&&!legacy;
 return heading+`<div class="pilot-controls"><label>Document<select id="pilot-document">${docs.map(d=>`<option value="${pilotEscape(d.id)}" ${d.id===doc.id?'selected':''}>${pilotEscape(d.title)}</option>`).join('')}</select></label><label>Reviewer slot<select id="pilot-slot" ${authenticated&&access.role.startsWith('reviewer-')?'disabled':''}><option value="A" ${slot==='A'?'selected':''}>Reviewer A</option><option value="B" ${slot==='B'?'selected':''}>Reviewer B</option></select></label><span class="badge neutral">Round ${p.round}</span></div><p class="pilot-notice">${authenticated?'Signed-in account: '+pilotEscape(access.actor)+'. The backend enforces your role and reveals the other assessment only after both submissions. Coordinators have privileged access.':'The other assessment appears after both submissions. The browser demo uses self-declared names and has no server-side access control.'}</p>${legacy?'<div class="warning-banner">This round contains earlier assessments without user accounts. A coordinator should open a new round before continuing.</div>':''}${doc.synthetic?'<div class="warning-banner">Synthetic demonstration example. Assessments are not clinical evidence.</div>':''}${locked?'<div class="warning-banner">This record is approved. Reopen it in expert review before new pilot assessments.</div>':''}<div class="review-grid"><section class="panel source-panel"><div class="source-toolbar"><strong>Source for assessment</strong><span>${doc.text.length} characters</span></div><div class="source-body" tabindex="0">${pilotEscape(doc.text)}</div></section><section class="content-card"><h2>${authenticated&&!canVote?'Pilot overview':'Reviewer '+slot}</h2>${!canVote?`<p>${legacy?'Wait for a new round linked to user accounts.':manage?'The coordinator prepares records, exports data and opens new rounds.':'The adjudicator determines the category after both assessments.'}</p><p>A submitted: ${p.submitted?.A||p.reviews.A?'yes':'no'} · B: ${p.submitted?.B||p.reviews.B?'yes':'no'}</p>`:own?`<div class="pilot-saved">The assessment is submitted and locked for this round.</div>${pilotVoteCard('Your submitted assessment',own)}`:`<p>Assess only the source text. Model-extracted fields and the previous working category are hidden here.</p><form id="pilot-vote-form"><label>Reviewer name<input name="reviewer" value="${pilotEscape(access.actor||'')}" ${authenticated?'readonly':''} minlength="2" maxlength="100" required ${locked?'disabled':''}></label><label>Category<select name="category" required ${locked?'disabled':''}>${pilotCategoryOptions()}</select></label><label>Rationale<textarea name="notes" minlength="10" maxlength="4000" rows="4" required ${locked?'disabled':''}></textarea></label><label class="checkbox-label"><input name="confirmed" type="checkbox" required ${locked?'disabled':''}>I reviewed the source and entered my assessment independently.</label><button class="button primary" type="submit" ${locked?'disabled':''}>Submit assessment ${slot}</button><p class="pilot-notice">The assessment is saved only on submission.</p></form>`}<p id="pilot-error" class="form-error" role="alert"></p>${!paired?'<p class="pilot-notice">Comparison and adjudication become available after both assessments.</p>':''}</section></div>${paired?`<section class="panel pilot-comparison"><div class="panel-heading"><h2>Assessment comparison in round ${p.round}</h2><span class="badge ${p.reviews.A.category===p.reviews.B.category?'approved':'review'}">${p.reviews.A.category===p.reviews.B.category?'Matching categories':'Different categories'}</span></div><div class="pilot-pair">${pilotVoteCard('Reviewer A',p.reviews.A)}${pilotVoteCard('Reviewer B',p.reviews.B)}</div><div class="pilot-adjudication">${p.adjudication?`<h3>Adjudicated category: ${pilotEscape(p.adjudication.category)}</h3><p>Adjudicator: ${pilotEscape(p.adjudication.reviewer)}</p><p>${pilotEscape(p.adjudication.reason)}</p><p class="pilot-notice">This does not automatically approve the main record.</p>`:!canDecide?'<p class="pilot-notice">Final adjudication is available to the adjudicator account.</p>':`<h3>Final adjudication</h3><p>The adjudicator records the reference category and rationale, including cases where the assessments agree.</p><form id="pilot-adjudicate-form"><div class="form-grid"><label>Adjudicator<input name="reviewer" value="${pilotEscape(access.actor||'')}" ${authenticated?'readonly':''} minlength="2" maxlength="100" required ${locked?'disabled':''}></label><label>Final category<select name="category" required ${locked?'disabled':''}>${pilotCategoryOptions(false)}</select></label></div><label>Adjudication rationale<textarea name="reason" minlength="20" maxlength="4000" rows="3" required ${locked?'disabled':''}></textarea></label><label class="checkbox-label"><input name="confirmed" type="checkbox" required ${locked?'disabled':''}>I confirm the source assessment and recorded rationale.</label><button class="button primary" type="submit" ${locked?'disabled':''}>Save adjudication</button></form>`}</div></section>`:''}${manage&&Object.keys(p.reviews).length?`<section class="content-card pilot-round"><details><summary>New assessment round</summary><p>Existing assessments remain in history and the CSV export. Both slots reopen for a new assessment.</p><form id="pilot-round-form"><label>Round started by<input name="reviewer" value="${pilotEscape(access.actor||'')}" ${authenticated?'readonly':''} minlength="2" maxlength="100" required ${locked?'disabled':''}></label><label>Reason<textarea name="reason" minlength="10" maxlength="4000" rows="2" required ${locked?'disabled':''}></textarea></label><label class="checkbox-label"><input name="confirmed" type="checkbox" required ${locked?'disabled':''}>Start a new round and archive the current assessments.</label><button class="button secondary" type="submit" ${locked?'disabled':''}>Start a new round</button></form></details><p class="pilot-notice">Archived rounds: ${p.history.length}. Assessments are retained when a new round starts.</p></section>`:''}`;
}
