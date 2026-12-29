"""Local checks. Run python3 tools/research/test_sequence.py."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
import sys
from io import StringIO
from contextlib import redirect_stdout
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sequence as s


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = s.make_demo(self.folder)
        self.rows = list(csv.reader(self.path.read_text().splitlines()))

    def load(self, rows, hold='mock_test'):
        with self.path.open('w', newline='') as f:
            csv.writer(f).writerows(rows)
        return s.read_manifest(self.path,hold)

    def test_causal(self):
        x = np.random.default_rng(46).normal(0,.05,(106,4))
        t = np.arange(len(x))*2
        t[70] = t[71]
        a, n = s.context(x,t)
        self.assertEqual(n.max(),48)
        b, _ = s.context(x[:72], t[:72]+89712)
        np.testing.assert_allclose(a[:72], b)
        x[70] = 100
        np.testing.assert_allclose(a[71],s.context(x,t)[0][71])

    def test_recent_gap(self):
        x = np.zeros((4,3))
        augmented, counts = s.context(x, [0, 11, 27, 30])
        self.assertEqual(counts[-1], 3)
        blocks = augmented[-1, x.shape[1]:].reshape(len(s.HORIZONS), -1)
        # With at least two historical events the newest gap differs from the oldest.
        np.testing.assert_allclose(blocks[:, -1], np.exp(-3 / np.array(s.HORIZONS)))

    def test_demo(self):
        with patch.object(sys,'argv',['sequence.py','demo','--out',str(self.folder)]),redirect_stdout(StringIO()):
            s.main()
        report = json.loads((self.folder/'summary.json').read_text())
        self.assertIn('Illustration only',report['warning'])
        self.assertEqual(report['training_rows'],8)
        self.assertEqual(report['sequence']['coverage'],1.)
        self.assertEqual(report['sequence']['correct']-report['isolated']['correct'],report['corrected']-report['lost'])
        self.assertEqual(len((self.folder/'predictions.csv').read_text().splitlines()),9)

    def test_history_and_labels(self):
        self.rows[9][-1] = ''
        a, p = s.evaluate(self.load(self.rows), 'mock_test')
        self.assertEqual(len(p),7)
        self.assertEqual(p[0][2],1)
        self.rows[10][-1] = 'perch'
        self.rows[-1][-1] = 'mating'
        b, q = s.evaluate(self.load(self.rows),'mock_test')
        self.assertEqual([v[2:] for v in p],[v[2:] for v in q])
        self.assertEqual(b['sequence']['recall']['perch'],0.)

    def test_bad_inputs(self):
        (self.folder/'broken.wav').write_bytes(b'RIFF')
        for col, bad in [(0,self.rows[1][0]),(1,self.rows[1][1]),(2,''),(3,'nan'),(3,'-1'),(3,'1e90'),(4,'other'),(1,'broken.wav')]:
            with self.subTest(col=col,bad=bad):
                rows = [r[:] for r in self.rows]
                rows[9][col]=bad
                with self.assertRaises(ValueError):
                    self.load(rows)
        with self.assertRaises(ValueError):
            self.load(self.rows,'missing')
        for row in self.rows[9:]:
            row[-1]=''
        with self.assertRaises(ValueError):
            s.evaluate(self.load(self.rows),'mock_test')
        with self.assertRaises(ValueError):
            s.evaluate(self.load(self.rows,'mock_train'),'mock_train')


if __name__ == '__main__':
    unittest.main()
