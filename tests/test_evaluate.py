import unittest

import pandas as pd

from evaluate import HELD, KEY, NUM, TARGET, evaluate, metrics, prepare, splits


class TestStudy(unittest.TestCase):
    def setUp(self):
        areas = sorted(HELD) + ["A", "B", "C"]
        self.raw = pd.DataFrame([
            [a, crop, year, 800 + i, 3 + i, 20, 50 + i + j]
            for i, a in enumerate(areas) for j, crop in enumerate(["Maize", "Wheat"])
            for year in [2004, 2005]
        ], columns=KEY + NUM[1:] + [TARGET])

    def test_metrics(self):
        score = metrics([0, 100, 200], [1, 110, 160])
        self.assertAlmostEqual(score["mape_pct"], 15)
        self.assertEqual(score["mape_n"], 2)

    def test_repeated_rows(self):
        extra = self.raw.iloc[:1]
        data = pd.concat([self.raw, extra, extra.assign(avg_temp=26)])
        clean = prepare(data)
        self.assertEqual(len(clean), len(self.raw))
        self.assertEqual(clean.avg_temp.max(), 23)
        with self.assertRaises(ValueError):
            prepare(pd.concat([data, extra.assign(**{TARGET: 999})]))

    def test_partitions(self):
        data = prepare(self.raw)
        for name, train, test in splits(data, 3):
            if name in ("S1", "S2"):
                self.assertLess(train.Year.max(), test.Year.min())
            if name == "S2":
                self.assertTrue(set(test.Area) <= set(train.Area))
            else:
                self.assertTrue(set(train.Area).isdisjoint(test.Area))
            if name in ("S1", "S3"):
                self.assertEqual(set(test.Area), HELD)

    def test_models(self):
        scores = list(evaluate(prepare(self.raw)))
        self.assertEqual(len(scores), 21)
        self.assertTrue(all(row["mae_hg_ha"] >= 0 for row in scores))
