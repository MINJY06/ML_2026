"""Download ChEMBL 37 and group all supplied structures by Murcko scaffold."""
import argparse
import csv
import gzip
import hashlib
import json
import platform
import sqlite3
import time
import urllib.request
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import Draw
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT = Path(__file__).resolve().parents[2]
URL = 'https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/chembl_37_chemreps.txt.gz'
EXPECTED_SHA256 = 'ea6181ce8dc7af41974e35b92e1febb0c9dcbe2c62f7ccc4a5d983ac19f696e7'


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def download(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if sha256_file(path) != EXPECTED_SHA256:
            raise ValueError('Existing download checksum mismatch; not overwriting it.')
        return
    partial = path.with_suffix(path.suffix + '.part')
    request = urllib.request.Request(URL, headers={'User-Agent': 'scaffold-course-project/1.0'})
    with urllib.request.urlopen(request, timeout=120) as response, partial.open('wb') as out:
        total = int(response.headers.get('Content-Length', 0))
        downloaded = 0
        last = time.monotonic()
        while block := response.read(1024 * 1024):
            out.write(block)
            downloaded += len(block)
            if time.monotonic() - last > 10:
                print(f'Download: {downloaded / 1e6:.1f}/{total / 1e6:.1f} MB', flush=True)
                last = time.monotonic()
    if sha256_file(partial) != EXPECTED_SHA256:
        raise ValueError('Downloaded file checksum mismatch.')
    partial.rename(path)


def classify(record):
    chembl_id, smiles = record
    parent_smiles = None
    fragmented = 0
    try:
        if not smiles.strip():
            raise ValueError('Empty SMILES')
        mol = Chem.MolFromSmiles(smiles)
        if mol is None or mol.GetNumAtoms() == 0:
            raise ValueError('SMILES could not be parsed into a nonempty molecule')
        fragments = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=True)
        fragmented = int(len(fragments) > 1)
        # Prefer a carbon-containing fragment, then heavy-atom count.
        # Canonical isomeric SMILES breaks ties reproducibly.
        parent = max(fragments, key=lambda m: (
            any(a.GetAtomicNum() == 6 for a in m.GetAtoms()),
            m.GetNumHeavyAtoms(),
            Chem.MolToSmiles(m, canonical=True, isomericSmiles=True),
        ))
        parent_smiles = Chem.MolToSmiles(parent, canonical=True, isomericSmiles=True)
        scaffold = MurckoScaffold.GetScaffoldForMol(parent)
        if scaffold.GetNumAtoms() == 0:
            return (chembl_id, smiles, parent_smiles, None, None, 'acyclic', fragmented, None)
        key = Chem.MolToSmiles(scaffold, canonical=True, isomericSmiles=False)
        scaffold_id = hashlib.sha256(key.encode('utf-8')).hexdigest()
        return (chembl_id, smiles, parent_smiles, scaffold_id, key, 'ok', fragmented, None)
    except Exception as exc:
        return (chembl_id, smiles, parent_smiles, None, None, 'error', fragmented,
                f'{type(exc).__name__}: {exc}')


def input_rows(path, limit):
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        required = {'chembl_id', 'canonical_smiles'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f'Unexpected input columns: {reader.fieldnames}')
        for index, row in enumerate(reader):
            if limit and index >= limit:
                break
            yield row['chembl_id'], row['canonical_smiles']


def export_csv(db, query, path):
    cursor = db.execute(query)
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow([item[0] for item in cursor.description])
        writer.writerows(cursor)


def make_figures(db, output):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    top = db.execute('SELECT scaffold_smiles, molecule_count FROM scaffolds '
                     'ORDER BY molecule_count DESC, scaffold_id LIMIT 20').fetchall()
    if top:
        image = Draw.MolsToGridImage(
            [Chem.MolFromSmiles(row[0]) for row in top], molsPerRow=4,
            subImgSize=(300, 240), legends=[f'Rank {i + 1}; n={row[1]:,}' for i, row in enumerate(top)],
        )
        image.save(str(output / 'top20_scaffold_structures.png'))
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(range(1, len(top) + 1), [row[1] for row in top])
        ax.set(xlabel='Scaffold rank (cyclic structures only)', ylabel='Number of ChEMBL records',
               title='Most frequent Murcko scaffolds')
        fig.tight_layout()
        fig.savefig(output / 'top20_scaffold_counts.png', dpi=180)
        plt.close(fig)
    bins = [('1', 1, 1), ('2-5', 2, 5), ('6-10', 6, 10), ('11-50', 11, 50),
            ('51-100', 51, 100), ('101-1000', 101, 1000), ('1001+', 1001, 10**12)]
    counts = [db.execute('SELECT COUNT(*) FROM scaffolds WHERE molecule_count BETWEEN ? AND ?',
                         (low, high)).fetchone()[0] for _, low, high in bins]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar([label for label, _, _ in bins], counts)
    ax.set(xlabel='ChEMBL records per scaffold', ylabel='Number of distinct scaffolds',
           title='Scaffold group size distribution')
    fig.tight_layout()
    fig.savefig(output / 'scaffold_size_distribution.png', dpi=180)
    plt.close(fig)


