"""Self-declared pilot category annotations, separate from clinical record approval."""
import copy,unicodedata

def pilot_name(value):return ' '.join(unicodedata.normalize('NFKC',value or '').split()).lower()
def pilot_text(value,label,minimum,maximum):
    if not isinstance(value,str) or len(value.strip())<minimum or len(value)>maximum:raise ValueError(f'{label}: potrebno je {minimum}-{maximum} znakova.')
    return value.strip()
def apply_pilot_action(doc,data,at):
    if type(data.get('version')) is not int or data['version']!=doc['version']:raise ValueError('Zapis je promenjen. Osveži pre nastavka.')
    if doc['status']=='approved':raise ValueError('Odobren zapis prvo ponovo otvori u stručnom pregledu.')
    next=copy.deepcopy(doc);p=copy.deepcopy(doc.get('pilot',{'round':1,'reviews':{},'adjudication':None,'history':[]}))
    reviewer=pilot_text(data.get('reviewer'),'Ime ocenjivača',2,100);kind=data.get('type')
    if kind=='submit':
        slot=data.get('slot')
        if slot not in ('A','B'):raise ValueError('Izaberi ocenjivača A ili B.')
        if slot in p['reviews']:raise ValueError('Procena je već predata. Za promenu pokreni novi krug.')
        if data.get('category') not in ('P','S','N','U'):raise ValueError('Izaberi kategoriju.')
        if data.get('confirmed') is not True:raise ValueError('Potvrdi pregled izvornog teksta.')
        other=p['reviews'].get('B' if slot=='A' else 'A')
        if other and pilot_name(other['reviewer'])==pilot_name(reviewer):raise ValueError('A i B moraju imati različita imena ocenjivača.')
        p['reviews'][slot]={'reviewer':reviewer,'category':data['category'],'notes':pilot_text(data.get('notes'),'Obrazloženje',10,4000),'at':at}
        action='pilot.reviewed'
    elif kind=='adjudicate':
        if not p['reviews'].get('A') or not p['reviews'].get('B'):raise ValueError('Prvo su potrebne obe procene.')
        if p['adjudication']:raise ValueError('Ovaj krug je već usaglašen.')
        if data.get('category') not in ('P','S','N'):raise ValueError('Završna kategorija mora biti P, S ili N.')
        if any(pilot_name(v['reviewer'])==pilot_name(reviewer) for v in p['reviews'].values()):raise ValueError('Usaglašavanje vodi treći ocenjivač.')
        if data.get('confirmed') is not True:raise ValueError('Potvrdi završnu procenu.')
        p['adjudication']={'reviewer':reviewer,'category':data['category'],'reason':pilot_text(data.get('reason'),'Razlog usaglašavanja',20,4000),'at':at}
        action='pilot.adjudicated'
    elif kind=='new-round':
        if not p['reviews']:raise ValueError('Nema prethodnih procena za arhiviranje.')
        if data.get('confirmed') is not True:raise ValueError('Potvrdi pokretanje novog kruga.')
        if len(p['history'])>=20:raise ValueError('Dostignuto je 20 arhiviranih krugova. Izvezi podatke pre nastavka istraživanja.')
        reason=pilot_text(data.get('reason'),'Razlog novog kruga',10,4000)
        p['history'].append({'round':p['round'],'reviews':p['reviews'],'adjudication':p['adjudication'],'closedAt':at,'closedBy':reviewer,'reason':reason})
        p['round']+=1;p['reviews']={};p['adjudication']=None;action='pilot.restarted'
    else:raise ValueError('Nepoznata pilot radnja.')
    next['pilot']=p;next['version']+=1;next['updatedAt']=at
    return {'doc':next,'action':action,'actor':reviewer,'detail':f"Krug {p['round']}"+(' · '+data['slot'] if kind=='submit' else '')}
