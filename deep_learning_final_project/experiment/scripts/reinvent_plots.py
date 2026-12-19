"""REINVENT extension figures.
Figure 1: screening funnel (generated -> stage2 -> solubility -> activity+ADMET -> oral -> docked ok)
Figure 2: scatter of docked generated molecules (CNN vs affinity) with seed scores overlaid
Output: results/reinvent/reinvent_funnel.png, results/reinvent/reinvent_scatter.png
Usage: python -X utf8 experiment/scripts/reinvent_plots.py"""
import json
from pathlib import Path

import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

R = Path('experiment/results'); OUT = R / 'reinvent'
plt.rcParams['font.family'] = 'DejaVu Sans'


def funnel():
    s = json.load(open(OUT / 'filter_summary.json'))
    n = json.load(open(OUT / 'novelty_summary.json'))
    d = json.load(open(OUT / 'dock_summary.json'))
    labels = ['Generated\n(unique valid)', 'New\n(no exact seed/ChEMBL match)', 'Hard rules\n(stage 2)',
              'Solubility\n(rule B)', 'Activity\n(pIC50≥6)', 'ADMET\n(hERG/AMES/DILI≤0.5)',
              'Activity+ADMET', 'Oral priority', 'Docked OK']
    vals = [s['unique_valid'], s['new_molecules'], s['stage2_pass_new'],
            s['sequential_new_only']['rule_B']['solubility'],
            s['sequential_new_only']['rule_B']['activity'],
            s['sequential_new_only']['rule_B']['admet'],
            s['sequential_new_only']['rule_B']['joint'],
            s['sequential_new_only']['rule_B']['oral_priority'],
            d['ok']]
    fig, ax = plt.subplots(figsize=(5.5, 5))
    colors = plt.cm.YlGnBu(np.linspace(.25, .85, len(vals)))
    H, n_stages = .82, len(vals)
    for i in range(n_stages):
        top = np.log10(max(vals[i], 1)) / np.log10(max(vals)) if vals[i] > 0 else .02
        bot = np.log10(max(vals[min(i + 1, n_stages - 1)], 1)) / np.log10(max(vals)) if i < n_stages - 1 else top
        ax.fill([-top, top, bot, -bot], [-i, -i, -i - H, -i - H], color=colors[i], alpha=.92, lw=0)
        ax.text(0, -i - H / 2, f'{vals[i]:,}', ha='center', va='center', color='white', fontsize=8.5, fontweight='bold')
        ax.text(-1.04, -i - H / 2, labels[i], ha='right', va='center', fontsize=7.5)
    ax.set_xlim(-1.04, 1.04); ax.set_ylim(-n_stages, .1); ax.axis('off')
    ax.set_title('REINVENT screening funnel (width ∝ log₁₀ count)', fontsize=9)
    fig.subplots_adjust(left=.38, right=.99, top=.94, bottom=.02)
    fig.savefig(OUT / 'reinvent_funnel.png', dpi=200); plt.close(fig)
    print('reinvent_funnel.png')


def scatter():
    dock = pd.read_csv(OUT / 'dock/results.csv')
    ok = dock[dock.status == 'ok'].copy()
    ok['cnnscore'] = ok.cnnscore.astype(float); ok['affinity'] = ok.affinity.astype(float)
    seeds = pd.read_csv(R / 'finalist_review/summary.csv')

    sel = pd.read_csv(OUT / 'selection.csv')
    sel = sel[sel.counted_as_new == 1]

    fig, ax = plt.subplots(figsize=(6.5, 5))
    ax.scatter(ok.affinity, ok.cnnscore, s=8, c='#ccd4d7', alpha=.55,
               label=f'REINVENT docked (n={len(ok):,})', rasterized=True)
    ax.scatter(sel.aff, sel.cnn, s=46, c='#ae5a16', edgecolor='k', linewidths=.5, marker='^',
               zorder=4, label=f'selected by the same rule (n={len(sel)})')
    ax.scatter(seeds.affinity, seeds.cnnscore, s=78, c='#096b55', edgecolor='k', linewidths=.5,
               marker='D', zorder=5, label=f'seed candidates (n={len(seeds)})')
    # Seed labels only, stacked alternately above and below so they never collide.
    for j, r in enumerate(seeds.sort_values('affinity').itertuples()):
        dy = (13, -17, 25, -27)[j % 4]
        ax.annotate(r.chembl_id.replace('CHEMBL', ''), (r.affinity, r.cnnscore),
                    xytext=(0, dy), textcoords='offset points', fontsize=6.5, ha='center',
                    arrowprops=dict(arrowstyle='-', lw=.4, color='#444'))
    ax.set(xlabel='GNINA affinity (kcal/mol)', ylabel='GNINA CNN pose score')
    ax.set_ylim(top=1.07)  # headroom so the stacked seed labels clear the title
    ax.invert_xaxis(); ax.legend(fontsize=7, loc='lower left', framealpha=.95)
    ax.set_title('REINVENT-generated molecules against the seed candidates\n'
                 '(triangles passed the main run\'s four selection steps)', fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / 'reinvent_scatter.png', dpi=200); plt.close(fig)
    print('reinvent_scatter.png')


if __name__ == '__main__':
    funnel(); scatter(); print('done')
