"""Model and split tests that do not need CC0 feature caches."""
import csv
from pathlib import Path
import unittest

import numpy as np

from v34_transfer import (DESIGNS, anchor_folds, choose, decision, fit_heads,
                          temporal, validate_design)


class Checks(unittest.TestCase):
    def test_splits(self):
        for src, targets in DESIGNS.values():
            validate_design(src, targets)
        for bad in [((17, 9), (16,)), ((16,), (10,)), ((17, 2), (9,))]:
            with self.assertRaises(AssertionError):
                validate_design(*bad)

    def test_oof(self):
        manifest = {}
        for g in (1,2,9,10,16,17):
            with (Path('data/colonies/sleep') / f'{16 if g==17 else 17}_to_{g}.csv').open() as f:
                manifest[g] = [dict(caller=int(r['caller']), other=int(r['listener']),
                                    code=int(r['context']), treatment=g) for r in csv.DictReader(f)]
        for src, _ in DESIGNS.values():
            train = [r for g in src for r in manifest[g]]
            val = []
            for b, tr, test in anchor_folds(train, src[0]):
                self.assertFalse(any(b in (train[i]['caller'],train[i]['other']) for i in tr))
                self.assertTrue(all(train[i]['caller'] == b for i in test))
                val.extend(test)
            self.assertEqual(sorted(val), list(range(len(manifest[src[0]]))))

    def test_timing(self):
        for n in [1, 17, 92]:
            x = np.random.default_rng(n).uniform(-1, 0, (n, 28))
            t = temporal((x, np.arange(n) % 3 == 0))
            self.assertEqual(len(t), 52)
            self.assertTrue(np.isfinite(t).all())

    def test_split_head(self):
        x = np.random.default_rng(19).normal(size=(70, 11))
        y = np.arange(60) % 4
        old = fit_heads(x, x, x, y)
        x[np.flatnonzero(y == 3)] += 21.
        new = fit_heads(x, x, x, y)
        np.testing.assert_allclose(old[:,5:8],new[:,5:8])
        np.testing.assert_allclose(old[:,9:],new[:,9:])
        self.assertFalse(np.allclose(old[:,8],new[:,8]))
        x[-1] = 1e5
        shift = fit_heads(x, x, x, y)
        np.testing.assert_allclose(shift[:-1],new[:-1])

    def test_threshold(self):
        y = np.arange(40) % 4
        s = np.zeros((40, 12))
        s[:, :4] = np.eye(4)[y]
        s[y==3, :4] = [1,0,0,0]
        s[:,5:8] = s[:,9:] = s[:,:3]
        s[:,4] = s[:,8] = np.where(y==3,-.25,-.4)
        off, _ = choose(y,s)
        self.assertEqual(off, {'C':.3, 'V34':.3})
        p = decision(s,off)
        np.testing.assert_array_equal(p['V34'],y)
        self.assertTrue(np.all(p['R']!=3))


if __name__ == '__main__':
    unittest.main()
