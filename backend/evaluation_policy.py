"""Explicit, corpus-bound policy and descriptive category tables; no clinical scores."""
import argparse,copy,datetime,json,math,sys
from pathlib import Path
from evaluation import PARTITIONS,read_json,digest
from prediction_matching import match_predictions

POLICY_KEYS={'schemaVersion','label','protocol','manifestSha256','partitions','positiveCategories','minimumDecidedCoverage','abstentions','missing'}

def validate_policy(policy,manifest):
    if not isinstance(policy,dict) or set(policy)!=POLICY_KEYS or type(policy.get('schemaVersion')) is not int or policy['schemaVersion']!=1:raise ValueError('Nepodrzana ili nepotpuna politika.')
    label=policy['label']
    if not isinstance(label,str) or not 1<=len(label.strip())<=160 or any(ord(c)<32 for c in label):raise ValueError('Navedi kratku oznaku politike.')
    if policy['protocol']!=manifest.get('protocol') or policy['manifestSha256']!=digest(manifest):raise ValueError('Politika ne pripada ovom manifestu i protokolu.')
    for key,allowed in [('partitions',PARTITIONS),('positiveCategories',('P','S'))]:
        values=policy[key]
        if not isinstance(values,list) or not values or any(not isinstance(v,str) or v not in allowed for v in values) or len(set(values))!=len(values):raise ValueError('Neispravan izbor: '+key)
    minimum=policy['minimumDecidedCoverage']
    if type(minimum) not in (int,float) or not math.isfinite(minimum) or not 0<=minimum<=1:raise ValueError('Minimum obuhvata mora biti broj 0-1.')
    if policy['abstentions']!='separate' or policy['missing']!='separate':raise ValueError('U i nedostajuci izlazi moraju ostati zasebne kategorije.')

def policy_report(reference_workspace,manifest,prediction_workspace,policy):
    validate_policy(policy,manifest)
    # Recompute from the original inputs, never trust edited matching-report totals.
    matching=match_predictions(reference_workspace,manifest,prediction_workspace)
    selected=[r for r in matching['records'] if r['partition'] in policy['partitions']]
    columns=('P','S','N','U','MISSING')
    matrix={key:{column:0 for column in columns} for key in ('P','S','N')}
    grouped={key:{column:0 for column in ('positive','negative','U','MISSING')} for key in ('positive','negative')}
    exclusions={};positives=set(policy['positiveCategories'])
    for row in selected:
        expected=row['referenceCategory'];actual=row['predictionCategory'] if row['status']=='matched' else 'MISSING'
        matrix[expected][actual]+=1
        group='positive' if expected in positives else 'negative'
        actual_group=actual if actual in ('U','MISSING') else 'positive' if actual in positives else 'negative'
        grouped[group][actual_group]+=1
        if actual=='MISSING':exclusions[row['reason']]=exclusions.get(row['reason'],0)+1
    total=len(selected);abstentions=sum(matrix[k]['U'] for k in matrix);missing=sum(matrix[k]['MISSING'] for k in matrix)
    decided=total-abstentions-missing;coverage=decided/total if total else None
    status='no_records' if total==0 else 'coverage_met' if coverage>=policy['minimumDecidedCoverage'] else 'insufficient_coverage'
    return {'schemaVersion':1,'kind':'pharma-evidence-descriptive-policy-report','createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'manifestSha256':digest(manifest),'policySha256':digest(policy),'policy':copy.deepcopy(policy),'status':status,
      'counts':{'total':total,'matched':total-missing,'decided':decided,'abstentions':abstentions,'missing':missing,
        'synthetic':sum(r['synthetic'] for r in selected),'omittedByPartition':len(matching['records'])-total,'extraPredictionRecords':len(matching['extraPredictionIds'])},
      'decidedCoverage':{'numerator':decided,'denominator':total,'value':coverage},'categoryCounts':matrix,'groupedCounts':grouped,
      'exclusionCounts':dict(sorted(exclusions.items())),'configuration':matching['configuration'],'modelAccuracyMeasured':False,
      'interpretation':'Descriptive comparison to exported pilot annotations; coverage status is not a model-performance or clinical pass.'}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('reference-workspace','manifest','predictions','policy','output'):parser.add_argument('--'+name,required=True)
    args=parser.parse_args(argv)
    try:
        report=policy_report(read_json(args.reference_workspace),read_json(args.manifest),read_json(args.predictions),read_json(args.policy))
        with Path(args.output).open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2);stream.write('\n')
        print(json.dumps({'ok':True,'status':report['status'],'counts':report['counts'],'decidedCoverage':report['decidedCoverage'],'modelAccuracyMeasured':False}));return 0
    except (ValueError,OSError,TypeError,KeyError) as error:
        print('Politika evaluacije: '+str(error),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
