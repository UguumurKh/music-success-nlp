"""Focused Analysis 2. Private inputs are required; existing runs are immutable.

Reuse verified historical OOF scores and train-fold fitted text representations.
All record-level outputs stay under ignored data/processed. No model selection.
"""
import argparse
import hashlib
import importlib.util
from importlib.metadata import version
import json
from pathlib import Path
import pickle
import platform
import subprocess
import sys
import warnings
from unittest.mock import patch

import numpy as np
import polars as pl
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.metrics import (average_precision_score, roc_auc_score,
    precision_score, recall_score, f1_score, balanced_accuracy_score,
    accuracy_score, confusion_matrix)
from threadpoolctl import threadpool_limits
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('analysis1', ROOT/'src/17_analysis_1.py')
a1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a1)
ID = a1.ID
MODELS = ['LR', 'Weighted LR', 'XGBoost', 'Weighted XGBoost']
FEATURES = {'A': 10, 'B': 13, 'C': 24}
REFERENCES = dict(zip(FEATURES, [a1.REF[0], a1.REF[1], a1.NEW[1]]))
THRESHOLDS = [.10, .15, .20, .30, .40, .50]
XGB = dict(objective='binary:logistic', n_estimators=200, max_depth=3,
    learning_rate=.05, subsample=.8, colsample_bytree=.8, min_child_weight=1,
    reg_lambda=1, reg_alpha=0, tree_method='hist', eval_metric='logloss',
    scale_pos_weight=1, random_state=42, n_jobs=4)
METRICS = ['ap', 'roc_auc', 'precision', 'recall', 'f1', 'balanced_accuracy', 'accuracy']
COUNTS = ['TN', 'FP', 'FN', 'TP', 'predicted_positive']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, default=str), encoding='utf-8')


def weights(y):
    """Training counts only: LR weights normalize total weight to training n."""
    neg, pos = np.bincount(y, minlength=2)
    assert neg > 0 and pos > 0
    return dict(train_n=len(y), negatives=int(neg), positives=int(pos),
        lr_negative=len(y)/(2*neg), lr_positive=len(y)/(2*pos),
        xgb_negative=1., xgb_positive=neg/pos, relative_ratio=neg/pos)


def xgb_settings(ratio=1.):
    return {**XGB, 'scale_pos_weight': float(ratio)}


def decisions(y, predicted):
    tn, fp, fn, tp = confusion_matrix(y, predicted, labels=[0, 1]).ravel()
    return dict(precision=float(precision_score(y, predicted, zero_division=0)),
        recall=float(recall_score(y, predicted, zero_division=0)),
        f1=float(f1_score(y, predicted, zero_division=0)),
        balanced_accuracy=float(balanced_accuracy_score(y, predicted)),
        accuracy=float(accuracy_score(y, predicted)),
        TN=int(tn), FP=int(fp), FN=int(fn), TP=int(tp),
        predicted_positive=int(np.sum(predicted)))


def metrics(y, p, threshold=.5):
    return dict(ap=float(average_precision_score(y, p)),
        roc_auc=float(roc_auc_score(y, p)), **decisions(y, p >= threshold))


def fixed_budget(ids, folds, p, budget=.15):
    """Select ceil(15% * fold n); ties use ascending numeric stable record ID."""
    selected = np.zeros(len(p), dtype=bool)
    for fold in sorted(set(folds)):
        ix = np.flatnonzero(folds == fold)
        order = np.lexsort((ids[ix], -p[ix]))
        count = int(np.ceil(budget*len(ix)))
        selected[ix[order[:count]]] = True
    return selected


def validate_predictions(pred, assignments):
    assert pred.height == assignments.height*12
    assert set(zip(pred['model'], pred['features'])) == {(m, f) for m in MODELS for f in FEATURES}
    for model in MODELS:
        for feature in FEATURES:
            r = pred.filter((pl.col('model') == model) & (pl.col('features') == feature))
            assert r.select(assignments.columns).equals(assignments)
            assert r[ID].n_unique() == assignments.height
            p = r['probability'].to_numpy()
            assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()
    assert assignments.group_by('group').agg(pl.col('fold').n_unique())['fold'].max() == 1


