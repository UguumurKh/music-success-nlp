"""Focused guards for final ranking arithmetic, coefficient scope and frozen data."""
import importlib.util
from pathlib import Path
import sys
import unittest
import numpy as np
import polars as pl
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))


def load(name,path):
    spec = importlib.util.spec_from_file_location(name,ROOT/path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


delivery = load('final_verifier','src/25_verify_final_submission.py')
reproduce = load('final_reproduce','src/23_reproduce_final_baselines.py')


class FinalTests(unittest.TestCase):
    def test_independent_ranking_ties_and_reversed_order(self):
        y = np.array([1,0,1,0,0,1,0,1])
        for p in [np.ones(8)*.2,np.array([.8,.8,.2,.1,.2,.6,.1,.6]),1-y.astype(float)]:
            expected = [average_precision_score(y,p),roc_auc_score(y,p)]
            np.testing.assert_allclose(delivery.independently_score(y,p),expected,atol=1e-14)
            np.testing.assert_allclose(delivery.independently_score(y[::-1],p[::-1]),expected,atol=1e-14)

    def test_summary_excludes_unaligned_nmf_and_uses_geometric_or(self):
        rows = [dict(model='Lyrics only',feature=feature,beta=beta,scale=.4,fold=i)
            for feature in ['p2_log_word_count','fold_specific_NMF_1']
            for i,beta in enumerate([-1.,-.5,0.,.5,2.],1)]
        result = delivery.final.summarize_coefficients(rows)
        self.assertEqual(result.height,1)
        r = result.row(0,named=True)
        self.assertEqual((r['positive_folds'],r['negative_folds']),(2,2))
        self.assertAlmostEqual(r['geometric_mean_OR'],np.exp(.2))
        self.assertNotAlmostEqual(r['geometric_mean_OR'],np.exp([-1.,-.5,0.,.5,2.]).mean())

    @staticmethod
    def database():
        ids = np.arange(6385)
        groups = ids%2159
        return pl.DataFrame({'billboard_source_row':ids,'top10':(ids<984).astype(int),
            'peak_rank':np.where(ids<984,5,50),'group':groups,'fold':groups%5+1,
            'p2_lyrics_revised':['synthetic text']*6385})

    def test_frozen_contract_rejects_order_and_target_corruption(self):
        db = self.database()
        assignments = db.select('billboard_source_row','top10','group','fold')
        reproduce.validate_database(db,assignments)
        with self.assertRaises(AssertionError):
            reproduce.validate_database(db.reverse(),assignments)
        with self.assertRaises(AssertionError):
            reproduce.validate_database(db.with_columns(pl.lit(1).alias('peak_rank')),assignments)

    def test_frozen_contract_rejects_group_leakage(self):
        db = self.database().with_columns(pl.when(pl.col('billboard_source_row')==0)
            .then(2).otherwise(pl.col('fold')).alias('fold'))
        assignments = db.select('billboard_source_row','top10','group','fold')
        with self.assertRaises(AssertionError):
            reproduce.validate_database(db,assignments)


if __name__ == '__main__':
    unittest.main()
