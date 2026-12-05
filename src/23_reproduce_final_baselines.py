"""Reproduce the six fixed baselines from the compact restricted database.

This is an optional reproduction, not a new experiment or a parameter search.
It uses the original versioned helpers and frozen folds, reconstructs training
NMF with fit_transform, and compares all scores with delivered expected results.
Requires permission to possess the lyric-containing database; no network calls.
"""
import argparse
import importlib.util
from pathlib import Path
import numpy as np
import polars as pl
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('analysis1', ROOT/'src/17_analysis_1.py')
a1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a1)


def validate_database(db, assignments):
    assert db.height == 6385 and db[a1.ID].n_unique() == 6385
    assert db['top10'].sum() == 984
    assert db.select(assignments.columns).equals(assignments)
    np.testing.assert_array_equal(db['top10'], db['peak_rank'].to_numpy() <= 10)
    assert set(db['fold']) == set(range(1, 6))
    assert db['group'].n_unique() == 2159
    assert db.group_by('group').agg(pl.col('fold').n_unique())['fold'].max() == 1
    assert db['p2_lyrics_revised'].null_count() == 0


def run(args):
    db = pl.read_parquet(args.database)
    assignments = pl.read_csv(args.folds)
    validate_database(db, assignments)
    if args.check_only:
        print('Compact database, outcomes and frozen folds verified. No fits executed.')
        return
    if args.output.exists():
        raise FileExistsError('Choose a new output directory')
    expected = pl.read_csv(args.expected)
    x = db.select(a1.NUMERIC).to_numpy().astype(float)
    x[~np.isfinite(x)] = np.nan
    y = db['top10'].to_numpy().astype(int)
    texts, folds = db['p2_lyrics_revised'].to_numpy(), db['fold'].to_numpy()
    scores = []
    for fold in range(1,6):
        train, test = np.flatnonzero(folds != fold), np.flatnonzero(folds == fold)
        vectorizer = a1.m.vectorizer()
        xt, xv = vectorizer.fit_transform(texts[train]), vectorizer.transform(texts[test])
        nmf, nt, logt = a1.m.old.fit_nmf(xt)
        nv, logv = a1.m.old.transform_nmf(nmf, xv)
        assert logt[-1]['converged'] and logv[-1]['converged']
        a, b = np.column_stack([x[train],nt]), np.column_stack([x[test],nv])
        configurations = {'Dummy': [], 'Audio only': list(range(10)),
            'Simple lyrics only': list(range(10,13)), 'NMF only': list(range(14,24)),
            'Lyrics only': list(range(10,24)), 'Audio + lyrics': list(range(24))}
        for name, cols in configurations.items():
            if cols:
                model, _ = a1.fit(a[:,cols], y[train])
                p = model.predict_proba(b[:,cols])[:,1]
            else:
                p = np.full(len(test), y[train].mean())
            metric = a1.m.metrics(y[test], p)
            reference = expected.filter((pl.col('model') == name) & (pl.col('fold') == fold)).row(0,named=True)
            for key in ['ap','roc_auc']:
                np.testing.assert_allclose(metric[key], reference[key], atol=1e-12, rtol=1e-12)
            scores.append(dict(model=name, fold=fold, ap=metric['ap'], roc_auc=metric['roc_auc']))
        print(f'Fold {fold}/5 reproduced', flush=True)
    args.output.mkdir(parents=True)
    pl.DataFrame(scores).write_csv(args.output/'reproduced_fold_metrics.csv')
    print('All six fixed configurations match delivered metrics.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--database', type=Path, default=Path('data/final_analytical_database.parquet'))
    p.add_argument('--folds', type=Path, default=Path('data/fold_assignments.csv'))
    p.add_argument('--expected', type=Path, default=Path('expected_baseline_folds.csv'))
    p.add_argument('--output', type=Path, default=Path('reproduction_output'))
    p.add_argument('--check-only', action='store_true')
    with threadpool_limits(limits=4):
        run(p.parse_args())
