export const VERSION = '0.6.0';
export const FIELD_DEFS = [
  ['drug','Medicine / substance'],['event','Event description'],['dose','Dose and unit'],
  ['onset','Timing'],['outcome','Outcome'],['context','Additional context']
];
export const CATEGORIES = { P:'Individual case', S:'Safety information', N:'Not relevant', U:'Assessment needed' };
export const STATUSES = { new:'To process', review:'In review', approved:'Approved' };
export function escapeHtml(value) { return String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
export function validateEvidence(text, field) {
  if (!field?.value) return {valid:true,empty:true};
  if (!field.evidence || !String(text).includes(field.evidence)) return {valid:false,reason:'The source quote was not found in the document.'};
  return {valid:true,empty:false};
}
export function validateApproval(doc) {
  const errors=[];
  if (!doc.reviewer?.trim()) errors.push('Enter the name of the expert reviewer.');
  if (!['P','S','N'].includes(doc.category)) errors.push('Select the final category P, S or N.');
  if (!doc.reviewConfirmed) errors.push('Confirm that you reviewed the source and all fields.');
  if (!doc.text?.trim()) errors.push('The document has no source text.');
  for (const [key,label] of FIELD_DEFS) if (!validateEvidence(doc.text,doc.fields?.[key]).valid) errors.push(`${label}: an existing source quote is required.`);
  return errors;
}
export function safeCsvCell(v) { const s=String(v??''); return /^(\s*[=+\-@\t\r])/.test(s)?"'"+s:s; }
export function csvEncode(rows) { return '\uFEFF'+rows.map(row=>row.map(v=>'"'+safeCsvCell(v).replace(/"/g,'""')+'"').join(',')).join('\r\n'); }
export function exportRows(docs) {
  const head=['ID','Title','Source','Status','Category','Reviewer','Processing type','Demo',...FIELD_DEFS.flatMap(([,label])=>[label,label+' — quote'])];
  return [head,...docs.filter(d=>d.status==='approved').map(d=>[d.id,d.title,d.source,STATUSES[d.status],d.category,d.reviewer,d.analysisSource||'manual',d.synthetic?'YES':'NO',...FIELD_DEFS.flatMap(([key])=>[d.fields?.[key]?.value||'',d.fields?.[key]?.evidence||''])])];
}
export function makeId() { return globalThis.crypto?.randomUUID?.() ?? 'pe-'+Date.now()+'-'+Math.random().toString(36).slice(2); }
export function metrics(docs) {
  const filled=docs.flatMap(d=>Object.values(d.fields||{}).map(f=>({d,f}))).filter(x=>x.f.value);
  return {total:docs.length,open:docs.filter(d=>d.status!=='approved').length,approved:docs.filter(d=>d.status==='approved').length,linked:filled.filter(({d,f})=>validateEvidence(d.text,f).valid).length,filled:filled.length};
}
export function formatDate(value) { return new Intl.DateTimeFormat('en-GB',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'}).format(new Date(value)); }
export function makeDocument(input) {
  return {id:makeId(),title:input.title?.trim()||'New document',source:input.source?.trim()||'Manual entry',language:input.language||'en',text:input.text?.trim()||'',category:'U',status:'new',synthetic:false,fields:Object.fromEntries(FIELD_DEFS.map(([k])=>[k,{value:'',evidence:''}])),reviewer:'',notes:'',reviewConfirmed:false,createdAt:new Date().toISOString(),updatedAt:new Date().toISOString(),version:1,analysisSource:'manual'};
}
