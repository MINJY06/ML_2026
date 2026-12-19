"""Final selection for the REINVENT extension, using the same rule as final_selection.py.

Four steps, in the same order and with the same constants as the main run:
  1. Pareto front on three objectives kept apart (CNNscore high, affinity low, predicted pIC50 high)
  2. max(hERG, AMES, DILI) <= 0.45
  3. drop molecules whose predicted logS sits on the -4 +/- 0.70 border
  4. one molecule per Murcko scaffold (highest CNNscore; ties by generated ID)

Then the novelty judgement the course asks for: a generated molecule is counted as new
only when it matches no seed and no ChEMBL parent, with and without stereochemistry.

Writes results/reinvent/selection.csv and results/reinvent/selection_summary.json.
Usage: python -X utf8 experiment/scripts/reinvent_selection.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ADMET_CUT = 0.45          # same constant as final_selection.py
LOGS_BORDER = 0.70        # same half-width as the main run

R = Path(__file__).resolve().parents[1] / 'results' / 'reinvent'


def main():
    dock = pd.read_csv(R / 'dock' / 'results.csv')
    filt = pd.read_csv(R / 'filter.csv')
    ok = dock[dock.status == 'ok']
    d = ok.merge(filt, left_on='chembl_id', right_on='gen_id', suffixes=('', '_f'))
    assert len(d) == len(ok), f'merge lost rows: {len(ok)} -> {len(d)}'
    d = d.rename(columns={'cnnscore': 'cnn', 'affinity': 'aff', 'pred_pIC50_x': 'pic50'})
    if 'pic50' not in d:
        d = d.rename(columns={'pred_pIC50': 'pic50'})
    d = d.reset_index(drop=True)

    # --- step 1: Pareto front, three objectives as "larger is better" -------------
    O = np.c_[d.cnn.values, -d.aff.values, d.pic50.values]
    front = [i for i in range(len(d))
             if not (np.all(O >= O[i], axis=1) & np.any(O > O[i], axis=1)).any()]
    d['pareto'] = 0
    d.loc[front, 'pareto'] = 1

    # --- step 2 and 3 -------------------------------------------------------------
    d['admet_pass'] = (d.admet_max <= ADMET_CUT).astype(int)
    d['logS_border_flag'] = d.logS_border.astype(int)

    p = d[d.pareto == 1]
    after_admet = p[p.admet_pass == 1]
    after_border = after_admet[after_admet.logS_border_flag == 0]

    # --- step 4: one per scaffold -------------------------------------------------
    rep = (after_border.sort_values(['cnn', 'gen_id'], ascending=[False, True])
                       .drop_duplicates('scaffold', keep='first'))

    # --- novelty, strict and loose ------------------------------------------------
    b = lambda f, c: f[c].astype(bool)
    loose = lambda f: (~b(f, 'is_seed')) & (~b(f, 'in_chembl'))
    strict = lambda f: loose(f) & (~b(f, 'seed_flat_match')) & (~b(f, 'in_chembl_flat_only'))

    final = rep[strict(rep)]
    dropped_not_new = rep[~strict(rep)]

    keep = ['gen_id', 'seed_ids', 'best_tanimoto', 'smiles', 'scaffold', 'charge',
            'cnn', 'aff', 'pic50', 'admet_max', 'hERG', 'AMES', 'DILI', 'pred_logS',
            'logS_border_flag', 'is_seed', 'seed_flat_match', 'in_chembl',
            'in_chembl_flat_only', 'pareto']
    keep = [c for c in keep if c in rep.columns]
    out = rep[keep].sort_values('cnn', ascending=False)
    out.insert(1, 'counted_as_new', strict(out).astype(int).values)
    out.to_csv(R / 'selection.csv', index=False, encoding='utf-8-sig')

    seed_counts = final.seed_ids.value_counts().to_dict()
    summary = dict(
        docked_ok=int(len(d)),
        pareto=int(len(p)),
        after_admet=int(len(after_admet)),
        after_logS_border=int(len(after_border)),
        after_scaffold=int(len(rep)),
        final_new=int(len(final)),
        dropped_as_not_new=int(len(dropped_not_new)),
        dropped_ids=sorted(dropped_not_new.gen_id.tolist()),
        scaffolds=int(final.scaffold.nunique()),
        productive_seeds=seed_counts,
        seeds_with_no_survivor=int(filt[b(filt, 'is_seed')].gen_id.nunique() - len(seed_counts)),
        admet_cut=ADMET_CUT,
        logS_border_halfwidth=LOGS_BORDER,
        cnn_max=round(float(final.cnn.max()), 3),
        aff_min=round(float(final.aff.min()), 2),
    )
    json.dump(summary, open(R / 'selection_summary.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in summary.items():
        print(f'{k:24} {v}')
    print('\nwrote selection.csv, selection_summary.json')


if __name__ == '__main__':
    main()
