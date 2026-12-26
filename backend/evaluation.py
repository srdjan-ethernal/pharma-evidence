"""Offline category-evaluation corpus snapshots; no model execution or scoring."""
import argparse, datetime, hashlib, json, sys, unicodedata
from pathlib import Path
from workspace import prepare_restore, doi, timestamp

PARTITIONS=('development','validation','test')

def digest(value):
    raw=value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()

def reference(doc):
    p=doc.get('pilot')
    if not isinstance(p,dict) or type(p.get('round')) is not int or p['round']<1:raise ValueError('Potreban je usaglasen tekuci krug.')
    reviews=p.get('reviews');decision=p.get('adjudication')
    if not isinstance(reviews,dict) or set(reviews)!= {'A','B'} or not isinstance(decision,dict):raise ValueError('Potrebne su obe procene i usaglasavanje.')
    entries=[reviews['A'],reviews['B'],decision];users=[]
    for i,entry in enumerate(entries):
        if not isinstance(entry,dict) or entry.get('category') not in (('P','S','N','U') if i<2 else ('P','S','N')):raise ValueError('Neispravna referentna kategorija.')
        user=entry.get('userId')
        if not isinstance(user,str) or not user.strip() or len(user)>120:raise ValueError('Reference zahtevaju naloge; ranije procene bez naloga nisu prihvacene.')
        users.append(user);timestamp(entry.get('at'),'referentna procena')
        rationale=entry.get('notes' if i<2 else 'reason')
        if not isinstance(rationale,str) or len(rationale.strip())<(10 if i<2 else 20) or len(rationale)>4000:raise ValueError('Nedostaje obrazlozenje reference.')
    if len(set(users))!=3:raise ValueError('A, B i adjudikator moraju imati razlicite naloge.')
    return {'round':p['round'],'category':decision['category'],'userIds':users,
      'sha256':digest({'round':p['round'],'reviews':reviews,'adjudication':decision})}

def freeze(backup,assignments,protocol,allow_synthetic=False,at=None):
    at=at or datetime.datetime.now(datetime.timezone.utc).isoformat()
    timestamp(at,'createdAt')
    if not isinstance(protocol,str) or not 1<=len(protocol.strip())<=160 or any(ord(c)<32 for c in protocol):raise ValueError('Navedi oznaku protokola (1-160 znakova).')
    # Reuse the application's bounded schema/source/citation validation, but read references from originals.
    prepare_restore(backup,[],at)
    docs=backup['docs']
    if not docs:raise ValueError('Skup je prazan.')
    if not isinstance(assignments,dict) or set(assignments)!={d['id'] for d in docs}:raise ValueError('Podela mora tacno obuhvatiti sve ID-eve u kopiji.')
    if any(not isinstance(v,str) or v not in PARTITIONS for v in assignments.values()):raise ValueError('Nepoznata particija.')
    parent={d['id']:d['id'] for d in docs};seen={}
    def find(key):
        while parent[key]!=key:parent[key]=parent[parent[key]];key=parent[key]
        return key
    for doc in sorted(docs,key=lambda d:d['id']):
        keys=[('text',digest(' '.join(unicodedata.normalize('NFKC',doc['text']).split()).lower()))]
        identifier=doi(doc['source'])
        if identifier:keys.append(('doi',identifier))
        for key in keys:
            if key in seen:parent[find(doc['id'])]=find(seen[key])
            else:seen[key]=doc['id']
    members={}
    for doc in docs:members.setdefault(find(doc['id']),[]).append(doc['id'])
    groups={}
    for ids in members.values():
        if len({assignments[i] for i in ids})>1:raise ValueError('Moguci duplikati prelaze granice particija; isti DOI/normalizovani tekst mora ostati zajedno.')
        group=digest(sorted(ids))
        for identifier in ids:groups[identifier]=group
    records=[]
    for doc in sorted(docs,key=lambda d:d['id']):
        if doc['synthetic'] and not allow_synthetic:raise ValueError('Sinteticki primeri zahtevaju --allow-synthetic i nisu klinicka evaluacija.')
        records.append({'id':doc['id'],'partition':assignments[doc['id']],'synthetic':doc['synthetic'],
          'inputSha256':digest(doc['text']),'sourceIdentifierSha256':digest(doc['source']),
          'groupSha256':groups[doc['id']],'reference':reference(doc)})
    return {'schemaVersion':1,'kind':'pharma-evidence-category-corpus','createdAt':at,'protocol':protocol.strip(),
      'allowSynthetic':bool(allow_synthetic),'counts':{p:sum(r['partition']==p for r in records) for p in PARTITIONS},'records':records}

def verify(backup,manifest):
    if not isinstance(manifest,dict) or type(manifest.get('schemaVersion')) is not int or manifest['schemaVersion']!=1 or manifest.get('kind')!='pharma-evidence-category-corpus' or type(manifest.get('allowSynthetic')) is not bool:raise ValueError('Nepodrzan manifest.')
    records=manifest.get('records')
    if not isinstance(records,list) or not records or any(not isinstance(r,dict) or not isinstance(r.get('id'),str) or not isinstance(r.get('partition'),str) for r in records):raise ValueError('Neispravni zapisi manifesta.')
    assignments={r['id']:r['partition'] for r in records}
    if len(assignments)!=len(records):raise ValueError('Ponovljen ID u manifestu.')
    rebuilt=freeze(backup,assignments,manifest.get('protocol'),manifest['allowSynthetic'],manifest.get('createdAt'))
    # Python container equality treats True == 1 == 1.0; frozen JSON scalars must retain their representation.
    if digest(rebuilt)!=digest(manifest):raise ValueError('Kopija ili manifest su promenjeni: proveri tekst, poreklo, reference, podelu i metapodatke.')
    return rebuilt['counts']

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Ponovljen JSON kljuc.')
        result[key]=value
    return result

def reject_constant(value):
    raise ValueError('Nestandardni JSON broj nije dozvoljen.')

def read_json(path):
    with Path(path).open('rb') as stream:raw=stream.read(8*1024*1024+1)
    if len(raw)>8*1024*1024:raise ValueError('Datoteka prelazi 8 MB.')
    try:return json.loads(raw,object_pairs_hook=unique_object,parse_constant=reject_constant)
    except RecursionError as error:raise ValueError('JSON dubina prelazi kapacitet parsera.') from error

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    create=sub.add_parser('freeze');create.add_argument('--workspace',required=True);create.add_argument('--assignments',required=True);create.add_argument('--protocol',required=True);create.add_argument('--output',required=True);create.add_argument('--allow-synthetic',action='store_true')
    check=sub.add_parser('verify');check.add_argument('--workspace',required=True);check.add_argument('--manifest',required=True)
    args=parser.parse_args(argv)
    try:
        backup=read_json(args.workspace)
        if args.command=='freeze':
            manifest=freeze(backup,read_json(args.assignments),args.protocol,args.allow_synthetic)
            # Exclusive create: never silently replace a frozen artifact or an input file.
            with Path(args.output).open('x',encoding='utf-8') as stream:json.dump(manifest,stream,ensure_ascii=False,indent=2);stream.write('\n')
            counts=manifest['counts']
        else:counts=verify(backup,read_json(args.manifest))
        print(json.dumps({'ok':True,'counts':counts,'modelAccuracyMeasured':False}));return 0
    except (ValueError,OSError,TypeError,KeyError) as error:
        print('Evaluacioni manifest: '+str(error),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
