"""Enrichment-control analysis: AUC (bootstrap CI), early enrichment, matched-pair comparison. Higher score = predicted more active."""
import csv, json, collections
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
D = Path('experiment/results/enrichment_dpp4_charge')
allr = list(csv.DictReader(open(D / 'results.csv', encoding='utf-8')))
r = [x for x in allr if x['status'] == 'ok']
y = np.array([int(x['label']) for x in r])
S = {'CNNscore': np.array([float(x['cnnscore']) for x in r]),
     'affinity (낮을수록 강함, 부호 반전)': -np.array([float(x['affinity']) for x in r]),
     '중원자 수 (크기만, 대조)': np.array([float(x['heavy']) for x in r])}
rng = np.random.default_rng(13); S['무작위 점수 (대조)'] = rng.random(len(y))
out = dict(n_active=int(y.sum()), n_decoy=int((1 - y).sum()), failed={f"label{k[0]}_{k[1]}": v for k, v in collections.Counter((x['label'], x['status']) for x in allr if x['status'] != 'ok').items()})
def boot(s):
    b = []
    for _ in range(2000):
        i = rng.integers(0, len(y), len(y))
        if 0 < y[i].sum() < len(i): b.append(roc_auc_score(y[i], s[i]))
    return np.percentile(b, [2.5, 97.5])
for n, s in S.items():
    lo, hi = boot(s); k = int(len(y) * .1); top = np.argsort(-s)[:k]
    out[n] = dict(auc=round(roc_auc_score(y, s), 3), ci=[round(lo, 3), round(hi, 3)], top10_actives=int(y[top].sum()), top10_n=k, EF10=round(y[top].mean() / y.mean(), 2))
# matched pairs: each active vs its own 5 matched decoys
grp = collections.defaultdict(lambda: {'a': None, 'd': []})
for i, x in enumerate(r):
    if x['label'] == '1': grp[x['chembl_id']]['a'] = i
    else: grp[x['matched_to']]['d'].append(i)
for n in ('CNNscore', 'affinity (낮을수록 강함, 부호 반전)'):
    s = S[n]; w = t = 0
    for g in grp.values():
        if g['a'] is None: continue
        for j in g['d']: t += 1; w += s[g['a']] > s[j]
    out[n]['pair_win'] = round(w / t, 3); out[n]['pairs'] = t
json.dump(out, open(D / 'enrichment_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v)
