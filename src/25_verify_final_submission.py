"""Read-only final consolidation verification. Never fits or publishes anything.

Verify the text-free candidate against the frozen complete database; optionally
recalculate saved final metrics/coefficients. The complete source and private
predictions must be supplied by an authorized holder and are not in the ZIP.
"""
import argparse
import importlib.util
from pathlib import Path
import sys

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('final_analysis', ROOT/'src/22_final_consolidation.py')
final = importlib.util.module_from_spec(spec)
spec.loader.exec_module(final)
ID = 'billboard_source_row'
ASSIGNMENTS = [ID, 'top10', 'group', 'fold']
COLUMNS = [ID, 'top10', 'peak_rank', *final.a1.NUMERIC, 'fold', 'group']


def independently_score(y, p):
    """Tie-aware AP and rank-sum ROC-AUC; no fitted estimator involved."""
    order = np.argsort(-p, kind='stable')
    yy, pp = y[order], p[order]
    endpoints = np.r_[np.flatnonzero(pp[1:] != pp[:-1]), len(pp)-1]
    tp = np.cumsum(yy)[endpoints]
    ap = np.sum(np.diff(np.r_[0, tp])/y.sum() * tp/(endpoints+1))
    ranks = np.empty(len(p), dtype=float)
    ascending = np.argsort(p, kind='stable')
    start = 0
    while start < len(p):
        end = start+1
        while end < len(p) and p[ascending[end]] == p[ascending[start]]:
            end += 1
        ranks[ascending[start:end]] = (start+1+end)/2
        start = end
    n1 = y.sum()
    auc = (ranks[y == 1].sum()-n1*(n1+1)/2)/(n1*(len(y)-n1))
    return float(ap), float(auc)


def verify_candidate(candidate, source, assignments):
    """Exact projection: no transformed values, reordered rows or extra fields."""
    assert candidate.columns == COLUMNS
    assert all(dtype.is_numeric() for dtype in candidate.schema.values())
    assert candidate.equals(source.select(COLUMNS))
    assert candidate.height == 6385 and candidate[ID].n_unique() == 6385
    assert candidate['top10'].sum() == 984
    assert candidate['top10'].is_in([0, 1]).all()
    assert candidate.null_count().row(0) == (0,)*len(COLUMNS)
    assert np.isfinite(candidate.select(final.a1.NUMERIC).to_numpy()).all()
    np.testing.assert_array_equal(candidate['top10'], candidate['peak_rank'].to_numpy() <= 10)
    assert candidate.select(ASSIGNMENTS).equals(assignments.select(ASSIGNMENTS))
    assert set(candidate['fold']) == set(range(1, 6))
    assert candidate['group'].n_unique() == 2159
    assert candidate.group_by('group').agg(pl.col('fold').n_unique())['fold'].max() == 1


def verify_saved_results(results, predictions=None, assignments=None):
    """Check saved aggregate consistency; optional private OOF metric audit."""
    folds = pl.read_csv(results/'baseline_by_fold.csv')
    means = pl.read_csv(results/'baseline_comparison.csv')
    assert folds.height == 30
    assert folds.select('model','fold').unique().height == 30
    for r in means.iter_rows(named=True):
        s = folds.filter(pl.col('model') == r['model'])
        assert s.height == 5
        np.testing.assert_allclose([r['ap'],r['roc_auc']], [s['ap'].mean(),s['roc_auc'].mean()], atol=1e-12,rtol=1e-12)
    coeff = pl.read_csv(results/'coefficient_by_fold.csv')
    summary = pl.read_csv(results/'coefficient_summary.csv')
    assert coeff.height == 240 and summary.height == 28
    np.testing.assert_allclose(coeff['odds_ratio'],np.exp(coeff['beta'].to_numpy()),atol=1e-12,rtol=1e-12)
    assert (coeff['scale'] > 0).all()
    np.testing.assert_allclose(coeff['raw_unit_beta'],coeff['beta']/coeff['scale'],atol=1e-12,rtol=1e-12)
    expected = final.summarize_coefficients(coeff.to_dicts())
    for r in summary.iter_rows(named=True):
        assert not r['feature'].startswith('fold_specific_NMF_')
        s = coeff.filter((pl.col('model') == r['model']) & (pl.col('feature') == r['feature']))
        e = expected.filter((pl.col('model') == r['model']) & (pl.col('feature') == r['feature'])).row(0,named=True)
        assert s.height == 5 and s['fold'].n_unique() == 5
        for key in e:
            if key not in ['model','feature']:
                np.testing.assert_allclose(r[key],e[key],atol=1e-12,rtol=1e-12)
        np.testing.assert_allclose(r['beta_median'],s['beta'].median(),atol=1e-12,rtol=1e-12)
    if predictions is not None:
        assert assignments is not None
        # The frozen final-run file contains four models; the two older lyric
        # configurations are in the historical v2 prediction file instead.
        for name in predictions['model'].unique():
            s = predictions.filter(pl.col('model') == name)
            assert s.select(ASSIGNMENTS).equals(assignments.select(ASSIGNMENTS))
            assert np.isfinite(s['probability'].to_numpy()).all()
            assert s['probability'].is_between(0,1).all()
            for fold in range(1,6):
                f = s.filter(pl.col('fold') == fold)
                r = folds.filter((pl.col('model') == name) & (pl.col('fold') == fold)).row(0,named=True)
                np.testing.assert_allclose(independently_score(f['top10'].to_numpy(),f['probability'].to_numpy()),
                    [r['ap'],r['roc_auc']],atol=1e-12,rtol=1e-12)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT/'expected_results')
    parser.add_argument('--candidate', type=Path)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--folds', type=Path)
    parser.add_argument('--predictions', type=Path)
    args = parser.parse_args()
    if args.candidate and not (args.source and args.folds):
        parser.error('--candidate requires --source and --folds')
    if args.predictions and not args.folds:
        parser.error('--predictions requires --folds')
    assignments = pl.read_csv(args.folds) if args.folds else None
    if args.candidate:
        verify_candidate(pl.read_parquet(args.candidate),pl.read_parquet(args.source),assignments)
    verify_saved_results(args.results,pl.read_csv(args.predictions) if args.predictions else None,assignments)
    print('Saved results and requested database checks passed; no models fitted.')
