"""REINVENT output -> validity, duplicates, relation to the seeds and to ChEMBL (no filters, no docking).
Input : results/reinvent/generated.csv (REINVENT4 Mol2Mol sampling output), results/reinvent/seed.smi
Output: results/reinvent/novelty.csv (one row per unique valid generated molecule, id GEN00001..; never a ChEMBL ID),
        results/reinvent/novelty_summary.json
ChEMBL comparison: canonical isomeric SMILES and canonical flat (stereo-free) SMILES of all 2,789,237 unique parent structures
(results/deduplicated/unique_parents.csv). A match means the 'generated' molecule is already a known ChEMBL structure.
Usage: python -X utf8 experiment/scripts/reinvent_novelty.py"""
import json
from multiprocessing import Pool
from pathlib import Path

import pandas as pd
from rdkit import Chem, RDLogger

RDLogger.DisableLog('rdApp.*')
R = Path('experiment/results'); OUT = R / 'reinvent'


def canon(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return None, None
    return Chem.MolToSmiles(m), Chem.MolToSmiles(m, isomericSmiles=False)


def main():
    g = pd.read_csv(OUT / 'generated.csv')
    seeds = pd.read_csv(OUT / 'seed.smi', sep='\t', header=None, names=['smiles', 'seed_id'])
    n_raw = len(g)
    c = [canon(s) for s in g.SMILES]
    g['canon'] = [x[0] for x in c]; g['flat'] = [x[1] for x in c]
    valid = g[g.canon.notna()].copy()
    # seed -> generated bookkeeping: which seeds produced each molecule
    sid = {canon(a)[0]: b for a, b in zip(seeds.smiles, seeds.seed_id)}   # REINVENT writes Input_SMILES in its own canonical form
    valid['seed_id'] = [sid.get(canon(x)[0]) for x in valid.Input_SMILES]
    assert valid.seed_id.notna().all()
    agg = valid.groupby('canon').agg(n_seeds=('seed_id', 'nunique'), seed_ids=('seed_id', lambda x: ';'.join(sorted(set(x)))),
                                     best_tanimoto=('Tanimoto', 'max'), min_nll=('NLL', 'min'), smiles=('SMILES', 'first'), flat=('flat', 'first')).reset_index()
    sc = {Chem.MolToSmiles(Chem.MolFromSmiles(s)) for s in seeds.smiles}; sf = {Chem.MolToSmiles(Chem.MolFromSmiles(s), isomericSmiles=False) for s in seeds.smiles}
    agg['is_seed'] = agg.canon.isin(sc); agg['seed_flat_match'] = agg.flat.isin(sf) & ~agg.is_seed

    par = pd.read_csv(R / 'deduplicated/unique_parents.csv', usecols=['chembl_id', 'parent_smiles'])
    with Pool(6) as p:
        pc = p.map(canon, par.parent_smiles.tolist(), chunksize=20000)
    par['canon'] = [x[0] for x in pc]; par['flat'] = [x[1] for x in pc]
    exact = par.dropna().drop_duplicates('canon').set_index('canon').chembl_id
    flat = par.dropna().drop_duplicates('flat').set_index('flat').chembl_id
    agg['chembl_exact_match'] = agg.canon.map(exact)
    agg['chembl_flat_match'] = agg.flat.map(flat)
    agg['in_chembl'] = agg.chembl_exact_match.notna()
    agg['in_chembl_flat_only'] = agg.chembl_flat_match.notna() & ~agg.in_chembl
    agg = agg.sort_values(['is_seed', 'min_nll', 'canon']).reset_index(drop=True)
    agg.insert(0, 'gen_id', [f'GEN{i + 1:05d}' for i in range(len(agg))])
    agg.drop(columns='flat').to_csv(OUT / 'novelty.csv', index=False)
    out = dict(raw_rows=n_raw, valid_rows=len(valid), invalid=n_raw - len(valid), unique_valid=len(agg),
               identical_to_a_seed=int(agg.is_seed.sum()), stereo_variant_of_a_seed=int(agg.seed_flat_match.sum()),
               already_in_chembl_exact=int(agg.in_chembl.sum()), chembl_flat_only=int(agg.in_chembl_flat_only.sum()),
               new_vs_chembl_and_seeds=int((~agg.in_chembl & ~agg.is_seed).sum()),
               produced_by_more_than_one_seed=int((agg.n_seeds > 1).sum()))
    (OUT / 'novelty_summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
