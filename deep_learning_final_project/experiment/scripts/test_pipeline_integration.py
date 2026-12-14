import csv
import gzip
import tempfile
import unittest
from pathlib import Path

from scaffold_pipeline import run


class PipelineIntegrationTests(unittest.TestCase):
    def test_error_rows_are_exported_with_error_column_present(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'fixture.txt.gz'
            with gzip.open(source, 'wt', encoding='utf-8', newline='') as stream:
                writer = csv.writer(stream, delimiter='\t')
                writer.writerow(['chembl_id', 'canonical_smiles'])
                writer.writerows([('TEST_RING', 'c1ccccc1'), ('TEST_CHAIN', 'CCO'), ('TEST_ERROR', 'invalid_smiles')])
            output = root / 'results'
            run(source, output, workers=1, limit=3)
            with (output / 'failed_structures.csv').open(encoding='utf-8', newline='') as stream:
                failures = list(csv.DictReader(stream))
            self.assertEqual(len(failures), 1)
            self.assertEqual(failures[0]['chembl_id'], 'TEST_ERROR')
            self.assertTrue(failures[0]['error'])
            with (output / 'scaffold_groups.csv').open(encoding='utf-8', newline='') as stream:
                groups = list(csv.DictReader(stream))
            self.assertEqual(len(groups), 1)
            self.assertEqual(groups[0]['molecule_count'], '1')


if __name__ == '__main__':
    unittest.main()