def run(source, output, workers, limit):
    output.mkdir(parents=True, exist_ok=True)
    database = output / 'scaffolds.sqlite'
    if database.exists():
        raise FileExistsError(f'Refusing to overwrite existing results: {database}')
    started = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    counts = Counter()
    db = sqlite3.connect(database)
    try:
        db.execute('CREATE TABLE molecules (chembl_id TEXT PRIMARY KEY, original_smiles TEXT NOT NULL, '
                   'parent_smiles TEXT, scaffold_id TEXT, scaffold_smiles TEXT, status TEXT NOT NULL, '
                   'multiple_fragments INTEGER NOT NULL, error TEXT)')
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = pool.map(classify, input_rows(source, limit), chunksize=256, buffersize=workers * 4)
            batch = []
            for result in results:
                batch.append(result)
                counts[result[5]] += 1
                if len(batch) == 5000:
                    db.executemany('INSERT INTO molecules VALUES (?,?,?,?,?,?,?,?)', batch)
                    db.commit()
                    batch.clear()
                    n = sum(counts.values())
                    if n % 25000 == 0:
                        print(f'Classified {n:,} records; {time.monotonic() - start:.0f}s; {dict(counts)}', flush=True)
            if batch:
                db.executemany('INSERT INTO molecules VALUES (?,?,?,?,?,?,?,?)', batch)
                db.commit()
        db.execute('CREATE INDEX molecules_scaffold ON molecules(scaffold_id)')
        db.execute('CREATE TABLE scaffolds AS SELECT scaffold_id, scaffold_smiles, COUNT(*) AS molecule_count, '
                   'MIN(chembl_id) AS example_chembl_id FROM molecules WHERE status="ok" '
                   'GROUP BY scaffold_id, scaffold_smiles')
        db.execute('CREATE UNIQUE INDEX scaffold_key ON scaffolds(scaffold_id)')
        db.commit()
        export_csv(db, 'SELECT * FROM scaffolds ORDER BY molecule_count DESC, scaffold_id',
                   output / 'scaffold_groups.csv')
        export_csv(db, 'SELECT * FROM molecules', output / 'molecule_scaffolds.csv')
        export_csv(db, "SELECT chembl_id, original_smiles, error FROM molecules WHERE status='error'", output / 'failed_structures.csv')
        make_figures(db, output)
        grouped = db.execute('SELECT COALESCE(SUM(molecule_count),0) FROM scaffolds').fetchone()[0]
        assert grouped == counts['ok'], 'Group counts do not reconcile'
        total = db.execute('SELECT COUNT(*) FROM molecules').fetchone()[0]
        assert total == sum(counts.values()), 'Record counts do not reconcile'
        summary = {
            'complete': True, 'scope': 'full_chemreps_file' if not limit else 'first_n_records_test',
            'limit': limit, 'source_url': URL, 'chembl_version': 37,
            'source_sha256': sha256_file(source), 'expected_sha256': EXPECTED_SHA256,
            'started_utc': started, 'finished_utc': datetime.now(timezone.utc).isoformat(),
            'elapsed_seconds': round(time.monotonic() - start, 2),
            'python_version': platform.python_version(), 'rdkit_version': rdBase.rdkitVersion,
            'workers': workers, 'total_records': total, 'status_counts': dict(counts),
            'unique_cyclic_scaffolds': db.execute('SELECT COUNT(*) FROM scaffolds').fetchone()[0],
            'multiple_fragment_records': db.execute('SELECT SUM(multiple_fragments) FROM molecules').fetchone()[0],
            'unique_parent_structures': db.execute('SELECT COUNT(DISTINCT parent_smiles) FROM molecules '
                                                  'WHERE status IN ("ok", "acyclic")').fetchone()[0],
            'rules': {
                'scaffold': 'RDKit Bemis-Murcko; atom and bond types retained; scaffold stereochemistry ignored',
                'fragment_selection': 'Prefer carbon-containing fragment; then most heavy atoms; then lexicographically greatest canonical isomeric SMILES',
                'standardization': 'RDKit parsing/sanitization only; no tautomer canonicalization or charge neutralization',
                'acyclic': 'Stored separately with NULL scaffold, not counted as one shared scaffold',
                'duplicates': 'ChEMBL IDs retained; identical parent structures are not deduplicated in group counts',
                'example': 'Lowest lexical ChEMBL ID per group; illustrative only, not a screening recommendation',
            },
        }
        (output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--limit', type=int, default=0, help='0 means all records')
    parser.add_argument('--output', type=Path, default=ROOT / 'experiment/results/full')
    args = parser.parse_args()
    if args.workers < 1 or args.limit < 0:
        parser.error('workers must be positive and limit must be nonnegative')
    source = ROOT / 'experiment/inputs/chembl_37_chemreps.txt.gz'
    download(source)
    run(source, args.output, args.workers, args.limit)


if __name__ == '__main__':
    main()
