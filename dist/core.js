export const VERSION = '0.1.0';
export const FIELD_DEFS = [
  ['drug','Lek / supstanca'],['event','Opis događaja'],['dose','Doza i jedinica'],
  ['onset','Vremenski sled'],['outcome','Ishod'],['context','Dodatni kontekst']
];
export const CATEGORIES = { P:'Pojedinačni slučaj', S:'Bezbednosna informacija', N:'Nije relevantno', U:'Potrebna procena' };
export const STATUSES = { new:'Za obradu', review:'U pregledu', approved:'Odobreno' };
export function escapeHtml(value) { return String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
export function validateEvidence(text, field) {
  if (!field?.value) return {valid:true,empty:true};
  if (!field.evidence || !String(text).includes(field.evidence)) return {valid:false,reason:'Izvorni citat nije pronađen u dokumentu.'};
  return {valid:true,empty:false};
}
export function validateApproval(doc) {
  const errors=[];
  if (!doc.reviewer?.trim()) errors.push('Upiši ime stručnog ocenjivača.');
  if (!['P','S','N'].includes(doc.category)) errors.push('Odredi konačnu kategoriju P, S ili N.');
  if (!doc.reviewConfirmed) errors.push('Potvrdi da si pregledao izvor i sve podatke.');
  if (!doc.text?.trim()) errors.push('Dokument nema izvorni tekst.');
  for (const [key,label] of FIELD_DEFS) if (!validateEvidence(doc.text,doc.fields?.[key]).valid) errors.push(`${label}: potreban je postojeći citat.`);
  return errors;
}
export function safeCsvCell(v) { const s=String(v??''); return /^(\s*[=+\-@\t\r])/.test(s)?"'"+s:s; }
export function csvEncode(rows) { return '\uFEFF'+rows.map(row=>row.map(v=>'"'+safeCsvCell(v).replace(/"/g,'""')+'"').join(',')).join('\r\n'); }
export function exportRows(docs) {
  const head=['ID','Naslov','Izvor','Status','Kategorija','Ocenjivač','Vrsta obrade','Demo',...FIELD_DEFS.flatMap(([,label])=>[label,label+' — citat'])];
  return [head,...docs.filter(d=>d.status==='approved').map(d=>[d.id,d.title,d.source,STATUSES[d.status],d.category,d.reviewer,d.analysisSource||'manual',d.synthetic?'DA':'NE',...FIELD_DEFS.flatMap(([key])=>[d.fields?.[key]?.value||'',d.fields?.[key]?.evidence||''])])];
}
export function makeId() { return globalThis.crypto?.randomUUID?.() ?? 'pe-'+Date.now()+'-'+Math.random().toString(36).slice(2); }
export function metrics(docs) {
  const filled=docs.flatMap(d=>Object.values(d.fields||{}).map(f=>({d,f}))).filter(x=>x.f.value);
  return {total:docs.length,open:docs.filter(d=>d.status!=='approved').length,approved:docs.filter(d=>d.status==='approved').length,linked:filled.filter(({d,f})=>validateEvidence(d.text,f).valid).length,filled:filled.length};
}
export function formatDate(value) { return new Intl.DateTimeFormat('sr-Latn',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'}).format(new Date(value)); }
export function makeDocument(input) {
  return {id:makeId(),title:input.title?.trim()||'Novi dokument',source:input.source?.trim()||'Ručni unos',language:input.language||'en',text:input.text?.trim()||'',category:'U',status:'new',synthetic:false,fields:Object.fromEntries(FIELD_DEFS.map(([k])=>[k,{value:'',evidence:''}])),reviewer:'',notes:'',reviewConfirmed:false,createdAt:new Date().toISOString(),updatedAt:new Date().toISOString(),version:1,analysisSource:'manual'};
}
