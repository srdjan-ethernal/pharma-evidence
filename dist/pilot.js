import {escapeHtml, CATEGORIES, STATUSES} from './core.js';

const pilotName=value=>String(value||'').normalize('NFKC').trim().replace(/\s+/g,' ').toLowerCase();
const pilotEscape=escapeHtml;
function pilotText(value,label,min,max){
 if(typeof value!=='string'||value.trim().length<min||value.length>max)throw new Error(`${label}: potrebno je ${min}-${max} znakova.`);
 return value.trim();
}
export function pilotState(doc){return doc.pilot||{round:1,reviews:{},adjudication:null,history:[]};}
export function applyPilotAction(doc,data,at=new Date().toISOString()){
 if(data.version!==doc.version)throw new Error('Zapis je promenjen. Osveži pre nastavka.');
 if(doc.status==='approved')throw new Error('Odobren zapis prvo ponovo otvori u stručnom pregledu.');
 const next=structuredClone(doc),p=structuredClone(pilotState(doc));
 const reviewer=pilotText(data.reviewer,'Ime ocenjivača',2,100);
 let action;
 if(data.type==='submit'){
   if(!['A','B'].includes(data.slot))throw new Error('Izaberi ocenjivača A ili B.');
   if(p.reviews[data.slot])throw new Error('Procena je već predata. Za promenu pokreni novi krug.');
   if(!Object.hasOwn(CATEGORIES,data.category))throw new Error('Izaberi kategoriju.');
   if(data.confirmed!==true)throw new Error('Potvrdi pregled izvornog teksta.');
   const other=p.reviews[data.slot==='A'?'B':'A'];
   if(other&&pilotName(other.reviewer)===pilotName(reviewer))throw new Error('A i B moraju imati različita imena ocenjivača.');
   p.reviews[data.slot]={reviewer,category:data.category,notes:pilotText(data.notes,'Obrazloženje',10,4000),at};
   action='pilot.reviewed';
 }else if(data.type==='adjudicate'){
   if(!p.reviews.A||!p.reviews.B)throw new Error('Prvo su potrebne obe procene.');
   if(p.adjudication)throw new Error('Ovaj krug je već usaglašen.');
   if(!['P','S','N'].includes(data.category))throw new Error('Završna kategorija mora biti P, S ili N.');
   if(Object.values(p.reviews).some(v=>pilotName(v.reviewer)===pilotName(reviewer)))throw new Error('Usaglašavanje vodi treći ocenjivač.');
   if(data.confirmed!==true)throw new Error('Potvrdi završnu procenu.');
   p.adjudication={reviewer,category:data.category,reason:pilotText(data.reason,'Razlog usaglašavanja',20,4000),at};
   action='pilot.adjudicated';
 }else if(data.type==='new-round'){
   if(!Object.keys(p.reviews).length)throw new Error('Nema prethodnih procena za arhiviranje.');
   if(data.confirmed!==true)throw new Error('Potvrdi pokretanje novog kruga.');
   if(p.history.length>=20)throw new Error('Dostignuto je 20 arhiviranih krugova. Izvezi podatke pre nastavka istraživanja.');
   const reason=pilotText(data.reason,'Razlog novog kruga',10,4000);
   p.history.push({round:p.round,reviews:p.reviews,adjudication:p.adjudication,closedAt:at,closedBy:reviewer,reason});
   p.round++;p.reviews={};p.adjudication=null;action='pilot.restarted';
 }else throw new Error('Nepoznata pilot radnja.');
 next.pilot=p;next.version++;next.updatedAt=at;
 return {doc:next,action,actor:reviewer,detail:`Krug ${p.round}${data.slot?' · '+data.slot:''}`};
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
 const head=['ID','Naslov','Sintetički','Krug','Aktivan','A ocenjivač','A kategorija','A obrazloženje','B ocenjivač','B kategorija','B obrazloženje','Usaglašena kategorija','Treći ocenjivač','Razlog','Zatvorio krug','Razlog novog kruga'];
 const rows=[head];
 for(const doc of docs){const p=pilotState(doc);
   if(!Object.keys(p.reviews).length&&!p.history.length)continue;
   for(const round of [...p.history,{...p,active:true}]){
     if(!Object.keys(round.reviews).length)continue;
     rows.push([doc.id,doc.title,doc.synthetic?'DA':'NE',round.round,round.active?'DA':'NE',round.reviews.A?.reviewer||'',round.reviews.A?.category||'',round.reviews.A?.notes||'',round.reviews.B?.reviewer||'',round.reviews.B?.category||'',round.reviews.B?.notes||'',round.adjudication?.category||'',round.adjudication?.reviewer||'',round.adjudication?.reason||'',round.closedBy||'',round.reason||'']);
   }
 }
 return rows;
}
function pilotCategoryOptions(allowU=true){return '<option value="">Izaberi kategoriju</option>'+Object.entries(CATEGORIES).filter(([k])=>allowU||k!=='U').map(([k,v])=>`<option value="${k}">${k} — ${pilotEscape(v)}</option>`).join('');}
function pilotVoteCard(label,v){return `<article class="pilot-vote"><span class="eyebrow">${label}</span><h3>${pilotEscape(v.category)} — ${pilotEscape(CATEGORIES[v.category])}</h3><p>${pilotEscape(v.reviewer)}</p><p>${pilotEscape(v.notes)}</p></article>`;}
export function pilotView(docs,selectedId,slot='A',access={}){
 const authenticated=!!access.role,manage=!authenticated||access.role==='coordinator';
 const doc=docs.find(d=>d.id===selectedId)||docs[0],m=pilotMetrics(docs);
 const metric=(label,value)=>`<article class="stat"><div class="stat-top">${label}</div><div class="stat-value">${value}</div></article>`;
 const heading=`<div class="page-heading"><div><span class="eyebrow">ISTRAŽIVAČKA ANOTACIJA</span><h1>Dve procene. Vidljivo usaglašavanje.</h1><p>Odvojene kategorijske procene izvora za pripremu referentnog skupa.</p></div>${manage?'<button class="button secondary" data-action="pilot-export">Izvezi pilot CSV</button>':''}${authenticated?'<button class="button secondary" data-action="refresh">Osveži podatke</button>':''}</div><div class="stats">${metric('Započeti zapisi',m.started)}${metric('Kompletni parovi',m.paired)}${metric('Neslaganja P/S/N',m.disagreements)}${metric('Usaglašeni zapisi',m.adjudicated)}</div><div class="intro-strip"><div><h3>Slaganje kategorija: ${m.agreement===null?'još nije izračunato':Math.round(m.agreement*100)+'%'}</h3><p>${m.matched} od ${m.decidedPairs} parova sa određenom kategorijom P/S/N. Parovi sa U: ${m.uncertainPairs}. Ovo nije mera tačnosti modela.</p></div></div>`;
 if(!doc)return heading+'<section class="content-card"><p>Dodaj literaturu da započneš pilot procene.</p></section>';
 const p=pilotState(doc),paired=!!(p.reviews.A&&p.reviews.B),own=p.reviews[slot],locked=doc.status==='approved';
 const legacy=authenticated&&(p.legacy||Object.values(p.reviews).some(v=>!v.userId));
 const canVote=(!authenticated||['reviewer-a','reviewer-b'].includes(access.role))&&!legacy;
 const canDecide=(!authenticated||access.role==='adjudicator')&&!legacy;
 return heading+`<div class="pilot-controls"><label>Dokument<select id="pilot-document">${docs.map(d=>`<option value="${pilotEscape(d.id)}" ${d.id===doc.id?'selected':''}>${pilotEscape(d.title)}</option>`).join('')}</select></label><label>Radno mesto<select id="pilot-slot" ${authenticated&&access.role.startsWith('reviewer-')?'disabled':''}><option value="A" ${slot==='A'?'selected':''}>Ocenjivač A</option><option value="B" ${slot==='B'?'selected':''}>Ocenjivač B</option></select></label><span class="badge neutral">Krug ${p.round}</span></div><p class="pilot-notice">${authenticated?'Prijavljen nalog: '+pilotEscape(access.actor)+'. Backend određuje tvoju ulogu i prikazuje tuđu procenu tek nakon obe predaje. Koordinatori imaju privilegovan pregled.':'Druga procena se prikazuje kada su obe predate. Browser demo koristi ručno uneta imena; nema serverske kontrole pristupa.'}</p>${legacy?'<div class="warning-banner">Ovaj krug sadrži ranije procene bez korisničkih naloga. Koordinator treba da otvori novi krug pre nastavka.</div>':''}${doc.synthetic?'<div class="warning-banner">Sintetički primer za demonstraciju. Procene nisu klinički dokaz.</div>':''}${locked?'<div class="warning-banner">Zapis je odobren. Za nove pilot procene prvo ga ponovo otvori u stručnom pregledu.</div>':''}<div class="review-grid"><section class="panel source-panel"><div class="source-toolbar"><strong>Izvor za procenu</strong><span>${doc.text.length} znakova</span></div><div class="source-body" tabindex="0">${pilotEscape(doc.text)}</div></section><section class="content-card"><h2>${authenticated&&!canVote?'Pregled pilota':'Ocenjivač '+slot}</h2>${!canVote?`<p>${legacy?'Sačekaj novi krug vezan za korisničke naloge.':manage?'Koordinator priprema zapise, izvozi podatke i otvara nove krugove.':'Treći ocenjivač usaglašava kategoriju nakon obe procene.'}</p><p>Predato A: ${p.submitted?.A||p.reviews.A?'da':'ne'} · B: ${p.submitted?.B||p.reviews.B?'da':'ne'}</p>`:own?`<div class="pilot-saved">Procena je predata i zaključana za ovaj krug.</div>${pilotVoteCard('Tvoja predata procena',own)}`:`<p>Proceni samo izvorni tekst. Modelski izdvojena polja i prethodna radna kategorija nisu prikazani ovde.</p><form id="pilot-vote-form"><label>Ime ocenjivača<input name="reviewer" value="${pilotEscape(access.actor||'')}" ${authenticated?'readonly':''} minlength="2" maxlength="100" required ${locked?'disabled':''}></label><label>Kategorija<select name="category" required ${locked?'disabled':''}>${pilotCategoryOptions()}</select></label><label>Obrazloženje<textarea name="notes" minlength="10" maxlength="4000" rows="4" required ${locked?'disabled':''}></textarea></label><label class="checkbox-label"><input name="confirmed" type="checkbox" required ${locked?'disabled':''}>Pregledao/la sam izvor i samostalno uneo/la procenu.</label><button class="button primary" type="submit" ${locked?'disabled':''}>Predaj procenu ${slot}</button><p class="pilot-notice">Procena se čuva tek predajom.</p></form>`}<p id="pilot-error" class="form-error" role="alert"></p>${!paired?'<p class="pilot-notice">Poređenje i usaglašavanje dostupni su tek posle obe procene.</p>':''}</section></div>${paired?`<section class="panel pilot-comparison"><div class="panel-heading"><h2>Poređenje procena u krugu ${p.round}</h2><span class="badge ${p.reviews.A.category===p.reviews.B.category?'approved':'review'}">${p.reviews.A.category===p.reviews.B.category?'Iste kategorije':'Različite kategorije'}</span></div><div class="pilot-pair">${pilotVoteCard('Ocenjivač A',p.reviews.A)}${pilotVoteCard('Ocenjivač B',p.reviews.B)}</div><div class="pilot-adjudication">${p.adjudication?`<h3>Usaglašena kategorija: ${pilotEscape(p.adjudication.category)}</h3><p>Treći ocenjivač: ${pilotEscape(p.adjudication.reviewer)}</p><p>${pilotEscape(p.adjudication.reason)}</p><p class="pilot-notice">Ovo ne odobrava glavni zapis automatski.</p>`:!canDecide?'<p class="pilot-notice">Završno usaglašavanje je dostupno nalogu trećeg ocenjivača.</p>':`<h3>Završno usaglašavanje</h3><p>Treći ocenjivač beleži referentnu kategoriju i razlog, uključujući slučajeve saglasnih procena.</p><form id="pilot-adjudicate-form"><div class="form-grid"><label>Treći ocenjivač<input name="reviewer" value="${pilotEscape(access.actor||'')}" ${authenticated?'readonly':''} minlength="2" maxlength="100" required ${locked?'disabled':''}></label><label>Završna kategorija<select name="category" required ${locked?'disabled':''}>${pilotCategoryOptions(false)}</select></label></div><label>Razlog usaglašavanja<textarea name="reason" minlength="20" maxlength="4000" rows="3" required ${locked?'disabled':''}></textarea></label><label class="checkbox-label"><input name="confirmed" type="checkbox" required ${locked?'disabled':''}>Potvrđujem procenu izvora i zabeleženi razlog.</label><button class="button primary" type="submit" ${locked?'disabled':''}>Sačuvaj usaglašavanje</button></form>`}</div></section>`:''}${manage&&Object.keys(p.reviews).length?`<section class="content-card pilot-round"><details><summary>Novi krug procena</summary><p>Postojeće procene ostaju u istoriji i CSV izvozu. Oba mesta se otvaraju za novu procenu.</p><form id="pilot-round-form"><label>Pokreće krug<input name="reviewer" value="${pilotEscape(access.actor||'')}" ${authenticated?'readonly':''} minlength="2" maxlength="100" required ${locked?'disabled':''}></label><label>Razlog<textarea name="reason" minlength="10" maxlength="4000" rows="2" required ${locked?'disabled':''}></textarea></label><label class="checkbox-label"><input name="confirmed" type="checkbox" required ${locked?'disabled':''}>Pokreni novi krug i arhiviraj tekuće procene.</label><button class="button secondary" type="submit" ${locked?'disabled':''}>Pokreni novi krug</button></form></details><p class="pilot-notice">Arhivirani krugovi: ${p.history.length}. Procene se ne brišu pri pokretanju novog kruga.</p></section>`:''}`;
}
