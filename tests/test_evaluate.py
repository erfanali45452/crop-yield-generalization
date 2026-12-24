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

    def test_invalid_inputs(self):
        for invalid in [self.raw.drop(columns=["Area"]),
                        self.raw.assign(Year=2014),
                        self.raw.assign(**{TARGET: -1}),
                        self.raw.assign(avg_temp=float("inf"))]:
            with self.assertRaises(ValueError):
                prepare(invalid)

    def test_raw_and_deduplicated_policies(self):
        data = pd.concat([self.raw, self.raw.iloc[:1]])
        self.assertEqual(len(prepare(data, "raw")), len(self.raw)+1)
        self.assertEqual(len(prepare(data, "deduplicate")), len(self.raw))

    def test_crop_baseline_unseen_crop(self):
        from src.crop_yield.models import crop_mean
        train = self.raw.iloc[:4]
        test = self.raw.iloc[:2].assign(Item="Unseen crop")
        self.assertTrue((crop_mean(train, test) == train[TARGET].mean()).all())

    def test_spatial_coverage(self):
        data = prepare(self.raw)
        folds = [(train, test) for name, train, test in splits(data, 3)
                 if name.startswith("spatial_fold")]
        all_test_areas = [area for _, test in folds for area in test.Area.unique()]
        self.assertEqual(sorted(all_test_areas), sorted(data.Area.unique()))

    def test_constant_target(self):
        import math
        self.assertTrue(math.isnan(metrics([1, 1], [1, 2])["r2"]))
        self.assertTrue(math.isnan(metrics([0, 0], [1, 2])["mape_pct"]))
