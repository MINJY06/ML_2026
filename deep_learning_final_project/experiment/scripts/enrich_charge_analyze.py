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
rng = np.random.default_rng(13)
# 무작위 대조군은 난수 '한 번'이 아니라 여러 번의 평균으로 구한다.
# 난수 1회의 AUC는 대략 [0.44, 0.57] 범위에서 흔들리므로, 한 번 뽑은 값을
# 기준선으로 쓰면 해석이 뒤집힐 수 있다. 이론적 기댓값은 정확히 0.500 이다.
_ = rng.random(len(y))  # 기존에 보고된 부트스트랩 CI를 그대로 재현하기 위해 난수 스트림을 동일하게 소비
NULL_DRAWS = 5000
rng_null = np.random.default_rng(10013)
null = np.array([roc_auc_score(y, rng_null.random(len(y))) for _ in range(NULL_DRAWS)])
out = dict(n_active=int(y.sum()), n_decoy=int((1 - y).sum()), failed={f"label{k[0]}_{k[1]}": v for k, v in collections.Counter((x['label'], x['status']) for x in allr if x['status'] != 'ok').items()})
def boot(s):
    b = []
    for _ in range(2000):
        i = rng.integers(0, len(y), len(y))
        if 0 < y[i].sum() < len(i): b.append(roc_auc_score(y[i], s[i]))
    return np.percentile(b, [2.5, 97.5])
AUC = {}
for n, s in S.items():
    lo, hi = boot(s); k = int(len(y) * .1); top = np.argsort(-s)[:k]
    AUC[n] = roc_auc_score(y, s)
    out[n] = dict(auc=round(AUC[n], 3), ci=[round(lo, 3), round(hi, 3)], top10_actives=int(y[top].sum()), top10_n=k, EF10=round(y[top].mean() / y.mean(), 2))
# 무작위 기준선(이론값 0.500)과 그 표집분포, 그리고 각 점수의 p-value
out['무작위 점수 (대조)'] = dict(auc=round(float(null.mean()), 3),
    ci=[round(float(np.percentile(null, 2.5)), 3), round(float(np.percentile(null, 97.5)), 3)],
    draws=NULL_DRAWS, theoretical=0.5, note='난수 1회가 아니라 %d회 평균' % NULL_DRAWS)
for n in S:
    out[n]['p_vs_random'] = round(float((null >= AUC[n]).mean()), 4)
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
