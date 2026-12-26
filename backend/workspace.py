"""Validation and additive import of untrusted research-workspace backups."""
import datetime, json, re, unicodedata

FIELDS=('drug','event','dose','onset','outcome','context')
def normalized(value): return ' '.join(unicodedata.normalize('NFKC',value or '').split()).lower()
def doi(source):
    # DOI equivalence folds ASCII letters only; suffix code points remain intact.
    value=re.sub(r'[A-Z]',lambda match:match[0].lower(),(source or '').strip())
    value=re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)','',value)
    return value if re.fullmatch(r'10\.\d{4,9}/\S+',value) else ''
def duplicates(docs, data):
    result=[];identifier=doi(data.get('source',''))
    for doc in docs:
        if doc['id']==data.get('id'):continue
        reason='Isti DOI' if identifier and identifier==doi(doc['source']) else 'Isti izvorni tekst' if normalized(data.get('text'))==normalized(doc['text']) else 'Isti naslov' if normalized(data.get('title'))==normalized(doc['title']) else ''
        if reason:result.append({'id':doc['id'],'title':doc['title'],'reason':reason})
    return result
def bounded(value,name,limit,required=False):
    if not isinstance(value,str) or len(value)>limit or (required and not value.strip()):raise ValueError('Neispravno polje u kopiji: '+name+'.')
    return value
def timestamp(value,name):
    bounded(value,name,64,True)
    try:
        if not re.match(r'^\d{4}-\d{2}-\d{2}T',value):raise ValueError()
        datetime.datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:raise ValueError('Neispravan datum u kopiji: '+name+'.')
    return value
def prepare_restore(backup,existing,at):
    if not isinstance(backup,dict) or type(backup.get('schemaVersion')) is not int or backup['schemaVersion']!=1 or not isinstance(backup.get('docs'),list):raise ValueError('Ocekuje se Pharma Evidence JSON kopija sa schemaVersion 1.')
    if len(backup['docs'])>1000 or len(json.dumps(backup,ensure_ascii=False,separators=(',',':')).encode())>8*1024*1024:raise ValueError('Kopija moze imati do 1.000 zapisa i 8 MB.')
    docs=[];ids=set()
    for item in backup['docs']:
        if not isinstance(item,dict):raise ValueError('Neispravan zapis u kopiji.')
        id=bounded(item.get('id'),'ID',120,True)
        if not re.fullmatch(r'[A-Za-z0-9-]+',id) or id in ids:raise ValueError('Neispravan ili ponovljen ID u kopiji.')
        ids.add(id)
        title=bounded(item.get('title'),'naslov',240,True).strip();text=bounded(item.get('text'),'izvorni tekst',150000,True)
        if len(text.strip())<30:raise ValueError('Izvorni tekst mora imati najmanje 30 znakova.')
        source=bounded(item.get('source'),'izvor',400,True)
        if item.get('language') not in ('en','sr','other') or item.get('category') not in ('P','S','N','U') or item.get('status') not in ('new','review','approved'):raise ValueError('Nepodrzana oznaka jezika, kategorije ili statusa.')
        if type(item.get('synthetic')) is not bool or type(item.get('version')) is not int or item['version']<1 or not isinstance(item.get('fields'),dict):raise ValueError('Neispravna verzija ili struktura zapisa.')
        fields={}
        for key in FIELDS:
            f=item['fields'].get(key,{})
            if not isinstance(f,dict):raise ValueError('Neispravno polje: '+key+'.')
            value=bounded(f.get('value',''),key,4000);evidence=bounded(f.get('evidence',''),key+' citat',12000)
            if evidence and evidence not in text:raise ValueError('Citat ne postoji u izvornom tekstu: '+key+'.')
            fields[key]={'value':value,'evidence':evidence}
        reviewer=bounded(item.get('reviewer',''),'ocenjivac',100);notes=bounded(item.get('notes',''),'napomena',4000)
        timestamp(item.get('updatedAt'),'updatedAt')
        docs.append({'id':id,'title':title,'text':text,'source':source,'language':item['language'],'category':item['category'],'synthetic':item['synthetic'],
          'fields':fields,'notes':notes,'status':'review','reviewer':'','reviewConfirmed':False,'version':1,'createdAt':timestamp(item.get('createdAt'),'createdAt'),
          'updatedAt':at,'analysisSource':'backup-import','restoredFrom':{'version':item['version'],'status':item['status'],'reviewer':reviewer}})
    known={d['id']:d for d in existing};additions=[];conflicts=[];skipped=0
    for doc in docs:
        current=known.get(doc['id'])
        if current is None:additions.append(doc)
        elif any(current[k]!=doc[k] for k in ('text','title','source')):conflicts.append({'id':doc['id'],'title':doc['title']})
        else:skipped+=1
    return {'docs':additions,'total':len(docs),'added':len(additions),'skipped':skipped,'conflicts':conflicts,'ignoredAudit':len(backup['audit']) if isinstance(backup.get('audit'),list) else 0}