def aggregate(pred, out):
    """Keep equal-fold summaries and pooled metrics explicitly separate."""
    fold_rows, pooled, thresholds, budget = [], [], [], []
    for model in MODELS:
        for feature, count in FEATURES.items():
            r = pred.filter((pl.col('model') == model) & (pl.col('features') == feature))
            common = dict(model=model, features=feature, predictors=count)
            y, p = r['top10'].to_numpy(), r['probability'].to_numpy()
            pooled.append({**common, **metrics(y, p)})
            for f in range(1, 6):
                s = r.filter(pl.col('fold') == f)
                fold_rows.append({**common, 'fold': f, 'n': s.height,
                    **metrics(s['top10'].to_numpy(), s['probability'].to_numpy())})
            if feature == 'C':
                for t in THRESHOLDS:
                    thresholds.append(dict(model=model, threshold=t, **metrics(y, p, t)))
                selected = fixed_budget(r[ID].to_numpy(), r['fold'].to_numpy(), p)
                budget.append(dict(model=model, budget=.15, selection='ceil per fold; score desc, numeric ID asc',
                    **decisions(y, selected)))
    folds, pools = pl.DataFrame(fold_rows), pl.DataFrame(pooled)
    means = []
    for row in pooled:
        f = folds.filter((pl.col('model') == row['model']) & (pl.col('features') == row['features']))
        means.append({k: row[k] for k in ['model', 'features', 'predictors']} |
            {f'mean_{k}': f[k].mean() for k in METRICS} |
            {f'pooled_{k}': row[k] for k in METRICS+COUNTS} |
            {f'{k}_{stat}': getattr(f[k], stat)() for k in ['ap', 'roc_auc'] for stat in ['min', 'max', 'std']})
    comparison = pl.DataFrame(means)
    increments, weighting, nonlinear = [], [], []
    for model in MODELS:
        vals = {r['features']: r for r in means if r['model'] == model}
        for hi, lo in [('B', 'A'), ('C', 'A'), ('C', 'B')]:
            increments.append(dict(model=model, comparison=f'{hi}-{lo}',
                mean_ap_difference=vals[hi]['mean_ap']-vals[lo]['mean_ap'],
                interpretation='joint cumulative SD + NMF' if lo == 'B' else 'added lyric features'))
    for feature in FEATURES:
        vals = {r['model']: r for r in means if r['features'] == feature}
        for plain in ['LR', 'XGBoost']:
            weighted = 'Weighted '+plain
            weighting.append(dict(family=plain, features=feature,
                **{k+'_difference': vals[weighted][k]-vals[plain][k] for k in
                   ['mean_ap', 'mean_roc_auc', 'pooled_precision', 'pooled_recall', 'pooled_f1', 'pooled_FP', 'pooled_TP']}))
        for prefix in ['', 'Weighted ']:
            nonlinear.append(dict(weighting=prefix.strip() or 'Standard', features=feature,
                mean_ap_difference=vals[prefix+'XGBoost']['mean_ap']-vals[prefix+'LR']['mean_ap'],
                mean_roc_auc_difference=vals[prefix+'XGBoost']['mean_roc_auc']-vals[prefix+'LR']['mean_roc_auc']))
    tables = dict(model_comparison=comparison, fold_metrics=folds,
        incremental_lyrics_value=pl.DataFrame(increments), weighting_comparison=pl.DataFrame(weighting),
        nonlinearity_comparison=pl.DataFrame(nonlinear), confusion_matrices=pools,
        threshold_comparison=pl.DataFrame(thresholds), fixed_budget_comparison=pl.DataFrame(budget))
    for name, df in tables.items():
        df.write_csv(out/f'{name}.csv')
    return tables


