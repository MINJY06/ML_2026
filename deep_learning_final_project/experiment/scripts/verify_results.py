"""Independently reconcile input, SQLite, exported CSVs and summary totals."""
import csv
import gzip
import json
import sqlite3
from pathlib import Path

from scaffold_pipeline import EXPECTED_SHA256, ROOT, sha256_file


def main():
    source = ROOT / 'experiment/inputs/chembl_37_chemreps.txt.gz'
    output = ROOT / 'experiment/results/full'
    summary = json.loads((output / 'summary.json').read_text(encoding='utf-8'))
    assert summary['complete'] is True and summary['scope'] == 'full_chemreps_file'
    assert sha256_file(source) == EXPECTED_SHA256 == summary['source_sha256']
    with gzip.open(source, 'rt', encoding='utf-8', newline='') as stream:
        input_count = sum(1 for _ in csv.DictReader(stream, delimiter='\t'))
    db = sqlite3.connect((output / 'scaffolds.sqlite').as_uri() + '?mode=ro', uri=True)
    try:
        assert db.execute('PRAGMA quick_check').fetchall() == [('ok',)]
        actual = dict(db.execute('SELECT status, COUNT(*) FROM molecules GROUP BY status'))
        assert actual == summary['status_counts']
        assert sum(actual.values()) == input_count == summary['total_records']
        scaffold_count, grouped_count = db.execute('SELECT COUNT(*), SUM(molecule_count) FROM scaffolds').fetchone()
        assert scaffold_count == summary['unique_cyclic_scaffolds']
        assert grouped_count == actual.get('ok', 0)
        assert db.execute('SELECT COUNT(*) FROM molecules WHERE status != "ok" AND scaffold_id IS NOT NULL').fetchone()[0] == 0
        with (output / 'scaffold_groups.csv').open(encoding='utf-8', newline='') as stream:
            rows = 0
            members = 0
            for row in csv.DictReader(stream):
                rows += 1
                members += int(row['molecule_count'])
        assert rows == scaffold_count and members == grouped_count
        with (output / 'molecule_scaffolds.csv').open(encoding='utf-8', newline='') as stream:
            assert sum(1 for _ in csv.DictReader(stream)) == input_count
        with (output / 'failed_structures.csv').open(encoding='utf-8', newline='') as stream:
            assert sum(1 for _ in csv.DictReader(stream)) == actual.get('error', 0)
        from PIL import Image
        for filename in ['top20_scaffold_structures.png', 'top20_scaffold_counts.png', 'scaffold_size_distribution.png']:
            with Image.open(output / filename) as image:
                image.verify()
        receipt = {'passed': True, 'input_records': input_count, 'status_counts': actual,
                   'unique_cyclic_scaffolds': scaffold_count,
                   'checks': ['official SHA256', 'SQLite quick_check', 'input/SQL/CSV row counts',
                              'group membership totals', 'noncyclic/error scaffold exclusion', 'PNG integrity']}
        (output / 'verification.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
    finally:
        db.close()


if __name__ == '__main__':
    main()
