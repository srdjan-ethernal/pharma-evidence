import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {validateEvidence,validateApproval,csvEncode,exportRows,makeDocument,escapeHtml,metrics} from '../dist/core.js';

test('only literal source quotes can support a value',()=>{
  assert.equal(validateEvidence('The dose was 5 mg.',{value:'5 mg',evidence:'5 mg'}).valid,true);
  assert.equal(validateEvidence('The dose was 5 mg.',{value:'10 mg',evidence:'10 mg'}).valid,false);
  assert.equal(validateEvidence('text',{value:'invented',evidence:''}).valid,false);
});
test('approval requires reviewer, explicit category and review confirmation',()=>{
  const d=makeDocument({title:'Test',text:'This is a sufficiently long source document.'});
  assert.equal(validateApproval(d).length,3);
  Object.assign(d,{reviewer:'Researcher',category:'N',reviewConfirmed:true});
  assert.deepEqual(validateApproval(d),[]);
  d.fields.drug={value:'Invented',evidence:'not in document'};
  assert.equal(validateApproval(d).length,1);
});
test('CSV contains only approved records and escapes formulas and quotes',()=>{
  const d=makeDocument({title:'=HYPERLINK("x")',text:'Source text with at least thirty characters.'});
  const draft=makeDocument({title:'Draft',text:d.text});
  d.status='approved';
  const rows=exportRows([d,draft]);assert.equal(rows.length,2);
  const csv=csvEncode(rows);assert.ok(csv.includes("'=HYPERLINK"));assert.ok(!csv.includes('"Draft"'));
  assert.equal(csvEncode([['a,b','line\nbreak']]),'\uFEFF"a,b","line\nbreak"');
});
test('all demo citations exist and every record is explicitly synthetic',async()=>{
  const docs=JSON.parse(await readFile(new URL('../dist/demo-data.json',import.meta.url),'utf8'));
  assert.equal(docs.length,5);
  for(const d of docs){assert.equal(d.synthetic,true);for(const f of Object.values(d.fields||{}))assert.equal(validateEvidence(d.text,f).valid,true);for(const f of Object.values(d.demoReference?.fields||{}))assert.equal(validateEvidence(d.text,f).valid,true);}
  const m=metrics(docs);assert.equal(m.total,5);assert.equal(m.approved,0);assert.equal(m.linked,m.filled);
});
test('untrusted source text is escaped as text rather than markup',()=>{
  assert.equal(escapeHtml('<img src=x onerror="alert(1)">'),'&lt;img src=x onerror=&quot;alert(1)&quot;&gt;');
});
