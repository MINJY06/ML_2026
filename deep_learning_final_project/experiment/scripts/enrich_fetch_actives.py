"""Fetch DPP-4 (CHEMBL284) IC50 records from the ChEMBL web API for a docking enrichment control."""
import csv, json, time, urllib.request
from pathlib import Path
OUT = Path('experiment/inputs/dpp4_enrichment'); OUT.mkdir(parents=True, exist_ok=True)
url = 'https://www.ebi.ac.uk/chembl/api/data/activity.json?target_chembl_id=CHEMBL284&standard_type=IC50&standard_relation=%3D&standard_units=nM&limit=1000&offset=0'
rows = []; pages = 0
while url:
    for attempt in range(5):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'Accept': 'application/json'}), timeout=120)); break
        except Exception as e:
            print('retry', attempt, e); time.sleep(5)
    else: raise SystemExit('ChEMBL API failed')
    for a in d['activities']:
        rows.append(dict(chembl_id=a['molecule_chembl_id'], smiles=a['canonical_smiles'], value_nM=a['standard_value'], pchembl=a['pchembl_value'], validity=a['data_validity_comment'], assay_type=a['assay_type'], doc=a['document_chembl_id']))
    pages += 1; nxt = d['page_meta']['next']; url = ('https://www.ebi.ac.uk' + nxt) if nxt else None
    print('page', pages, len(rows), flush=True)
with open(OUT / 'chembl284_ic50_raw.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('total records', len(rows))
