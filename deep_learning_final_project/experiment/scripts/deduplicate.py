"""Export distinct ChEMBL parent structures without changing the original files."""
import csv
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / 'experiment/results'


def main():
    source = ROOT / 'chembl_37_id_smiles/chembl_37_id_smiles.txt'
    db = sqlite3.connect((RESULTS / 'full/scaffolds.sqlite').as_uri() + '?mode=ro', uri=True)
    with db, TemporaryDirectory(dir=RESULTS) as tmp:
        stage = Path(tmp)
        db.execute('CREATE TEMP TABLE input(id TEXT PRIMARY KEY, smiles TEXT NOT NULL) WITHOUT ROWID')
        with source.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
            if next(reader) != ['chembl_id', 'smiles']:
                raise ValueError('Unexpected input columns')
            db.executemany('INSERT INTO input VALUES (?,?)', reader)
        total, = db.execute('SELECT COUNT(*) FROM input').fetchone()
        matched, = db.execute('SELECT COUNT(*) FROM molecules JOIN input ON chembl_id=id AND smiles=original_smiles').fetchone()
        if total != matched or matched != db.execute('SELECT COUNT(*) FROM molecules').fetchone()[0]:
            raise ValueError('Local ID/SMILES and preprocessed database do not match')
        errors, = db.execute("SELECT COUNT(*) FROM molecules WHERE status='error'").fetchone()
        rows = db.execute("SELECT parent_smiles,chembl_id,scaffold_id FROM molecules WHERE status IN ('ok','acyclic') ORDER BY parent_smiles,chembl_id")
        unique = duplicates = 0
        last = None
        with (stage/'unique_parents.csv').open('w', newline='', encoding='utf-8') as f, (stage/'duplicate_ids.csv').open('w', newline='', encoding='utf-8') as g:
            parents, aliases = csv.writer(f), csv.writer(g)
            parents.writerow(['chembl_id','parent_smiles','scaffold_id'])
            aliases.writerow(['duplicate_id','representative_id'])
            for parent, cid, scaffold in rows:
                if not parent:
                    raise ValueError(f'Missing parent: {cid}')
                if parent != last:
                    rep, last = cid, parent
                    parents.writerow([cid,parent,scaffold])
                    unique += 1
                else:
                    aliases.writerow([cid,rep])
                    duplicates += 1
        expected = json.loads((RESULTS/'full/summary.json').read_text(encoding='utf-8'))
        if unique != expected['unique_parent_structures'] or unique + duplicates + errors != total:
            raise ValueError('Deduplicated counts do not reconcile')
        stats = dict(input_rows=total, matched_id_smiles=matched, unique_parents=unique, duplicate_rows=duplicates, processing_errors=errors, representative_rule='lexical minimum chembl_id per canonical isomeric parent_smiles')
        (stage/'summary.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
        output = RESULTS/'deduplicated'
        output.mkdir(exist_ok=True)
        for path in stage.iterdir():
            path.replace(output/path.name)
        print(stats)
    db.close()


if __name__ == '__main__':
    main()
