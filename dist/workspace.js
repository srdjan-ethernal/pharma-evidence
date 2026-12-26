import {FIELD_DEFS, makeId} from './core.js';

const record = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const normalize = value => String(value || '').normalize('NFKC').trim().replace(/\s+/g,' ').toLowerCase();
export function normalizeDoi(source) {
  // DOI equivalence folds ASCII letters only; suffix code points remain intact.
  const value = String(source || '').trim().replace(/[A-Z]/g,c=>c.toLowerCase()).replace(/^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)/,'');
  return /^10\.\d{4,9}\/\S+$/.test(value) ? value : '';
}
export function findDuplicates(docs, input) {
  const doi = normalizeDoi(input.source);
  return docs.filter(d => d.id !== input.id).flatMap(d => {
    const reason = doi && normalizeDoi(d.source) === doi ? 'Isti DOI' :
      input.text?.trim() && normalize(d.text) === normalize(input.text) ? 'Isti izvorni tekst' :
      normalize(input.title) && normalize(d.title) === normalize(input.title) ? 'Isti naslov' : '';
    return reason ? [{id:d.id,title:d.title,reason}] : [];
  });
}
export function filterDocuments(docs, {status='all',category='all',search='',sort='newest'}={}) {
  const query = normalize(search);
  const filtered = docs.filter(d => (status==='all'||d.status===status) && (category==='all'||d.category===category) &&
    (!query || normalize([d.title,d.source,...Object.values(d.fields||{}).map(f=>f.value)].join(' ')).includes(query)));
  return filtered.sort((a,b) => sort==='title' ? a.title.localeCompare(b.title,'sr-Latn') || a.id.localeCompare(b.id) :
    (sort==='oldest' ? 1 : -1) * (new Date(a.createdAt)-new Date(b.createdAt)) || a.id.localeCompare(b.id));
}
export function nextOpenDocument(docs, currentId) {
  const start=docs.findIndex(d=>d.id===currentId);
  for(let offset=1;offset<=docs.length;offset++) {
    const doc=docs[(start+offset)%docs.length];
    if(doc.status!=='approved' && doc.id!==currentId) return doc;
  }
  return null;
}
function bounded(value, name, max, required=false) {
  if(typeof value!=='string' || value.length>max || (required&&!value.trim())) throw new Error('Neispravno polje u kopiji: '+name+'.');
  return value;
}
function timestamp(value, name) {
  bounded(value,name,64,true);
  if(!/^\d{4}-\d{2}-\d{2}T/.test(value) || !Number.isFinite(Date.parse(value))) throw new Error('Neispravan datum u kopiji: '+name+'.');
  return value;
}
export function prepareRestore(backup, existing=[], at=new Date().toISOString()) {
  if(!record(backup)||backup.schemaVersion!==1||!Array.isArray(backup.docs)) throw new Error('Ocekuje se Pharma Evidence JSON kopija sa schemaVersion 1.');
  if(backup.docs.length>1000 || new TextEncoder().encode(JSON.stringify(backup)).length>8*1024*1024) throw new Error('Kopija moze imati do 1.000 zapisa i 8 MB.');
  const ids=new Set();
  const docs=backup.docs.map((doc,index)=>{
    if(!record(doc)) throw new Error('Neispravan zapis '+(index+1)+'.');
    const id=bounded(doc.id,'ID',120,true);
    if(!/^[A-Za-z0-9-]+$/.test(id)||ids.has(id)) throw new Error('Neispravan ili ponovljen ID u kopiji.');
    ids.add(id);
    const title=bounded(doc.title,'naslov',240,true).trim();
    const text=bounded(doc.text,'izvorni tekst',150000,true);
    if(text.trim().length<30) throw new Error('Izvorni tekst mora imati najmanje 30 znakova.');
    const source=bounded(doc.source,'izvor',400,true);
    if(!['en','sr','other'].includes(doc.language)||!['P','S','N','U'].includes(doc.category)||!['new','review','approved'].includes(doc.status)) throw new Error('Nepodrzana oznaka jezika, kategorije ili statusa.');
    if(typeof doc.synthetic!=='boolean'||!Number.isInteger(doc.version)||doc.version<1||!record(doc.fields)) throw new Error('Neispravna verzija ili struktura zapisa.');
    const fields=Object.fromEntries(FIELD_DEFS.map(([key])=>{
      const f=doc.fields[key]??{};
      if(!record(f)) throw new Error('Neispravno polje: '+key+'.');
      const value=bounded(f.value??'',key,4000),evidence=bounded(f.evidence??'',key+' citat',12000);
      if(evidence&&!text.includes(evidence)) throw new Error('Citat ne postoji u izvornom tekstu: '+key+'.');
      return [key,{value,evidence}];
    }));
    const reviewer=bounded(doc.reviewer??'','ocenjivac',100),notes=bounded(doc.notes??'','napomena',4000);
    timestamp(doc.updatedAt,'updatedAt');
    return {id,title,text,source,language:doc.language,category:doc.category,synthetic:doc.synthetic,fields,notes,
      status:'review',reviewer:'',reviewConfirmed:false,version:1,createdAt:timestamp(doc.createdAt,'createdAt'),updatedAt:at,
      analysisSource:'backup-import',restoredFrom:{version:doc.version,status:doc.status,reviewer}};
  });
  const known=new Map(existing.map(d=>[d.id,d]));
  const additions=[],conflicts=[];let skipped=0;
  for(const doc of docs) {
    const current=known.get(doc.id);
    if(!current) additions.push(doc);
    else if(current.text!==doc.text||current.title!==doc.title||current.source!==doc.source) conflicts.push({id:doc.id,title:doc.title});
    else skipped++;
  }
  return {docs:additions,total:docs.length,added:additions.length,skipped,conflicts,ignoredAudit:Array.isArray(backup.audit)?backup.audit.length:0};
}
export function mergeRestoredWorkspace(existing, audit, plan, at=new Date().toISOString()) {
  // The caller persists this complete value before replacing the visible workspace.
  return {docs:[...plan.docs,...existing],audit:[{id:makeId(),action:'workspace.restored',documentId:'',title:'Radni prostor',
    actor:'Lokalni istrazivac',at,detail:`Dodato ${plan.added}; preskoceno ${plan.skipped}; konflikti ${plan.conflicts.length}. Uvezeni zapisi zahtevaju novi pregled.`},...audit]};
}
