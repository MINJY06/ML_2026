"""Validate classification on the existing classroom dataset without modifying it."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import Draw
from scaffold_pipeline import ROOT, classify, sha256_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=ROOT / 'experiment/inputs/existing_classroom_SMILES.csv')
    args = parser.parse_args()
    output = ROOT / 'experiment/results/existing_validation'
    output.mkdir(parents=True, exist_ok=True)
    with args.source.open(encoding='utf-8-sig', newline='') as stream:
        records = list(csv.DictReader(stream))
    results = [classify((row['image'], row['SMILES'])) for row in records]
    assert len(results) == 30, 'Expected the inspected 30-row classroom dataset'
    assert all(row[5] == 'ok' for row in results), 'Unexpected invalid or acyclic structure'
    groups = Counter(row[4] for row in results)
    assert len(groups) == 4, f'Expected four scaffolds, got {groups}'
    assert groups['c1ccccc1'] == 21, 'Seven benzene derivatives, three copies each'
    assert groups['c1ccncc1'] == 3, 'Expected three pyridine records'
    assert sorted(groups.values()) == [3, 3, 3, 21]
    with (output / 'classified_molecules.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['image', 'original_smiles', 'parent_smiles', 'scaffold_id', 'scaffold_smiles',
                         'status', 'multiple_fragments', 'error'])
        writer.writerows(results)
    ordered = groups.most_common()
    Draw.MolsToGridImage([Chem.MolFromSmiles(key) for key, _ in ordered], molsPerRow=2,
                        subImgSize=(450, 350), legends=[f'Group {i+1}; n={count}' for i, (_, count) in enumerate(ordered)]).save(
                            str(output / 'scaffold_structures.png'))
    summary = {'validation_passed': True, 'source': str(args.source), 'source_sha256': sha256_file(args.source),
               'records': len(results), 'unique_original_smiles': len({row['SMILES'] for row in records}),
               'unique_scaffolds': len(groups), 'groups': dict(groups),
               'note': 'Counts include repeated classroom examples; not ChEMBL results.'}
    (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
