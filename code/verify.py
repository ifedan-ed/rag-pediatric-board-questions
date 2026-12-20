"""Reproduce Table 3 from the three released CSVs. Python 3.9+, no dependencies."""
from pathlib import Path
import csv
from collections import Counter
root=Path(__file__).resolve().parents[1]
def read(name):
    with (root/'data'/name).open(newline='') as f:
        return list(csv.DictReader(f))
def write(name,rows):
    (root/'results').mkdir(exist_ok=True)
    with (root/'results'/name).open('w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
def indexed(rows,keys):
    result={tuple(r[k] for k in keys):r for r in rows}
    if len(result)!=len(rows): raise ValueError('Duplicate key')
    return result
ratings=indexed(read('passage_audit.csv'),['qid','rating'])
docs=indexed(read('retrieval_november_2026.csv'),['qid'])
answers=read('answers.csv')
aug=indexed([r for r in answers if r['run']=='august_2026'],['model','qid','condition'])
assert len(aug)==6000 and len(ratings)==360 and len(docs)==300
classes=['Selected alternative supported','Other, insufficient','Other, sufficient',
         'Sufficient and key supported','Other reconstructed sets']
pairs=[]
totals=Counter()
for (m,q,c),d in sorted(aug.items()):
    if c!='direct': continue
    r=aug[m,q,'retrieval']
    a=ratings[q,'primary']
    alt=a['supported_other_letter']
    assert str(bool(alt))==a['passages_support_another_option']
    sufficient=a['sufficient_to_identify_key']=='True'
    key=a['a_passage_supports_key']=='True'
    matched=r['retrieval_doc_ids'].split()==docs[q,]['source_doc_ids_in_rank_order'].split()
    same=bool(alt) and alt==r['selected']
    kind={('1','1'):'both correct',('0','0'):'both incorrect',('1','0'):'correct to incorrect',('0','1'):'incorrect to correct'}[d['correct'],r['correct']]
    totals[kind]+=1
    totals[kind,'sufficient']+=sufficient
    totals['matched']+=matched
    if d['correct']==r['correct']: continue
    if d['correct']=='1':
        index=0 if same else (2 if sufficient else 1)
        totals['any alternative']+=bool(alt)
    else:
        index=3 if sufficient and key else 4
    pairs.append(dict(model=m,qid=q,change=kind,direct=d['selected'],retrieval=r['selected'],
                      supported_other_letter=alt,option_match=same,sufficient=sufficient,
                      supports_key=key,ordered_documents_match=matched,category=classes[index]))
write('discordant_pairs.csv',pairs)
summary=[]
for i,label in enumerate(classes):
    rows=[p for p in pairs if p['category']==label]
    summary.append(dict(change=rows[0]['change'],category=label,all_n=len(rows),
                        matched_n=sum(p['ordered_documents_match'] for p in rows)))
write('table3.csv',summary)
print(summary,totals)
assert [(r['all_n'],r['matched_n']) for r in summary]==[(63,53),(59,53),(38,30),(79,61),(54,35)]
assert len(pairs)==293 and totals['matched']==2435 and totals['any alternative']==80
for field in ['passage_ratings_in_rank_order','sufficient_to_identify_key','a_passage_supports_key','supported_other_letter']:
    comparisons=[]
    for (q,k),r in ratings.items():
        if k=='second':
            comparisons.extend(zip(r[field].split('; '),ratings[q,'primary'][field].split('; ')))
    print(field,sum(a==b for a,b in comparisons),len(comparisons))
for run in ['november_2026_repeat1','november_2026_repeat2','august_2026']:
    rows=[r for r in answers if r['run']==run and r['condition']==('retrieval' if run=='august_2026' else 'direct')]
    print(run,sum(r['selected']!=aug[r['model'],r['qid'],'direct']['selected'] for r in rows),len(rows))
