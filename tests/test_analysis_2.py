"""Focused synthetic contracts; real-run audits are separate and require private data."""
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
spec = importlib.util.spec_from_file_location('analysis2', ROOT/'src/20_analysis_2.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Analysis2Tests(unittest.TestCase):
    def test_weights_training_counts_and_relative_ratio(self):
        w = m.weights(np.array([0]*8+[1]*2))
        self.assertEqual(w['lr_negative'], .625)
        self.assertEqual(w['lr_positive'], 2.5)
        self.assertEqual(w['xgb_positive'], 4)
        self.assertEqual(w['lr_positive']/w['lr_negative'], w['relative_ratio'])
        self.assertEqual(8*w['lr_negative']+2*w['lr_positive'], 10)

    def test_only_xgb_weight_differs(self):
        a, b = m.xgb_settings(), m.xgb_settings(5.4)
        self.assertEqual([k for k in a if a[k] != b[k]], ['scale_pos_weight'])
        self.assertNotIn('early_stopping_rounds', a)
        self.assertEqual((a['n_estimators'], a['max_depth'], a['random_state']), (200, 3, 42))

    def test_threshold_counts_boundary_and_zero_predictions(self):
        y, p = np.array([1, 0, 1, 0]), np.array([.9, .5, .2, .1])
        r = m.metrics(y, p)
        self.assertEqual([r[k] for k in m.COUNTS], [1, 1, 1, 1, 2])
        for k in ['precision', 'recall', 'f1', 'balanced_accuracy', 'accuracy']:
            self.assertEqual(r[k], .5)
        self.assertAlmostEqual(r['ap'], (1+2/3)/2)
        self.assertEqual(r['roc_auc'], .75)
        for threshold in m.THRESHOLDS:
            r = m.metrics(y, p, threshold)
            self.assertEqual(r['TP']+r['FP'], np.sum(p >= threshold))
            self.assertEqual(sum(r[k] for k in ['TP', 'FP', 'TN', 'FN']), 4)
        r = m.metrics(y, p, 1.)
        self.assertEqual((r['precision'], r['recall'], r['f1']), (0, 0, 0))

    def test_budget_with_ties_is_independent_of_input_order(self):
        ids = np.array([10, 2, 9, 8, 3, 4, 5, 6])
        folds, p = np.array([1]*4+[2]*4), np.ones(8)
        chosen = m.fixed_budget(ids, folds, p)
        self.assertEqual(set(ids[chosen]), {2, 3})
        ix = np.array([7, 2, 5, 1, 4, 0, 6, 3])
        self.assertEqual(set(ids[ix][m.fixed_budget(ids[ix], folds[ix], p[ix])]), {2, 3})
        p[0] = 2
        self.assertEqual(set(ids[m.fixed_budget(ids, folds, p)]), {10, 3})

    def fixture(self):
        assignments = pl.DataFrame({m.ID: list(range(20)), 'top10': [0, 1]*10,
            'group': list(range(20)), 'fold': np.repeat(np.arange(1, 6), 4)})
        rows = [assignments.with_columns(pl.lit(model).alias('model'),
            pl.lit(feature).alias('features'), pl.Series('probability', [.1, .9]*10))
            for model in m.MODELS for feature in m.FEATURES]
        return assignments, pl.concat(rows)

    def test_oof_completeness_and_identity_reject_corruption(self):
        a, p = self.fixture()
        m.validate_predictions(p, a)
        with self.assertRaises(AssertionError):
            m.validate_predictions(p.head(p.height-1), a)
        with self.assertRaises(AssertionError):
            m.validate_predictions(p.with_columns((1-pl.col('top10')).alias('top10')), a)
        with self.assertRaises(AssertionError):
            m.validate_predictions(p.with_columns(pl.lit(float('nan')).alias('probability')), a)

    def test_aggregation_separates_pooled_counts_from_fold_means(self):
        _, p = self.fixture()
        with tempfile.TemporaryDirectory() as d:
            tables = m.aggregate(p, Path(d))
            self.assertEqual(tables['model_comparison'].height, 12)
            self.assertEqual(tables['fold_metrics'].height, 60)
            self.assertEqual(tables['threshold_comparison'].height, 24)
            self.assertEqual(tables['fixed_budget_comparison'].height, 4)
            self.assertTrue((tables['model_comparison']['pooled_TP'] == 10).all())
            self.assertTrue((tables['model_comparison']['mean_ap'] == 1).all())
            self.assertTrue((tables['incremental_lyrics_value']['mean_ap_difference'] == 0).all())
            for path in Path(d).glob('*.csv'):
                cols = pl.read_csv(path).columns
                self.assertNotIn(m.ID, cols)
                self.assertNotIn('group', cols)


if __name__ == '__main__':
    unittest.main()
