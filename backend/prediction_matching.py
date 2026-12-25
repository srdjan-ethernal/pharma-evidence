"""Offline matching of frozen category references to initial checked model outputs."""
import argparse,datetime,json,math,re,sys,uuid
from pathlib import Path
from collections import Counter
from evaluation import verify,read_json,digest,PARTITIONS
from workspace import prepare_restore,FIELDS
from provenance import model_label

def checked_run(doc,record):
    run=doc.get('analysisRun')
    if not isinstance(run,dict):return None,'missing_run'
    if digest(doc['text'])!=record['inputSha256'] or digest(doc['source'])!=record['sourceIdentifierSha256'] or doc['synthetic']!=record['synthetic']:return None,'source_mismatch'
    try:
        if type(run.get('schemaVersion')) is not int or run['schemaVersion']!=1 or run.get('kind')!='model':raise ValueError()
        run_id=str(uuid.UUID(run['runId']))
        if run.get('inputSha256')!=record['inputSha256'] or type(run.get('inputCharacters')) is not int or run['inputCharacters']!=len(doc['text']):raise ValueError()
        if type(run.get('inputDocumentVersion')) is not int or run['inputDocumentVersion']<1:raise ValueError()
        times=[datetime.datetime.fromisoformat(run[k].replace('Z','+00:00')) for k in ('startedAt','completedAt')]
        if any(t.utcoffset() is None for t in times) or times[1]<times[0]:raise ValueError()
        if not isinstance(run.get('promptSha256'),str) or not re.fullmatch('[a-f0-9]{64}',run['promptSha256']):raise ValueError()
        prediction=run['prediction']
        if not isinstance(prediction,dict) or prediction.get('category') not in ('P','S','N','U'):raise ValueError()
        warnings=prediction['warnings']
        if not isinstance(warnings,list) or len(warnings)>100 or any(not isinstance(w,str) or len(w)>4000 for w in warnings):raise ValueError()
        if warnings and prediction['category']!='U':raise ValueError()
        fields=prediction['fields']
        if not isinstance(fields,dict) or set(fields)!=set(FIELDS):raise ValueError()
        for f in fields.values():
            if not isinstance(f,dict) or any(not isinstance(f.get(k),str) for k in ('value','evidence')):raise ValueError()
            if len(f['value'])>4000 or len(f['evidence'])>12000 or (f['value'] and not f['evidence']) or (f['evidence'] and f['evidence'] not in doc['text']):raise ValueError()
        parameters=run['parameters']
        if not isinstance(parameters,dict) or set(parameters)!={'temperature','max_tokens'}:raise ValueError()
        temp=parameters['temperature'];tokens=parameters['max_tokens']
        if type(temp) not in (int,float) or not math.isfinite(temp) or not 0<=temp<=2 or type(tokens) is not int or not 1<=tokens<=128000:raise ValueError()
    except (KeyError,ValueError,TypeError,AttributeError):return None,'invalid_run'
    try:
        config={k:model_label(run.get(k),required=True) for k in ('requestedModel','declaredRevision','declaredQuantization','declaredRuntime','adapterVersion','promptVersion')}
        config.update(reportedModel=model_label(run.get('reportedModel')),promptSha256=run['promptSha256'],parameters=dict(parameters))
    except ValueError:return None,'incomplete_configuration'
    return {'runId':run_id,'category':prediction['category'],'warningCount':len(warnings),'configuration':config},None

def match_predictions(reference_workspace,manifest,prediction_workspace):
    verify(reference_workspace,manifest)
    at=datetime.datetime.now(datetime.timezone.utc).isoformat()
    prepare_restore(prediction_workspace,[],at)
    docs={d['id']:d for d in prediction_workspace['docs']};rows=[];configs={};used=set()
    for record in manifest['records']:
        row={'id':record['id'],'partition':record['partition'],'synthetic':record['synthetic'],'referenceCategory':record['reference']['category']}
        doc=docs.get(record['id'])
        result,reason=checked_run(doc,record) if doc else (None,'missing_prediction_document')
        if reason:row.update(status='excluded',reason=reason)
        else:
            if result['runId'] in used:raise ValueError('Isti ID obrade se ponavlja za vise zapisa.')
            used.add(result['runId']);signature=digest(result['configuration']);configs[signature]=result['configuration']
            row.update(status='matched',runId=result['runId'],predictionCategory=result['category'],warningCount=result['warningCount'],configurationSha256=signature)
        rows.append(row)
    if len(configs)>1:raise ValueError('Uparene obrade imaju razlicite konfiguracije; pripremi zasebne snimke za svaku konfiguraciju.')
    counts={}
    for partition in PARTITIONS:
        selected=[r for r in rows if r['partition']==partition]
        counts[partition]={'total':len(selected),'matched':sum(r['status']=='matched' for r in selected),'excluded':sum(r['status']=='excluded' for r in selected),'abstentions':sum(r.get('predictionCategory')=='U' for r in selected)}
    return {'schemaVersion':1,'kind':'pharma-evidence-category-matching','createdAt':at,'manifestSha256':digest(manifest),
      'protocol':manifest['protocol'],'modelAccuracyMeasured':False,'configuration':next(iter(configs.values()),None),
      'counts':counts,'exclusionCounts':dict(sorted(Counter(r['reason'] for r in rows if r['status']=='excluded').items())),
      'extraPredictionIds':sorted(set(docs)-{r['id'] for r in rows}),'records':rows}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('reference-workspace','manifest','predictions','output'):parser.add_argument('--'+name,required=True)
    args=parser.parse_args(argv)
    try:
        report=match_predictions(read_json(args.reference_workspace),read_json(args.manifest),read_json(args.predictions))
        with Path(args.output).open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2);stream.write('\n')
        print(json.dumps({'ok':True,'counts':report['counts'],'exclusionCounts':report['exclusionCounts'],'extraPredictionRecords':len(report['extraPredictionIds']),'modelAccuracyMeasured':False}));return 0
    except (ValueError,OSError,TypeError,KeyError) as error:
        print('Uparivanje modelskih izlaza: '+str(error),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
