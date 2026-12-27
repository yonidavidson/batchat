"""Focused tests for the controlled v33 comparisons. No audio download required."""
import csv
import unittest

import numpy as np

from sleep import (ARMS, BA_LIMIT, CODES, DATA, ROSTER, SLEEP, calibrate,
                   center_channels, choose_offset, decisions, fit_heads, labels, metrics, minimal_offset,
                   soft_weights, summarize, targets)


class TestExperiment(unittest.TestCase):
    def test_targets(self):
        self.assertEqual(targets(16, True), [17, 1, 2])
        self.assertEqual(targets(17, True), [16, 1, 2, 9, 10])
        for g in (16, 17):
            self.assertEqual(targets(g, False), [33-g])
            for other in targets(g, True):
                self.assertFalse(ROSTER[other] & ROSTER[g])

    def test_calibration_with_real_rosters(self):
        for source in (16, 17):
            with (DATA / f'{33-source}_to_{source}.csv').open() as f:
                rows = [dict(caller=int(r['caller']), other=int(r['listener']),
                             code=int(r['context'])) for r in csv.DictReader(f)]
            y = labels(rows)

            def fake_fit(train, val, train_y):
                held = {rows[i]['caller'] for i in val}
                self.assertEqual(len(held), 1)
                self.assertTrue(set(train).isdisjoint(val))
                for i in train:
                    self.assertFalse(held.intersection([rows[i]['caller'], rows[i]['other']]))
                np.testing.assert_array_equal(train_y, y[train])
                return (np.eye(4)[y[val]], None, None), 1

            delta, pred, tuning = calibrate(rows, list(range(len(rows))), y, fake_fit)
            self.assertEqual(delta, 0)
            self.assertEqual(len(tuning['folds']), 5)
            np.testing.assert_array_equal(pred.argmax(1), y)

    def test_weight_normalization_and_fit_separation(self):
        y = np.repeat(np.arange(4), [9, 4, 1, 36])
        w = soft_weights(y)
        self.assertAlmostEqual(sum(w[c] for c in y), len(y))
        self.assertAlmostEqual(w[2] / w[3], 6.)
        x = np.random.default_rng(22).normal(size=(60, 6))
        before = fit_heads(x, x, y)
        x[-1] = 1e5
        after = fit_heads(x, x, y)
        for first, last in zip(before, after):
            np.testing.assert_allclose(first[:-1], last[:-1], atol=1e-10)

    def test_offset_constraint(self):
        y = np.repeat(np.arange(4), 10)
        logits = np.eye(4)[y]
        logits[-1] = [0.25, 0., 0., 0.]
        logits[0] = [.4, 0., 0., 0.]
        logits[10] = [0., .4, 0., 0.]
        delta, grid = choose_offset(y, logits)
        self.assertEqual(delta, .3)
        self.assertLess(grid[5]['ba'], grid[0]['ba'] - BA_LIMIT)
        trial = decisions((logits, logits, np.zeros(len(y)), logits), delta, 0.)
        self.assertEqual(tuple(trial), ARMS)
        self.assertEqual(trial['C'][-1], SLEEP)
        self.assertEqual(trial['A'][-1], 0)
        self.assertTrue((trial['D'] != SLEEP).all())

    def test_exploratory_controls(self):
        grid = [dict(delta=0., ba=.4, sleep_recall=.2), dict(delta=.1, ba=.37, sleep_recall=.5),
                dict(delta=.2, ba=.4, sleep_recall=.4), dict(delta=.3, ba=.43, sleep_recall=.5)]
        self.assertEqual(minimal_offset(grid), .2)
        self.assertEqual(minimal_offset(grid[:2]), 0.)
        x = np.array([[0.], [2.], [4.], [6.], [51.], [1000.]])
        corrected = center_channels(x, ['a', 'a', 'b', 'b', 'a', 'c'], 4)
        np.testing.assert_allclose(corrected.ravel(), [2., 4., 2., 4., 53., 1000.])
        np.testing.assert_allclose(x.ravel(), [0., 2., 4., 6., 51., 1000.])

    def test_missing_class_and_tied_logits(self):
        y = np.array([0, 1, 3])
        m = metrics(y, np.array([0, 2, 0]))
        self.assertIsNone(m['ba'])
        self.assertIsNone(m['sleep_precision'])
        self.assertIsNone(m['recall'][2])
        self.assertAlmostEqual(m['observed_macro'], 1/3)
        a = np.zeros((3, 4))
        pred = decisions((a, a, np.array([-1, 0, 1]), a), 0., 0.)
        np.testing.assert_array_equal(pred['A'], [0, 0, 0])
        np.testing.assert_array_equal(pred['D'], [0, 0, 3])
        self.assertIsNone(summarize(y, pred)['C']['meets_goal'])

    def test_recount_existing_encoder(self):
        for src, tp in [(17, 427), (16, 3227)]:
            with (DATA / f'{src}_to_{33-src}.csv').open() as f:
                rows = list(csv.DictReader(f))
            y, p = [np.searchsorted(CODES, [int(r[k]) for r in rows])
                    for k in ('context', 'encoder')]
            self.assertEqual(metrics(y, p)['sleep_tp'], tp)


if __name__ == '__main__':
    unittest.main()
