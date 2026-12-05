"""Frozen final comparison: five missing lyrics fits and five audio reconstructions.

No searches or new preprocessing. Outputs containing records/text/models are private.
Run from the original repository with trusted historical artifacts; never load
untrusted pickle files. Existing output directories are refused.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import pickle
import subprocess
from unittest.mock import patch

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from sklearn.metrics import average_precision_score, roc_auc_score
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('analysis1', ROOT/'src/17_analysis_1.py')
a1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a1)
ID = a1.ID
ORDER = ['Dummy', 'Audio only', 'Lyrics only', 'Audio + lyrics']
COUNTS = [0, 10, 14, 24]


def summarize_coefficients(rows):
    """Only common numerical axes are summarized; NMF axes stay fold-specific."""
    result = []
    for model in ORDER[1:]:
        for feature in a1.NUMERIC:
            subset = [r for r in rows if r['model'] == model and r['feature'] == feature]
            if not subset:
                continue
            b = np.array([r['beta'] for r in subset])
            result.append(dict(model=model, feature=feature, beta_mean=float(b.mean()),
                beta_min=float(b.min()), beta_max=float(b.max()), beta_sd=float(b.std()),
                positive_folds=int((b > 0).sum()), negative_folds=int((b < 0).sum()),
                geometric_mean_OR=float(np.exp(b.mean())), OR_min=float(np.exp(b.min())),
                OR_max=float(np.exp(b.max())), scale_min=min(r['scale'] for r in subset),
                scale_max=max(r['scale'] for r in subset)))
    return pl.DataFrame(result)


def figures(means, scores, coefficients, out):
    plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False})
    colors = ['#7B8794', '#386CB0', '#D18B26', '#15806B']
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.3))
    for ax, metric, title in zip(axes, ['ap', 'roc_auc'], ['Average precision (AP)', 'ROC-AUC']):
        for i, model in enumerate(ORDER):
            val = means.filter(pl.col('model') == model)[metric][0]
            points = scores.filter(pl.col('model') == model)[metric].to_numpy()
            ax.bar(i, val, color=colors[i], width=.63, alpha=.85)
            ax.scatter(np.linspace(i-.17, i+.17, 5), points, color='#202B33', s=17, zorder=3)
            ax.text(i, max(val, points.max())+.012, f'{val:.4f}', ha='center', fontsize=11)
        ax.set_xticks(range(4), ['Dummy\n0 predictors', 'Audio\n10 predictors', 'Lyrics\n14 predictors', 'Combined\n24 predictors'])
        ax.set_ylim(0, .4 if metric == 'ap' else .8)
        ax.set_title(title)
        ax.grid(axis='y', alpha=.18)
    fig.suptitle('Lyrics add predictive information within the matched charting sample', fontsize=15)
    fig.text(.5, .015, 'Bars: equal-fold means. Dots: five saved grouped folds; not confidence intervals.\nUnweighted L2 logistic regression; n = 6,385. Lyrics-only fitted for final consolidation.', ha='center', fontsize=10)
    fig.tight_layout(rect=(0, .09, 1, .94))
    fig.savefig(out/'01_baseline_comparison.png', dpi=200)
    plt.close(fig)
    labels = ['Danceability', 'Energy', 'Loudness', 'Speechiness', 'Acousticness',
              'Instrumentalness', 'Liveness', 'Valence', 'Tempo', 'Duration',
              'Log(1 + word count)', 'Recurring-line fraction', 'Mean VADER sentiment', 'Cumulative sentiment SD']
    fig, ax = plt.subplots(figsize=(11, 8))
    for model, offset, color, marker in zip(ORDER[1:], [-.23, 0, .23], colors[1:], ['o', 's', '^']):
        sub = coefficients.filter(pl.col('model') == model)
        ys = np.array([a1.NUMERIC.index(f) for f in sub['feature']]) + offset
        ax.errorbar(sub['beta_mean'], ys,
            xerr=[sub['beta_mean']-sub['beta_min'], sub['beta_max']-sub['beta_mean']],
            fmt=marker, color=color, capsize=3, label=model, markersize=5)
    ax.axvline(0, color='#444444', lw=1)
    ax.set_yticks(range(14), labels)
    ax.invert_yaxis()
    ax.set_xlabel('Coefficient per training-fold standard deviation (log odds)')
    ax.set_title('Conditional associations vary with the predictors included')
    ax.legend(loc='lower left')
    ax.grid(axis='x', alpha=.2)
    fig.text(.5, .015, 'Points: mean coefficient. Lines: observed min–max across five folds, not confidence intervals.\nFold-specific NMF coefficients excluded because their axes are not aligned.', ha='center', fontsize=10)
    fig.tight_layout(rect=(0, .065, 1, 1))
    fig.savefig(out/'02_coefficient_comparison.png', dpi=200)
    plt.close(fig)


def run(args):
    base, pca, hist, a2, source, out, report = [getattr(args, k).resolve() for k in
        ['base', 'pca', 'historical', 'analysis2', 'source', 'output', 'report']]
    out.relative_to(ROOT/'data/processed')
    report.relative_to(ROOT/'reports')
    assert not out.exists() and not report.exists(), 'Choose new output directories'
    paths = [base, pca, hist, a2]
    before = {str(p): a1.snapshot(p) for p in paths}
    checks = []
    with patch.object(a1, 'dump', lambda path, obj: checks.append(obj)):
        a1.verify(hist, base, pca)
    master, frame, assignments, _ = a1.frozen_check(base, pca, source)
    priv = hist/'Analysis_1/private'
    assert assignments.equals(pl.read_csv(priv/'fold_assignments.csv'))
    assert assignments.equals(pl.read_csv(a2/'fold_assignments.csv'))
    assert assignments.height == 6385 and assignments['top10'].sum() == 984
    assert assignments['group'].n_unique() == 2159
    a2manifest = json.loads((a2/'run_manifest.json').read_text())
    for rel, digest in a2manifest['output_sha256'].items():
        assert a1.m.old.sha(a2/rel) == digest, rel
    measurement = pl.read_csv(priv/'cumulative_measurements.csv')
    frame = frame.join(measurement.select(ID, 'cumulative_mean_sd'), on=ID, how='left', maintain_order='left', validate='1:1')
    numeric = frame.select(a1.NUMERIC).to_numpy().astype(float)
    numeric[~np.isfinite(numeric)] = np.nan
    ids, y, folds = [assignments[c].to_numpy() for c in [ID, 'top10', 'fold']]
    y = y.astype(int)
    texts = frame['p2_lyrics_revised'].to_numpy()
    previous = pl.read_csv(priv/'predictions.csv')
    refs = dict(zip(ORDER[1::2], [a1.REF[0], a1.NEW[1]]))
    predictions = []
    for name, oldname in {'Dummy': 'Dummy', **refs}.items():
        origin = pl.read_csv(base/'predictions.csv') if name == 'Dummy' else previous
        r = origin.filter(pl.col('model') == oldname)
        assert r.select(assignments.columns).equals(assignments)
        if name != 'Dummy':
            a2r = pl.read_csv(a2/'predictions.csv').filter((pl.col('model') == 'LR') & (pl.col('features') == ('A' if name == 'Audio only' else 'C')))
            np.testing.assert_array_equal(a2r['probability'], r['probability'])
        predictions.append(r.with_columns(pl.lit(name).alias('model')))
    out.mkdir(parents=True)
    (report/'tables').mkdir(parents=True)
    (report/'figures').mkdir()
    coefficients, intercepts, logs = [], [], []
    lyric_oof = np.full(len(y), np.nan)
    for fold in range(1, 6):
        train, test = np.flatnonzero(folds != fold), np.flatnonzero(folds == fold)
        assert not set(assignments['group'].to_numpy()[train]) & set(assignments['group'].to_numpy()[test])
        with (priv/f'fold_{fold}_models.pkl').open('rb') as handle:
            saved = pickle.load(handle)
        np.testing.assert_array_equal(saved['training_ids'], ids[train])
        np.testing.assert_array_equal(saved['test_ids'], ids[test])
        vectorizer, nmf = saved['vectorizer'], saved['nmf']
        vocab, idf, components = dict(vectorizer.vocabulary_), vectorizer.idf_.copy(), nmf.components_.copy()
        xt, xv = vectorizer.transform(texts[train]), vectorizer.transform(texts[test])
        # Independently confirm training-only vocabulary and IDF, without changing saved objects.
        check_v = a1.m.vectorizer()
        check_v.fit(texts[train])
        assert check_v.vocabulary_ == vocab
        np.testing.assert_array_equal(check_v.idf_, idf)
        reconstructed, nt, nlog = a1.m.old.fit_nmf(xt)
        np.testing.assert_allclose(reconstructed.components_, components, atol=1e-12, rtol=1e-12)
        nv, tlog = a1.m.old.transform_nmf(nmf, xv)
        assert nlog[-1]['converged'] and tlog[-1]['converged']
        assert vectorizer.vocabulary_ == vocab
        np.testing.assert_array_equal(vectorizer.idf_, idf)
        np.testing.assert_array_equal(nmf.components_, components)
        full_train, full_test = np.column_stack([numeric[train], nt]), np.column_stack([numeric[test], nv])
        names = a1.NUMERIC + [f'fold_specific_NMF_{i+1}' for i in range(10)]
        saved_new = {}
        for modelname, cols in [('Audio only', list(range(10))), ('Lyrics only', list(range(10,24))), ('Audio + lyrics', list(range(24)))]:
            a, b = full_train[:, cols], full_test[:, cols]
            if modelname == 'Audio + lyrics':
                model, attempts = saved['classifiers'][a1.NEW[1]], []
            else:
                model, attempts = a1.fit(a, y[train])
                saved_new[modelname] = model
            imputer, scaler, lr = [step[1] for step in model.steps]
            np.testing.assert_allclose(imputer.statistics_, np.nanmedian(a, axis=0))
            imputed = imputer.transform(a)
            np.testing.assert_allclose(scaler.mean_, imputed.mean(axis=0))
            np.testing.assert_allclose(scaler.var_, imputed.var(axis=0))
            assert scaler.n_samples_seen_ == len(train)
            assert lr.class_weight is None and lr.C == 1 and lr.solver == 'lbfgs' and lr.l1_ratio == 0
            probabilities = model.predict_proba(b)[:, 1]
            if modelname == 'Lyrics only':
                lyric_oof[test] = probabilities
                max_error = 0.
            else:
                reference = previous.filter((pl.col('model') == refs[modelname]) & (pl.col('fold') == fold))['probability'].to_numpy()
                np.testing.assert_allclose(probabilities, reference, atol=1e-12, rtol=1e-12)
                max_error = float(np.max(np.abs(probabilities-reference)))
            for j, col in enumerate(cols):
                beta = float(lr.coef_[0,j])
                coefficients.append(dict(model=modelname, fold=fold, feature=names[col], beta=beta,
                    odds_ratio=float(np.exp(beta)), scale=float(scaler.scale_[j]),
                    training_mean=float(scaler.mean_[j]), imputation_median=float(imputer.statistics_[j]),
                    raw_unit_beta=beta/float(scaler.scale_[j])))
            intercepts.append(dict(model=modelname, fold=fold, intercept=float(lr.intercept_[0])))
            logs.append(dict(model=modelname, fold=fold, train_n=len(train), test_n=len(test),
                source='recovered saved fit' if modelname == 'Audio + lyrics' else 'new missing configuration' if modelname == 'Lyrics only' else 'historical fit reconstructed for coefficients',
                max_historical_probability_error=max_error, attempts=attempts, parameters=lr.get_params(),
                features=[names[c] for c in cols], nmf_fit=nlog, nmf_transform=tlog))
        with (out/f'fold_{fold}_models.pkl').open('wb') as handle:
            pickle.dump(saved_new, handle)
        print(f'Fold {fold}/5: lyrics fit; audio reconstructed; full recovered and verified', flush=True)
    predictions.append(assignments.with_columns(pl.lit('Lyrics only').alias('model'), pl.Series('probability', lyric_oof)))
    pred = pl.concat([p.select([*assignments.columns, 'model', 'probability']) for p in predictions])
    rows = []
    for modelname, count in zip(ORDER, COUNTS):
        r = pred.filter(pl.col('model') == modelname)
        assert r.select(assignments.columns).equals(assignments)
        assert np.isfinite(r['probability'].to_numpy()).all()
        for fold in range(1,6):
            s = r.filter(pl.col('fold') == fold)
            rows.append(dict(model=modelname, predictors=count, fold=fold, n=s.height,
                positives=int(s['top10'].sum()), ap=average_precision_score(s['top10'], s['probability']),
                roc_auc=roc_auc_score(s['top10'], s['probability'])))
    scores = pl.DataFrame(rows)
    means = scores.group_by('model', maintain_order=True).agg(pl.col('predictors').first(), pl.col('ap').mean(), pl.col('roc_auc').mean())
    deltas = []
    for hi, lo in [('Audio only','Dummy'), ('Lyrics only','Dummy'), ('Audio + lyrics','Dummy'), ('Lyrics only','Audio only'), ('Audio + lyrics','Audio only'), ('Audio + lyrics','Lyrics only')]:
        for fold in range(1,6):
            a = scores.filter((pl.col('model') == hi) & (pl.col('fold') == fold)).row(0,named=True)
            b = scores.filter((pl.col('model') == lo) & (pl.col('fold') == fold)).row(0,named=True)
            deltas.append(dict(comparison=f'{hi} minus {lo}', fold=fold, ap_difference=a['ap']-b['ap'], roc_auc_difference=a['roc_auc']-b['roc_auc']))
    delta = pl.DataFrame(deltas)
    summary = summarize_coefficients(coefficients)
    for name, table in {'baseline_means':means, 'baseline_folds':scores, 'incremental_folds':delta,
        'incremental_means':delta.group_by('comparison', maintain_order=True).agg(pl.col('ap_difference').mean(),pl.col('roc_auc_difference').mean()),
        'coefficient_folds':pl.DataFrame(coefficients), 'coefficient_summary':summary, 'intercepts':pl.DataFrame(intercepts)}.items():
        table.write_csv(report/'tables'/f'{name}.csv')
    pred.write_csv(out/'predictions.csv')
    assignments.write_csv(out/'fold_assignments.csv')
    # Compact final database: common raw numeric axes plus natural text and saved assignment.
    # NMF has no global predictive columns: each fold has its own training-only basis.
    database = frame.select(ID, 'top10', 'peak_rank', 'p2_lyrics_revised', *a1.NUMERIC).join(
        assignments.select(ID, 'fold', 'group'), on=ID, validate='1:1', maintain_order='left')
    assert database.select(assignments.columns).equals(assignments)
    database.write_parquet(out/'final_analytical_database.parquet')
    figures(means, scores, summary, report/'figures')
    a1.dump(out/'fit_log.json', logs)
    assert before == {str(p): a1.snapshot(p) for p in paths}, 'Historical artifacts changed'
    a1.dump(out/'run_manifest.json', dict(source_sha256=a1.m.old.sha(source), frozen_trees=before,
        git_base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        software=a2manifest['software'], code_sha256=a1.m.old.sha(Path(__file__)),
        outputs=a1.snapshot(out), reports=a1.snapshot(report)))
    a1.dump(report/'validation.json', dict(passed=True, n=6385, positives=984, groups=2159, folds=5,
        new_lyrics_fits=5, reconstructed_audio_fits=5, recovered_full_fits=5,
        historical_predictions_reused=['Dummy','Audio only','Audio + lyrics'], historical_trees_unchanged=True,
        checks=['historical input/output/code hashes', 'saved IDs/targets/groups/folds identical',
        'train-only vocabulary and IDF independently reproduced', 'NMF training components matched at 1e-12',
        'saved full and reconstructed audio probabilities matched at 1e-12', 'training imputation/scaler means and population variances',
        'equal-fold metrics rescored', 'no cross-fold averaging of NMF coefficients']))
    print(means.write_csv(), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ['base','pca','historical','analysis2','source','output','report']:
        parser.add_argument('--'+k, required=True, type=Path)
    with threadpool_limits(limits=4):
        run(parser.parse_args())
