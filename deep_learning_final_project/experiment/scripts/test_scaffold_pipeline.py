import unittest
from scaffold_pipeline import classify


class ScaffoldTests(unittest.TestCase):
    def test_sidechains_share_scaffold(self):
        results = [classify((str(i), s)) for i, s in enumerate(['Cc1ccccc1', 'CCc1ccccc1', 'Oc1ccccc1'])]
        self.assertEqual({r[4] for r in results}, {'c1ccccc1'})
        self.assertEqual(len({r[3] for r in results}), 1)
        self.assertTrue(all(r[5] == 'ok' for r in results))

    def test_heteroatoms_remain_distinct(self):
        self.assertNotEqual(classify(('A', 'c1ccccc1'))[3], classify(('B', 'c1ccncc1'))[3])

    def test_salt_fragment_removed(self):
        result = classify(('A', 'Oc1ccccc1.[Na+]'))
        self.assertEqual(result[4], 'c1ccccc1')
        self.assertEqual(result[6], 1)
        self.assertNotIn('.', result[2])

    def test_acyclic_is_not_a_scaffold(self):
        result = classify(('A', 'CCO'))
        self.assertEqual(result[5], 'acyclic')
        self.assertIsNone(result[3])
        self.assertIsNone(result[4])

    def test_invalid_and_empty_are_errors(self):
        for smiles in ['not_a_smiles', '']:
            with self.subTest(smiles=smiles):
                result = classify(('A', smiles))
                self.assertEqual(result[5], 'error')
                self.assertTrue(result[7])

    def test_linker_between_rings_retained(self):
        result = classify(('A', 'c1ccccc1CCc2ccccc2'))
        from rdkit import Chem
        self.assertEqual(Chem.MolFromSmiles(result[4]).GetNumHeavyAtoms(), 14)

    def test_input_order_does_not_change_scaffold(self):
        self.assertEqual(classify(('A', 'Cc1ccccc1'))[3], classify(('B', 'c1ccccc1C'))[3])

    def test_fragment_tie_is_deterministic(self):
        a = classify(('A', 'c1ccccc1.c1ccncc1'))
        b = classify(('B', 'c1ccncc1.c1ccccc1'))
        self.assertEqual(a[2:5], b[2:5])


if __name__ == '__main__':
    unittest.main()
