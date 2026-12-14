"""All docked (scored) candidates: docking score, predicted activity and ADMET distributions in one figure."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

for f in ('Malgun Gothic', 'NanumGothic', 'AppleGothic'):
    if any(f == x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams['font.family'] = f; break
plt.rcParams['axes.unicode_minus'] = False

A = Path(__file__).resolve().parents[1] / 'results/full4970/analysis'
d = list(csv.DictReader(open(A / 'scored_all.csv', encoding='utf-8')))
g = lambda k: np.array([float(x[k]) for x in d])
cnn, aff, pic, herg, ames, dili = (g(k) for k in ('cnn', 'aff', 'pic50', 'hERG', 'AMES', 'DILI'))
pareto = np.array([int(x['pareto']) for x in d], bool)
n = len(d)

fig, ax = plt.subplots(2, 3, figsize=(16, 9))
# (a) docking: CNNscore vs affinity, colored by predicted pIC50
s = ax[0, 0].scatter(cnn, aff, c=pic, s=7, cmap='viridis', alpha=.7, linewidths=0)
ax[0, 0].scatter(cnn[pareto], aff[pareto], s=34, facecolors='none', edgecolors='red', linewidths=1, label=f'파레토 전선 {pareto.sum()}개')
ax[0, 0].invert_yaxis(); ax[0, 0].set_xlabel('CNNscore (높을수록 자세가 그럴듯함)'); ax[0, 0].set_ylabel('affinity kcal/mol (아래쪽일수록 강한 결합 추정)')
ax[0, 0].set_title(f'(a) 도킹 점수, 전체 {n:,}개'); ax[0, 0].legend(loc='lower left', fontsize=9)
fig.colorbar(s, ax=ax[0, 0]).set_label('예측 pIC50 (높을수록 활성 예측)')
# (b) CNNscore vs predicted pIC50
ax[0, 1].scatter(cnn, pic, s=7, alpha=.5, linewidths=0, color='#3b6ea5')
ax[0, 1].scatter(cnn[pareto], pic[pareto], s=34, facecolors='none', edgecolors='red', linewidths=1)
ax[0, 1].axhline(6, color='gray', ls='--', lw=1); ax[0, 1].text(cnn.min(), 5.85, '점선: 통과 기준 pIC50 ≥ 6', fontsize=9, color='gray', va='top')
ax[0, 1].set_ylim(5.5, None)
ax[0, 1].set_xlabel('CNNscore'); ax[0, 1].set_ylabel('예측 pIC50'); ax[0, 1].set_title('(b) 도킹 자세 점수와 예측 활성')
# (c) affinity vs predicted pIC50
ax[0, 2].scatter(aff, pic, s=7, alpha=.5, linewidths=0, color='#3b6ea5')
ax[0, 2].scatter(aff[pareto], pic[pareto], s=34, facecolors='none', edgecolors='red', linewidths=1)
ax[0, 2].invert_xaxis(); ax[0, 2].set_xlabel('affinity kcal/mol (오른쪽일수록 강한 결합 추정)'); ax[0, 2].set_ylabel('예측 pIC50'); ax[0, 2].set_title('(c) 결합 에너지 추정과 예측 활성')
# (d-f) ADMET risk histograms
for a, v, name in ((ax[1, 0], herg, 'hERG'), (ax[1, 1], ames, 'AMES'), (ax[1, 2], dili, 'DILI')):
    a.hist(v, bins=50, range=(0, .5), color='#8aa7c7', edgecolor='white')
    for t, c, ls in ((.40, '#e0a030', ':'), (.45, '#d06020', '--'), (.50, 'red', '-')):
        a.axvline(t, color=c, ls=ls, lw=1.4)
    a.set_xlabel(f'{name} 점수 (낮을수록 위험 낮음)'); a.set_ylabel('후보 수')
    a.set_title(f'({"def"[("hERG","AMES","DILI").index(name)]}) {name}: 0.40 초과 {int((v>.40).sum()):,}개, 0.45 초과 {int((v>.45).sum()):,}개')
fig.suptitle(f'DPP-4 경구 우선군 도킹 완료 후보 전체 ({n:,}개). 점선: ADMET 0.40(노랑)·0.45(주황)·0.50(빨강, 통과 기준). 빨간 원: 파레토 전선', fontsize=12)
fig.tight_layout(rect=(0, 0, 1, .96))
out = A / 'all_docked_overview.png'; fig.savefig(out, dpi=150); print(out, n)