def run(args):
    base, pca, hist, source, out = [Path(getattr(args, k)).resolve() for k in ['base', 'pca', 'historical', 'source', 'output']]
    out.relative_to(ROOT/'data/processed')
    if out.exists():
        raise FileExistsError('Use a new output directory')
    before = {str(p): a1.snapshot(p) for p in [base, pca, hist]}
    # The historical verifier writes one status JSON. Redirect that write in memory
    # so even historical verification evidence remains byte-for-byte untouched.
    checks = []
    with patch.object(a1, 'dump', lambda path, obj: checks.append(obj)):
        a1.verify(hist, base, pca)
    master, frame, assignments, original_manifest = a1.frozen_check(base, pca, source)
    priv = hist/'Analysis_1/private'
    assert assignments.equals(pl.read_csv(priv/'fold_assignments.csv'))
    assert assignments.height == 6385 and assignments['top10'].sum() == 984
    assert assignments['group'].n_unique() == 2159
    measurements = pl.read_csv(priv/'cumulative_measurements.csv')
    frame = frame.join(measurements.select(ID, 'cumulative_mean_sd'), on=ID, how='left', maintain_order='left', validate='1:1')
    numeric = frame.select(a1.NUMERIC).to_numpy().astype(float)
    numeric[~np.isfinite(numeric)] = np.nan
    ids, y, folds = (assignments[c].to_numpy() for c in [ID, 'top10', 'fold'])
    y = y.astype(int)
    texts = frame['p2_lyrics_revised'].to_numpy()
    historical = pl.read_csv(priv/'predictions.csv')
    predictions = []
    for feature, reference in REFERENCES.items():
        r = historical.filter(pl.col('model') == reference)
        assert r.select(assignments.columns).equals(assignments)
        predictions.append(r.with_columns(pl.lit('LR').alias('model'), pl.lit(feature).alias('features')))
    out.mkdir(parents=True)
    tables = out/'tables'
    tables.mkdir()
    oof = {(model, feature): np.full(len(y), np.nan) for model in MODELS[1:] for feature in FEATURES}
    logs, class_weights, settings = [], [], []
    for fold in range(1, 6):
        train, test = np.flatnonzero(folds != fold), np.flatnonzero(folds == fold)
        w = weights(y[train]); class_weights.append(dict(fold=fold, **w))
        assert not set(assignments['group'].to_numpy()[train]) & set(assignments['group'].to_numpy()[test])
        # Only load trusted local artifacts after the historical hash checks above.
        with (priv/f'fold_{fold}_models.pkl').open('rb') as stream:
            saved = pickle.load(stream)
        np.testing.assert_array_equal(saved['training_ids'], ids[train])
        np.testing.assert_array_equal(saved['test_ids'], ids[test])
        vectorizer, nmf = saved['vectorizer'], saved['nmf']
        vocabulary, idf, components = dict(vectorizer.vocabulary_), vectorizer.idf_.copy(), nmf.components_.copy()
        xt, xv = vectorizer.transform(texts[train]), vectorizer.transform(texts[test])
        np.testing.assert_allclose(vectorizer.idf_, np.log((1+len(train))/(1+xt.getnnz(axis=0)))+1)
        # fit_transform's training W is not saved and differs from transform(X).
        # Reconstruct that exact training representation, checking fitted H.
        reconstructed, nt, logt = a1.m.old.fit_nmf(xt)
        np.testing.assert_allclose(reconstructed.components_, nmf.components_, atol=1e-12, rtol=1e-12)
        nv, logv = a1.m.old.transform_nmf(nmf, xv)
        assert logt[-1]['converged'] and logv[-1]['converged']
        assert vectorizer.vocabulary_ == vocabulary
        np.testing.assert_array_equal(vectorizer.idf_, idf)
        np.testing.assert_array_equal(nmf.components_, components)
        full_train, full_test = np.column_stack([numeric[train], nt]), np.column_stack([numeric[test], nv])
        reference_p = historical.filter((pl.col('model') == REFERENCES['C']) & (pl.col('fold') == fold))['probability'].to_numpy()
        np.testing.assert_allclose(saved['classifiers'][REFERENCES['C']].predict_proba(full_test)[:, 1], reference_p, atol=1e-12, rtol=1e-12)
        for feature, count in FEATURES.items():
            a, b = full_train[:, :count], full_test[:, :count]
            lr = a1.m.old.classifier()
            lr.steps[-1][1].set_params(class_weight='balanced')
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                lr.fit(a, y[train])
            assert not any(issubclass(z.category, ConvergenceWarning) for z in caught)
            imputer, scaler, _ = [s[1] for s in lr.steps]
            expected_median = np.nanmedian(a, axis=0)
            expected_median[np.isnan(expected_median)] = 0
            np.testing.assert_allclose(imputer.statistics_, expected_median)
            assert scaler.n_samples_seen_ == len(train)
            oof['Weighted LR', feature][test] = lr.predict_proba(b)[:, 1]
            settings.append(dict(model='Weighted LR', features=feature, fold=fold, parameters=json.dumps(lr.steps[-1][1].get_params(), sort_keys=True)))
            # The same training-only median imputation is used for both tree models.
            # Numerical scaling is unnecessary for their threshold splits.
            imp = SimpleImputer(strategy='median', keep_empty_features=True).fit(a)
            np.testing.assert_allclose(imp.statistics_, expected_median)
            ai, bi = imp.transform(a), imp.transform(b)
            for model, ratio in [('XGBoost', 1.), ('Weighted XGBoost', w['relative_ratio'])]:
                clf = XGBClassifier(**xgb_settings(ratio))
                clf.fit(ai, y[train])  # No held-out eval_set and no early stopping.
                oof[model, feature][test] = clf.predict_proba(bi)[:, 1]
                settings.append(dict(model=model, features=feature, fold=fold, parameters=json.dumps(clf.get_params(), sort_keys=True)))
            logs.append(dict(fold=fold, features=feature, train_n=len(train), test_n=len(test),
                training_ids_sha256=a1.m.old.fingerprint(ids[train].tolist()),
                vocabulary_size=len(vectorizer.vocabulary_), representation='historical vocabulary/IDF; reconstructed training NMF W, verified H; saved held-out transform',
                nmf_training_transform=logt, nmf_test_transform=logv,
                warnings=[str(z.message) for z in caught]))
        print(f'Fold {fold}/5 complete: nine new model-feature fits', flush=True)
    for (model, feature), p in oof.items():
        predictions.append(assignments.with_columns(pl.lit(model).alias('model'), pl.Series('probability', p), pl.lit(feature).alias('features')))
    pred = pl.concat([r.select([*assignments.columns, 'model', 'probability', 'features']) for r in predictions])
    validate_predictions(pred, assignments)
    pred.write_csv(out/'predictions.csv')
    assignments.write_csv(out/'fold_assignments.csv')
    aggregate(pred, tables)
    pl.DataFrame(class_weights).write_csv(tables/'fold_class_weights.csv')
    for feature in FEATURES:
        settings.append(dict(model='LR', features=feature, fold=0, parameters='Reused verified historical OOF: L2, C=1, lbfgs, max_iter=2000, random_state=42, median imputation, StandardScaler, no class weights'))
    pl.DataFrame(settings).write_csv(tables/'experiment_settings.csv')
    dummy = pl.read_csv(base/'predictions.csv').filter(pl.col('model') == 'Dummy')
    assert dummy.select(assignments.columns).equals(assignments)
    dummy_rows = []
    for fold in range(1, 6):
        r = dummy.filter(pl.col('fold') == fold)
        dummy_rows.append(dict(fold=fold, n=r.height, prevalence=r['top10'].mean(), **metrics(r['top10'].to_numpy(), r['probability'].to_numpy())))
    pl.DataFrame(dummy_rows).write_csv(tables/'dummy_reference.csv')
    dump(out/'fit_log.json', logs)
    assert before == {str(p): a1.snapshot(p) for p in [base, pca, hist]}
    manifest = dict(base=str(base), pca=str(pca), historical=str(hist), source=str(source),
        source_sha256=sha(source), frozen_trees=before, n=len(y), positives=int(y.sum()),
        groups=2159, pooled_prevalence=float(y.mean()), mean_fold_dummy_ap=float(np.mean([r['ap'] for r in dummy_rows])),
        software={p: version(p) for p in ['numpy', 'scipy', 'scikit-learn', 'polars', 'matplotlib', 'xgboost', 'vaderSentiment', 'threadpoolctl']},
        python=platform.python_version(), git_base=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        xgb=XGB, thresholds=THRESHOLDS, budget=.15, budget_rounding='ceil within fold; ties ascending numeric record ID',
        historical_checks=checks, code_sha256={str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__), ROOT/'src/12_topics_and_top10_prediction.py', ROOT/'src/14_preprocessing_ii_analysis.py', ROOT/'src/17_analysis_1.py', *sorted((ROOT/'src/music_success_nlp').glob('*.py'))]},
        output_sha256=a1.snapshot(out))
    dump(out/'run_manifest.json', manifest)
    print('Run complete. Historical trees unchanged.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ['base', 'pca', 'historical', 'source', 'output']:
        parser.add_argument('--'+key, type=Path, required=True)
    with threadpool_limits(limits=4):
        run(parser.parse_args())
