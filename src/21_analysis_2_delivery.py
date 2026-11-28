"""Audit saved Analysis 2, draw aggregate figures and build an allowlisted ZIP.

This does not fit models or overwrite a report directory. Full verification needs
the private historical inputs. The public ZIP supports code/aggregate review.

Documentation scope: the generated result narrative and presentation text below
are specific to the completed frozen analysis_2_20261128_v2 run. They contain
run-specific numerical interpretation, not a general report template for other
experiments. The later documentation-only presentation revision is maintained in
reports/analysis_2_20261128/presentation_12_minutes.md. Do not rerun this delivery
entry point to apply that revision; no analytical refactoring is made here.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from sklearn.metrics import precision_recall_curve

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('analysis2', ROOT/'src/20_analysis_2.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
COLORS = ['#173554', '#168d91', '#c47b35', '#82649a']
FIGURES = ['01_model_ap_comparison.png', '02_incremental_lyrics_value.png',
    '03_precision_recall_tradeoff.png', '04_precision_recall_curves.png',
    '05_confusion_matrices.png', '06_threshold_sensitivity.png']
REQUIRED = ['model_comparison', 'fold_metrics', 'incremental_lyrics_value',
    'weighting_comparison', 'confusion_matrices', 'threshold_comparison',
    'fixed_budget_comparison', 'fold_class_weights', 'experiment_settings',
    'nonlinearity_comparison', 'dummy_reference']


def markdown(df, columns=None):
    rows = df.select(columns).to_dicts() if columns else df.to_dicts()
    names = list(rows[0])
    def fmt(x):
        return f'{x:.6f}' if isinstance(x, float) else str(x)
    return '\n'.join(['| '+' | '.join(names)+' |', '| '+' | '.join(['---']*len(names))+' |'] +
        ['| '+' | '.join(fmt(row[k]) for k in names)+' |' for row in rows])


def audit(run):
    manifest = json.loads((run/'run_manifest.json').read_text())
    for root, tree in manifest['frozen_trees'].items():
        assert m.a1.snapshot(Path(root)) == tree, root
    assert m.sha(manifest['source']) == manifest['source_sha256']
    for rel, digest in manifest['output_sha256'].items():
        assert m.sha(run/rel) == digest, rel
    for rel, digest in manifest['code_sha256'].items():
        assert m.sha(ROOT/rel) == digest, rel
    pred, assignments = pl.read_csv(run/'predictions.csv'), pl.read_csv(run/'fold_assignments.csv')
    m.validate_predictions(pred, assignments)
    base = Path(manifest['base'])
    assert assignments.equals(pl.read_csv(base/'fold_assignments.csv'))
    old = pl.read_csv(Path(manifest['historical'])/'Analysis_1/private/predictions.csv')
    for feature, reference in m.REFERENCES.items():
        assert pred.filter((pl.col('model') == 'LR') & (pl.col('features') == feature))['probability'].equals(old.filter(pl.col('model') == reference)['probability'])
    for row in pl.read_csv(run/'tables/fold_class_weights.csv').iter_rows(named=True):
        expected = m.weights(assignments.filter(pl.col('fold') != row['fold'])['top10'].to_numpy())
        for key, value in expected.items():
            assert np.isclose(row[key], value, rtol=1e-14, atol=1e-14)
    settings = pl.read_csv(run/'tables/experiment_settings.csv')
    for fold in range(1, 6):
        for feature in m.FEATURES:
            def params(model):
                return json.loads(settings.filter((pl.col('model') == model) & (pl.col('features') == feature) & (pl.col('fold') == fold))['parameters'][0])
            a, b = params('XGBoost'), params('Weighted XGBoost')
            # Both APIs report missing=NaN; NaN is unequal to itself numerically.
            assert [k for k in a if json.dumps(a[k], sort_keys=True) != json.dumps(b[k], sort_keys=True)] == ['scale_pos_weight']
            assert a['early_stopping_rounds'] is None
    with tempfile.TemporaryDirectory() as d:
        actual = m.aggregate(pred, Path(d))
        for name, frame in actual.items():
            saved = pl.read_csv(run/'tables'/f'{name}.csv')
            assert frame.equals(saved), name
    for name in REQUIRED:
        table = pl.read_csv(run/'tables'/f'{name}.csv')
        assert table.height > 0
        assert not {m.ID, 'group', 'lyrics', 'p2_lyrics_revised', 'Song', 'Artist'} & set(table.columns)
    # Independent count identities across every threshold/fold configuration.
    for name in ['fold_metrics', 'confusion_matrices', 'threshold_comparison', 'fixed_budget_comparison']:
        for row in pl.read_csv(run/'tables'/f'{name}.csv').iter_rows(named=True):
            assert row['TP']+row['FP'] == row['predicted_positive']
            assert row['TP']+row['FN'] > 0
            assert np.isclose(row['recall'], row['TP']/(row['TP']+row['FN']))
            assert np.isclose(row['precision'], row['TP']/row['predicted_positive'] if row['predicted_positive'] else 0)
    assert subprocess.run(['git', 'check-ignore', str(run/'predictions.csv')], cwd=ROOT, capture_output=True).returncode == 0
    return manifest, pred


def figures(report, tables, pred, manifest):
    dest = report/'figures'; dest.mkdir()
    plt.rcParams.update({'font.size': 12, 'axes.titlesize': 16, 'axes.titlecolor': '#173554',
        'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': 'white', 'axes.facecolor': 'white'})
    comp = tables['model_comparison']
    def save(fig, i):
        fig.savefig(dest/FIGURES[i], dpi=200, facecolor='white'); plt.close(fig)
    fig, ax = plt.subplots(figsize=(11, 5.5), layout='constrained')
    x = np.arange(3)
    for i, model in enumerate(m.MODELS):
        values = comp.filter(pl.col('model') == model)['mean_ap'].to_numpy()
        bars = ax.bar(x+(i-1.5)*.2, values, .19, color=COLORS[i], label=model)
        ax.bar_label(bars, fmt='%.3f', fontsize=9, padding=3)
    ax.axhline(manifest['mean_fold_dummy_ap'], color='#777777', ls='--', label='Mean-fold dummy AP')
    ax.set(xticks=x, xticklabels=['A: audio (10)', 'B: audio + simple lyrics (13)', 'C: full (24)'],
        ylim=(0, .36), ylabel='Average Precision, equal-fold mean', title='Ranking performance on five saved grouped folds')
    ax.legend(loc='upper left', ncols=3, fontsize=10); save(fig, 0)
    fig, ax = plt.subplots(figsize=(10, 5), layout='constrained')
    inc = tables['incremental_lyrics_value']
    for i, model in enumerate(m.MODELS):
        r = inc.filter(pl.col('model') == model)
        vals = [r.filter(pl.col('comparison') == c)['mean_ap_difference'][0] for c in ['B-A', 'C-A']]
        bars = ax.bar(np.arange(2)+(i-1.5)*.2, vals, .19, color=COLORS[i], label=model)
        ax.bar_label(bars, fmt='%.3f', fontsize=10, padding=3)
    ax.set(xticks=[0, 1], xticklabels=['Simple lyrics added (B - A)', 'All lyric features added (C - A)'],
        ylim=(0, .082), ylabel='Change in equal-fold mean AP', title='Lyrics improve observed ranking in each classifier')
    ax.legend(ncols=2, fontsize=10); save(fig, 1)
    full = comp.filter(pl.col('features') == 'C')
    fig, ax = plt.subplots(figsize=(10, 5), layout='constrained')
    for offset, key, color, label in [(-.18, 'pooled_precision', '#173554', 'Precision'), (.18, 'pooled_recall', '#168d91', 'Recall')]:
        bars = ax.bar(np.arange(4)+offset, full[key].to_numpy(), .35, color=color, label=label)
        ax.bar_label(bars, labels=[f'{v:.1%}' for v in full[key]], padding=3)
    ax.set(xticks=np.arange(4), xticklabels=m.MODELS, ylim=(0, .75), ylabel='Pooled out-of-fold fraction',
        title='Full models at threshold 0.5'); ax.legend(); save(fig, 2)
    fig, ax = plt.subplots(figsize=(10, 5.5), layout='constrained')
    for i, model in enumerate(m.MODELS):
        r = pred.filter((pl.col('model') == model) & (pl.col('features') == 'C'))
        precision, recall, _ = precision_recall_curve(r['top10'], r['probability'])
        ap = full.filter(pl.col('model') == model)['pooled_ap'][0]
        ax.step(recall, precision, where='post', color=COLORS[i], lw=1.8,
            ls='--' if model.startswith('Weighted') else '-', label=f'{model}: pooled AP {ap:.3f}')
    ax.axhline(manifest['pooled_prevalence'], color='#777777', ls=':', label=f'Pooled prevalence {manifest["pooled_prevalence"]:.3f}')
    ax.set(xlim=(0, 1), ylim=(0, 1), xlabel='Recall', ylabel='Precision', title='Full models: pooled out-of-fold precision-recall curves')
    ax.legend(fontsize=10); save(fig, 3)
    fig, axes = plt.subplots(2, 2, figsize=(10, 8), layout='constrained')
    for ax, row in zip(axes.flat, full.iter_rows(named=True)):
        matrix = np.array([[row['pooled_TN'], row['pooled_FP']], [row['pooled_FN'], row['pooled_TP']]])
        im = ax.imshow(matrix, vmin=0, vmax=5401, cmap='Blues')
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(matrix[i, j]), ha='center', va='center', fontsize=18,
                    color='white' if matrix[i, j] > 2700 else '#173554')
        ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=['Other charting', 'Top-10'],
            yticklabels=['Other charting', 'Top-10'], xlabel='Predicted', ylabel='Actual', title=row['model'])
    fig.suptitle('Full models at threshold 0.5: pooled counts', color='#173554')
    fig.colorbar(im, ax=axes, label='Records', shrink=.8); save(fig, 4)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout='constrained')
    for i, model in enumerate(m.MODELS):
        r = tables['threshold_comparison'].filter(pl.col('model') == model)
        for ax, key in zip(axes, ['precision', 'recall']):
            ax.plot(r['threshold'], r[key], marker='o', color=COLORS[i],
                ls='--' if model.startswith('Weighted') else '-', label=model)
            ax.set(xlabel='Prespecified threshold', ylabel=f'Pooled {key}', ylim=(0, 1), xticks=m.THRESHOLDS, title=key.capitalize())
    axes[0].legend(fontsize=10)
    fig.suptitle('Full models: descriptive threshold sensitivity', color='#173554'); save(fig, 5)


def documents(report, tables, manifest):
    comp = tables['model_comparison']; full = comp.filter(pl.col('features') == 'C')
    performance = markdown(comp, ['model', 'features', 'mean_ap', 'mean_roc_auc'])
    operating = markdown(full, ['model', 'pooled_precision', 'pooled_recall', 'pooled_TP', 'pooled_FP', 'pooled_predicted_positive'])
    budget = markdown(tables['fixed_budget_comparison'], ['model', 'precision', 'recall', 'TP', 'predicted_positive'])
    increments = markdown(tables['incremental_lyrics_value'])
    weights = markdown(tables['fold_class_weights'])
    limitations = """The sample contains matched English-language Billboard-charting records, not all released music. This is an observational predictive comparison, not a causal estimate of lyrics' effect on success. Complete-credit grouping can share individual performers across folds, so evaluation is not perfectly artist-disjoint. Repeated use of these development folds limits generalization claims. Five folds are not independent experiments; variation is descriptive and no significance tests were conducted. Fixed conservative XGBoost settings do not establish the best achievable performance. Weighted scores are not automatically calibrated probabilities; equal numerical thresholds need not represent equal operating conditions. Pooled ranking also compares scores from different fold models. Matching, outcomes, eligibility and cleaning were not changed."""
    methods = f"""There are 6,385 eligible records, 984 positives and 5,401 negatives, with 2,159 existing groups and five unchanged saved folds. Pooled prevalence is {manifest['pooled_prevalence']:.6f}; mean-fold dummy AP is {manifest['mean_fold_dummy_ap']:.6f}. These have different denominators and should not be conflated. Historical dummy predictions were verified and rescored.

A has the original ten audio predictors. B adds log word count, recurring-line fraction and word-weighted mean VADER sentiment. C adds cumulative_mean_sd and ten fold-specific NMF columns, totaling 24 predictors. **C minus B is the joint addition of cumulative SD and NMF.** No new sentiment features were constructed.

Standard LR reuses verified historical predictions for A, B and C. Weighted LR retains L2, C=1, lbfgs, max_iter=2000 and random_state=42, changing only class_weight to balanced. Both retain median imputation and StandardScaler. XGBoost uses training-fold median imputation without scaling. Every learner sees the same raw numeric and fold-specific text representations.

The saved TF-IDF vocabulary and IDF are reused. Because saved NMF objects contain components but not the original training W matrix, the historical training-only NMF fit is reconstructed and its components checked against the saved model to 1e-12 tolerance. Test text uses the saved fold transform, and saved full-LR predictions are reproduced to 1e-12. Learned vocabulary, IDF and NMF components remain unchanged during held-out transformation. The all-data descriptive NMF is never a predictive input.

XGBoost {manifest['software']['xgboost']} uses objective=binary:logistic, 200 trees, depth=3, learning_rate=.05, subsample=.8, colsample_bytree=.8, min_child_weight=1, reg_lambda=1, reg_alpha=0, tree_method=hist, eval_metric=logloss, random_state=42 and four CPU threads. Standard scale_pos_weight=1; weighted scale_pos_weight=n_negative/n_positive in that training fold. These are prespecified starting settings, with no search, early stopping or held-out tuning.

Balanced LR assigns w0=n/(2*n0) and w1=n/(2*n1). XGBoost assigns relative weights 1 and n0/n1. Both have the same within-fold positive/negative ratio (5.4722–5.5250), but different absolute normalization and different objectives/regularization. They need not yield equivalent fits.

AP is primary and ROC-AUC secondary. Precision, recall, F1, balanced accuracy and accuracy use p>=0.5 in the primary comparison. Precision and F1 are defined as zero when there are no predicted positives (zero_division=0). Equal-fold means give each fold equal weight; pooled metrics combine all out-of-fold records. Each record has exactly one held-out prediction per configuration. Counts are pooled separately from fold means.

The four full models are described at thresholds .10, .15, .20, .30, .40 and .50 without selecting an optimum. A supplementary fixed budget takes ceil(.15*n_fold) records per held-out fold, ordered by descending score then ascending numeric record ID. It selects 959 records overall, slightly above 15% due to rounding, and was not chosen using outcomes."""
    results = """**New observed results:** full standard XGBoost raises equal-fold mean AP from 0.287331 to 0.297460 (+0.010129) relative to historical LR, while mean ROC-AUC is nearly unchanged (0.681049 versus 0.681300). Full weighted XGBoost reaches AP 0.299968; weighted LR reaches 0.282921. XGBoost exceeds the corresponding LR mean AP for A, B and C under both weighting choices, but this does not establish a substantive nonlinear mechanism.

Weighting changes decisions much more than ranking. For full LR, pooled recall at 0.5 rises from 1.12% to 62.91%, while precision falls from 52.38% to 23.77% and false positives rise from 10 to 1,985. AP falls by 0.004409. For full XGBoost, recall rises from 2.34% to 55.18%, precision falls from 46.94% to 25.36%, and false positives rise from 26 to 1,598. AP rises by 0.002508. More detected positives alone is not evidence of better discrimination.

All four classifier configurations gain AP when lyrics are added. Full minus audio AP gains are 0.053966 (LR), 0.050273 (weighted LR), 0.060079 (XGBoost) and 0.060889 (weighted XGBoost). C minus B gains are 0.023655, 0.021955, 0.028380 and 0.030241 respectively; these combine NMF and cumulative SD.

At the fixed 15% budget, LR identifies 315 actual Top-10 records, weighted LR 316, XGBoost 309 and weighted XGBoost 310. Thus the higher XGBoost AP across the complete ranking does not translate into a better result at this particular budget. Differences of a few records are descriptive, not evidence of statistical superiority.

Lowering thresholds increases or preserves recall and the number of predicted positives and false positives. Precision need not be monotonic in general; the complete observed values are supplied. No threshold is recommended as an unbiased optimum."""
    report_text = f"""# Analysis 2: nonlinear classification and class imbalance

Pre-final analysis for 30 November 2026, 08:00 Europe/Budapest. Executed 28 November 2026.

## Research question and historical findings

Do lyric-derived features improve prediction of Billboard Top-10 status beyond audio characteristics among our matched Billboard-charting records?

Analysis 1, presented on 24 November, reported LR mean AP of 0.233365 (audio), 0.263675 (audio + simple lyrics), and 0.287331 (full 24). The 23-predictor configuration had AP 0.287041 and ROC-AUC 0.681415; the 14-predictor configuration had AP 0.263793 and ROC-AUC 0.663594. These are historical reference values, now verified against saved evidence, not newly trained standard LR results. Both historical full configurations found 11/984 positives at threshold .5. Analysis 1 found little incremental contribution from cumulative SD and greater reliance on length/repetition than the tested sentiment features. No additional verified preprocessing correction was identified.

## Feedback and what is new

The professors requested nonlinear classifiers and a response to class imbalance. Analysis 2 adds standard and weighted XGBoost, balanced LR, a threshold description promised in Analysis 1, and a fixed 15% ranking budget. The experiment contains four classifiers by three feature sets, 12 configurations in total, with 45 new fits and 15 reused fold/configuration predictions. No resampling, other classifier families, new cleaning or large parameter search was introduced.

## Experimental design, XGBoost, weighting and safeguards

{methods}

## Actual results

All values below are observed. AP and ROC-AUC are equal-fold means.

{performance}

Full-model operating results below are pooled at threshold .5.

{operating}

{results}

Fixed-budget pooled results:

{budget}

Fold AP ranges (descriptive, not confidence intervals):

{markdown(full, ['model', 'ap_min', 'ap_max', 'ap_std'])}

## Answers to the four questions

1. **Can XGBoost improve ranking?** It gives higher observed mean AP than the corresponding LR in all three feature sets. The gain is modest; ROC-AUC and the 15% budget do not uniformly favor it.
2. **Can weighting improve detection?** Yes at threshold .5, with many more false positives and lower precision. Its AP effect differs by family.
3. **Do lyrics help across families?** Yes descriptively in all four classifier configurations. C versus B measures two additions jointly.
4. **What do thresholds change?** They change binary decisions, recall and false-positive burden without changing a model's ranking or AP. The tables describe trade-offs, not a selected optimal rule.

## Limitations

{limitations}

## Remaining questions and discussion points

- What false-positive burden is acceptable for the intended use? The current task supplies no decision costs.
- Should final reporting prioritize ranking overall or a fixed review capacity? The AP and 15% budget results illustrate different answers.
- Can an untouched external or later-period sample be reserved for future work? This assignment does not add such an analysis.
- Does cumulative SD represent the intended emotional progression? Its retention maintains continuity, not evidence of strong value.

## Pre-final conclusions and preparation for the research note

Lyric-derived features provide additional observed predictive information beyond audio in both classifier families. Conservative XGBoost improves mean AP modestly. Class weighting mainly changes the operating trade-off at .5, with limited or adverse changes in AP. These are predictive associations within the matched sample.

For the final research note, combine the verified Analysis 1 interpretation with these comparisons, distinguish historical/reused and new fits, retain the selection/grouping limitations, and explain why AP and threshold decisions answer different questions. Both presenting members should rehearse the learning guide and nine-slide outline. No additional experiment is needed for this submission.

## Files and reproduction

See [reproduction.md](reproduction.md), [validation_results.md](validation_results.md), [presentation_12_minutes.md](presentation_12_minutes.md), tables/ and figures/. Record-level predictions and fitted text artifacts remain private. The personal learning guide is excluded from the formal ZIP.

## Method references

- [XGBoost parameter documentation](https://xgboost.readthedocs.io/en/stable/parameter.html) describes the parameters and positive-class weighting.
- [scikit-learn LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) specifies balanced class weights.
"""
    (report/'report.md').write_text(report_text, encoding='utf-8')
    (report/'methods.md').write_text('# Method details\n\n'+methods+'\n\n## Actual training-fold class weights\n\n'+weights+'\n\n## Predictor order\n\n'+', '.join(m.a1.NUMERIC)+', followed by ten fold-specific NMF scores.\n', encoding='utf-8')
    (report/'learning_guide.md').write_text(learning(methods, results, limitations, performance, operating, budget, increments, tables), encoding='utf-8')
    (report/'presentation_12_minutes.md').write_text(presentation(performance, operating, budget), encoding='utf-8')


def learning(methods, results, limitations, performance, operating, budget, increments, tables):
    return f"""# Personal learning guide: Analysis 2

This is for preparation, separate from the formal ZIP. Read the concepts first, then explain the observed results aloud without the formulas.

## 1. What logistic regression assumes

Logistic regression predicts a score p using log(p/(1-p)) = intercept + b1*x1 + ... + bk*xk. The right side is a weighted sum. A one-unit change in x1 adds the same b1 to log-odds, whatever the value of x2, unless we explicitly add an interaction. The probability itself is curved by the logistic function, so “linear” refers to log-odds. Odds of 1 mean probability .5; odds of 3 mean .75. Our historical LR contains no manually added interaction or polynomial terms. L2 regularization discourages large coefficients; C=1 controls its strength, with smaller C giving stronger regularization. Scaling makes the predictors comparable for that penalty.

## 2. Nonlinearity, interactions and decision trees

A nonlinear relationship could mean moderate tempo is associated with higher success scores than either low or high tempo. An interaction means the association with tempo depends on another feature, such as energy. These are examples, not findings about our data.

A decision tree asks a sequence of questions such as “energy <= .6?” and then “word count <= 250?”. Each record follows one path to a leaf. Splits divide the feature space into regions. A split under a previous split naturally lets one feature's role depend on another. A deep tree can memorize accidental details; depth limits and regularization reduce that flexibility. For binary logistic boosting, leaves add numerical corrections to a running score rather than simply taking a majority vote.

## 3. Boosting and XGBoost

Boosting builds trees sequentially. Each new tree tries to reduce errors in the current model according to a loss function. With logistic loss, the direction is related to y-p: a positive song scored .2 needs an upward correction, whereas a negative song scored .8 needs a downward correction. XGBoost also uses second-derivative information and penalizes tree complexity. Trees add corrections on the margin/log-odds scale, then the logistic function converts that sum into a score between zero and one. It is not 200 independent trees voting.

Our 200 trees are shallow (maximum depth 3). learning_rate=.05 makes each correction small. subsample=.8 uses a random subset of training records per tree; colsample_bytree=.8 uses a subset of predictors. min_child_weight=1 requires enough summed curvature in a child; it is not literally a minimum of one record. reg_lambda=1 penalizes large leaf values with L2, while reg_alpha=0 adds no L1 penalty. hist groups candidate split values into bins for efficient training. eval_metric=logloss names a metric and does not imply we used validation for early stopping. random_state=42 controls randomness and n_jobs=4 limits CPU threads. These settings were fixed before looking at results.

## 4. Imbalance and class weighting

Only 984/6385 = 15.41% of records are Top-10. Always saying “other charting” gives 84.59% accuracy but zero recall. Thus accuracy alone is misleading.

Weighting makes some training errors contribute more to the objective. In a toy training set with 80 negatives and 20 positives, balanced LR uses weights 100/(2*80)=.625 and 100/(2*20)=2.5. Their ratio is 4. XGBoost instead uses 1 and 80/20=4. Both equalize total class contributions in this example, but the total weight differs and regularization interacts with the objective. Our actual ratios are about 5.47–5.52 and are calculated separately inside each training fold. Weighted fitting does not guarantee improved ranking.

Resampling duplicates/removes training observations or constructs synthetic ones. Weighting keeps the records and changes their loss contributions. We did not perform oversampling, undersampling or SMOTE. Held-out class distributions stay unchanged.

## 5. Ranking, decisions and metrics

A score ranking orders records from most to least promising. A threshold turns those scores into yes/no decisions. Scores .4 and .3 rank the first record higher, even though both are negative at .5. Lowering a threshold leaves ranking unchanged.

Suppose ten records include four positives. A rule flags five records and finds three positives: TP=3, FP=2, FN=1, TN=4. Precision=3/5=.60 tells us how often a flagged record is positive. Recall=3/4=.75 tells us how many positives we found. F1=2*.60*.75/(.60+.75)=.667 balances them. Specificity=4/6=.667, balanced accuracy=(.75+.667)/2=.708, and accuracy=(3+4)/10=.70. Balanced accuracy gives the two classes equal influence. If a rule flags nothing, precision is undefined mathematically; our tables deliberately record it as zero, along with F1 and recall.

Average Precision summarizes precision as recall grows along the ranked list. With no tied scores and positives at ranks 1, 3 and 5, AP=(1/1+2/3+3/5)/3=.756. With ties, sklearn groups equal-score thresholds and weights precision by increases in recall. AP is not trapezoidal area under the plotted curve. It is sensitive to prevalence and the high-ranked positives. Our constant-score dummy has AP equal to each test fold's prevalence. Equal-fold mean AP averages five fold APs; pooled AP first merges all out-of-fold scores and recomputes AP. Those are different quantities.

ROC-AUC measures how often a random positive is ranked above a random negative, awarding half credit for ties. It is useful for overall separation, but AP focuses more directly on precision for the minority positive class. ROC-AUC .68 is not 68% classification accuracy.

## 6. Thresholds and calibration

Lower thresholds flag more records, increasing or preserving recall and false positives. Precision can go up or down locally depending on the next records included. Our thresholds were fixed at .10, .15, .20, .30, .40 and .50. We did not pick the best F1 threshold and call its performance unbiased.

Calibration means records receiving a score near .3 are positive about 30% of the time. Reweighting training changes the target trade-off, so a weighted score of .5 is not automatically a 50% real-world Top-10 probability. Even unweighted scores need calibration assessment before such a claim. Equal thresholds do not imply equal numbers flagged or equal decision costs across models. We do not add calibration experiments here.

## 7. Why grouped cross-validation and training-only features matter

Related records can share audio, text or artist credits. Letting linked records enter training and test can make prediction look easier than it is. Saved groups stay wholly inside one fold; each record is held out once. Our grouping uses complete credits and known links, so different credits can still share performers. Say “no overlap under the existing grouping definition,” not “perfectly artist-disjoint.”

Vocabulary, IDF, NMF, medians and scaling must come only from training records. Otherwise test information influences the representation before evaluation. The ten NMF columns may mean different things in different folds. That is acceptable because models are fitted and evaluated using their own fold's representation. The all-data NMF used to interpret components in Analysis 1 is unsuitable as predictive input.

## 8. Actual experiment

{methods}

## 9. Read the observed results

{performance}

{results}

The precision/recall and count results at .5 are:

{operating}

For the fixed budget:

{budget}

Incremental AP comparisons:

{increments}

## 10. Guide to every table

- **model_comparison.csv:** all 12 configurations. mean_* columns are equal-fold means, pooled_* columns recompute on all records. Full weighted XGBoost mean AP is .299968 while pooled AP is .296158. AP min/max/std describe fold variation, not confidence intervals.
- **fold_metrics.csv:** 60 rows, one per classifier/feature/fold. Full LR AP ranges .247797–.339172; full weighted XGBoost ranges .280984–.322253. Do not treat these five folds as independent trials.
- **incremental_lyrics_value.csv:** B-A, C-A and C-B within each classifier. For XGBoost, C-A is .060079 and C-B is .028380. C-B includes both NMF and cumulative SD.
- **weighting_comparison.csv:** weighted minus standard at the same feature set. Full LR AP changes -.004409 while full XGBoost changes +.002508. The much larger recall changes concern decisions at .5.
- **confusion_matrices.csv:** pooled metrics and counts for all 12 configurations. Full weighted XGBoost has TN=3803, FP=1598, FN=441, TP=543; 2141 records are flagged.
- **threshold_comparison.csv:** 24 rows: four full models times six thresholds. Read precision and false positives together with recall; the .5 rows agree with the main confusion table.
- **fixed_budget_comparison.csv:** all four models flag 959 records. Weighted LR finds 316 positives and weighted XGBoost 310, despite the latter's higher overall AP. A single budget describes one part of the ranking.
- **fold_class_weights.csv:** actual training counts and formulas. Fold 1 has 4323 negatives and 789 positives, giving LR weights .591256 and 3.239544 and XGBoost ratio 5.479087. Held-out labels do not enter these calculations.
- **experiment_settings.csv:** exact estimator parameters for each new fit plus explicit reused LR references. The two XGBoost variants differ only in scale_pos_weight.
- **nonlinearity_comparison.csv:** XGBoost minus corresponding LR. Full standard difference is +.010129 AP; full weighted difference is +.017047. A higher AP does not explain which nonlinear patterns caused it.
- **dummy_reference.csv:** verified historical dummy scores by fold. The dummy has no ranking discrimination; fold AP equals fold prevalence and ROC-AUC=.5. It provides a reference, not a competitive learner.

## 11. Guide to every figure

1. **01_model_ap_comparison.png:** compare classifiers within A, B and C; all full bars exceed their audio bars. The horizontal reference is mean-fold dummy AP, matching the aggregation of the bars.
2. **02_incremental_lyrics_value.png:** zero means no observed AP gain over audio. Full gains are about .050–.061 across the four classifiers.
3. **03_precision_recall_tradeoff.png:** the full LR recall bar grows from 1.12% to 62.91% with weighting, while precision drops. These are pooled decisions at .5, not fold averages.
4. **04_precision_recall_curves.png:** each curve summarizes a full model across score cutoffs. Legends use pooled AP; the reference is pooled prevalence. Curves can cross, so no uniform dominance is implied.
5. **05_confusion_matrices.png:** rows are actual classes, columns predicted classes, ordered other-charting then Top-10. All panels share one colour scale. Compare the rise in TP with the much larger rise in FP.
6. **06_threshold_sensitivity.png:** solid lines are standard models, dashed are weighted. Moving left changes operating conditions. It does not refit a model or change its AP.

## 12. Threshold details to practice reading

{markdown(tables['threshold_comparison'], ['model', 'threshold', 'precision', 'recall', 'TP', 'FP', 'predicted_positive'])}

## 13. Likely professor questions

**Why XGBoost?** It directly addresses the nonlinear-classifier feedback using shallow boosted trees with fixed conservative parameters.

**Did you tune it?** No. We used the prespecified settings, no early stopping and no held-out tuning.

**Are lyrics useful?** They improve observed mean AP beyond audio in all four classifier configurations in this matched charting sample. This is not a causal or universal claim.

**Does weighting solve imbalance?** It changes the cost emphasis and increases recall at .5, while also increasing false positives. It does not guarantee better ranking.

**Which model wins?** Weighted XGBoost has the highest mean AP (.299968). Weighted LR finds the most positives at the fixed budget (316). The relevant criterion depends on the task; these differences have not been tested for significance.

**Why retain cumulative SD?** To continue the 24-predictor Analysis 1 model. Its historical incremental contribution was small. C-B jointly adds it and NMF.

**Why no optimal threshold?** Selecting and evaluating a threshold on the same held-out results would overstate its performance. We only describe fixed thresholds here.

**Why not Random Forest, SVM or SMOTE too?** The focused assignment asks for one nonlinear family and weighting. Additional families or sampling would expand scope without being necessary to address the feedback.

**Does higher AP prove nonlinear relationships?** No. It is a predictive comparison of two fitting procedures with different inductive biases. We did not isolate or substantively validate interactions.

**Can you claim artist-disjoint generalization?** No. Complete-credit groups can share performers, and the folds have been reused during development.

**What remains before final submission?** Rehearse the method and trade-offs, integrate the verified results into the final note, and agree what false-positive burden would matter in an eventual application.

## 14. Limits to remember

{limitations}

Method references: [XGBoost parameters](https://xgboost.readthedocs.io/en/stable/parameter.html), [scikit-learn LR](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html).
"""


def presentation(performance, operating, budget):
    return f"""# Analysis 2: 12-minute presentation outline

Nine main slides, 12:00 total. White backgrounds, navy titles (#173554), teal highlights (#168d91). Use at least 28–32 pt slide titles and readable 18–22 pt body text. Avoid putting complete CSV tables on slides. No PowerPoint generated. Both members should understand every slide; suggested split is slides 1–5 / 6–9, with either member able to answer questions.

## Slide 1 — Research question and previous results (0:00–1:00)

Audience wording:
- Do lyric-derived features improve Top-10 prediction beyond audio among matched Billboard-charting records?
- Analysis 1 LR mean AP: audio .233, simple lyrics .264, full .287.
- At threshold .5, the full model found only 11 of 984 Top-10 records.

Visual: three compact historical numbers. Notes: these are verified historical results, not new standard-LR training. Explain that the sample contains charting songs only. The full model retains cumulative SD for continuity.

## Slide 2 — Professor feedback and new objectives (1:00–1:50)

Audience wording:
- Test a nonlinear classifier: XGBoost.
- Address imbalance with class weighting.
- Describe threshold trade-offs and lyrics' added predictive value.

Notes: this responds directly to the feedback and the promised threshold follow-up. The scope is fixed: one nonlinear family, no resampling or parameter search.

## Slide 3 — How XGBoost learns (1:50–3:15)

Audience wording:
- Trees split records using feature thresholds.
- Successive trees correct the model's current errors.
- 200 shallow trees, depth 3, learning rate .05.

Visual: a short text example “energy threshold, then word-count threshold,” explicitly labelled illustrative. Notes: logistic regression is additive on the log-odds scale. Trees can represent nonlinear patterns and interactions. Boosting adds corrections, not independent majority votes. Parameters were prespecified and held-out folds were not used for early stopping.

## Slide 4 — Imbalance and weighting (3:15–4:30)

Audience wording:
- 984 Top-10 / 6,385 records: 15.41% positive.
- Training positive-to-negative weight ratio: about 5.5.
- Weighted fitting can flag more positives and more false positives.

Notes: balanced LR uses n/(2*n_class); XGBoost weights positives by n_negative/n_positive. Compute these in training folds only. Same relative ratio, different normalization/objectives. No held-out resampling. Weighted scores are not automatically calibrated probabilities.

## Slide 5 — Fixed experimental design (4:30–5:45)

Audience wording:
- Four classifiers × A audio / B simple lyrics / C full = 12 configurations.
- Same sample, five saved grouped folds and training-only transformations.
- AP primary, ROC-AUC secondary; classification threshold .5.

Notes: standard LR reuses verified historical predictions; 45 new fits cover the other nine configurations. C-B jointly adds NMF and cumulative SD. Groups use complete artist credits and can share individual performers. Fold reuse limits generalization claims. Explain equal-fold mean versus pooled results before the figures.

## Slide 6 — Model performance comparison (5:45–7:15)

Visual: figures/01_model_ap_comparison.png.

Audience wording:
- Full mean AP: LR .2873, weighted LR .2829, XGBoost .2975, weighted XGBoost .3000.
- Standard XGBoost gains .0101 AP over LR.
- Full ROC-AUC remains around .68.

Notes: identify the no-skill line. XGBoost has higher corresponding mean AP for A/B/C, but the gain is modest and no significance test was performed. A better predictive fit does not establish a substantive nonlinear mechanism. The graph uses equal-fold mean AP.

## Slide 7 — Detection and threshold trade-offs (7:15–9:15)

Visual: figures/03_precision_recall_tradeoff.png; use figures/04_precision_recall_curves.png as a small second view only if readable, otherwise backup.

Audience wording:
- Full weighted LR at .5: recall 62.9%, precision 23.8%, 1,985 false positives.
- Full weighted XGBoost at .5: recall 55.2%, precision 25.4%, 1,598 false positives.
- At the same 15% review budget: LR 315, weighted LR 316, XGBoost 309, weighted XGBoost 310 true positives.

Notes: compare with unweighted LR's 11 true positives and 10 false positives. Weighting increases detection by flagging many more records. Prespecified lower thresholds also increase recall and false positives; we do not select an optimum. AP describes overall ranking, while the budget describes one part of it. All budget models flag 959 records because of per-fold ceiling. These precision/recall results are pooled.

## Slide 8 — Incremental value of lyrics (9:15–10:30)

Visual: figures/02_incremental_lyrics_value.png.

Audience wording:
- Lyrics improve observed mean AP in every classifier configuration.
- Full minus audio gains range from .0503 to .0609.
- C minus B jointly adds cumulative SD and NMF.

Notes: do not claim an isolated NMF effect in this experiment. Historical Analysis 1 separated cumulative SD and found little value under LR. The new experiment asks whether lyric value persists across classifier families.

## Slide 9 — Pre-final conclusions and discussion (10:30–12:00)

Audience wording:
- XGBoost gives modest AP gains; lyrics remain informative.
- Weighting changes the precision-recall trade-off much more than ranking.
- Which false-positive burden or review budget matters for the intended use?
- Final note: combine results and retain sample/grouping limitations.

Notes: predictive associations, not causality. No claim about all released music or perfectly artist-disjoint testing. Reused folds limit generalization; no naive fold significance tests. Invite discussion about decision costs and a future untouched sample, without promising more models for this assignment.

## Backup material

- figures/05_confusion_matrices.png: shared colour scale, actual rows/predicted columns.
- figures/06_threshold_sensitivity.png: six fixed thresholds, solid/dashed weighting distinction.
- figures/04_precision_recall_curves.png: pooled curves and prevalence reference.
- tables/threshold_comparison.csv, tables/fold_class_weights.csv and methods.md for exact calculations.

Detailed AP/ROC-AUC reference:

{performance}

Pooled threshold .5 reference:

{operating}

Fixed-budget reference:

{budget}

Rehearsal check: each presenter should explain a tree split, boosting, the class-weight formula, AP versus recall, why C-B is joint, and why a higher recall alone does not prove better ranking. Practise to 11:30–12:00 without reading tables aloud.
"""


def package(run, report):
    """Only explicitly permitted files enter the archive; no recursive private copy."""
    public_docs = ['report.md', 'methods.md', 'presentation_12_minutes.md', 'reproduction.md', 'validation_results.md', 'run_manifest_public.json', 'validation.json']
    code = ['src/12_topics_and_top10_prediction.py', 'src/14_preprocessing_ii_analysis.py',
        'src/17_analysis_1.py', 'src/20_analysis_2.py', 'src/21_analysis_2_delivery.py',
        'src/music_success_nlp/__init__.py', 'src/music_success_nlp/preprocessing_ii.py',
        'src/music_success_nlp/cumulative_sentiment.py', 'src/music_success_nlp/analysis_delivery.py',
        'tests/test_analysis_1.py', 'tests/test_analysis_2.py', 'tests/test_analysis_delivery.py',
        'tests/test_preprocessing_ii.py', 'requirements-analysis2.txt', 'pyproject.toml', 'uv.lock', 'README.md']
    entries = {name: report/name for name in public_docs}
    entries.update({f'tables/{n}.csv': report/'tables'/f'{n}.csv' for n in REQUIRED})
    entries.update({f'figures/{n}': report/'figures'/n for n in FIGURES})
    entries.update({f'code/{n}': ROOT/n for n in code})
    inventory = {name: m.sha(path) for name, path in entries.items()}
    target = run/'Analysis_2_submission.zip'
    assert not target.exists()
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, path in entries.items():
            z.write(path, name)
        z.writestr('submission_manifest.json', json.dumps(dict(included_sha256=inventory,
            manifest_self_hash_excluded=True, excluded=['lyrics', 'record-level predictions/data', 'fitted vocabularies/models', 'private error reviews', 'personal learning guide', 'caches', 'credentials']), indent=2))
    with zipfile.ZipFile(target) as z:
        assert set(z.namelist()) == set(inventory) | {'submission_manifest.json'}
        for name, digest in inventory.items():
            assert m.hashlib.sha256(z.read(name)).hexdigest() == digest
        assert not any(n.endswith(('.pkl', '.parquet', '.npz')) or 'predictions.csv' in n for n in z.namelist())
        for name in z.namelist():
            if name.endswith('.csv'):
                assert m.ID not in z.read(name).decode().splitlines()[0]
        with tempfile.TemporaryDirectory() as d:
            z.extractall(d)
            extracted = Path(d)
            subprocess.run([sys.executable, '-m', 'compileall', '-q', str(extracted/'code/src')], check=True)
            # Run tests from extracted code so missing helper imports are caught.
            result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                cwd=extracted/'code', capture_output=True, text=True)
            (run/'archive_tests.txt').write_text(result.stdout+result.stderr, encoding='utf-8')
            assert result.returncode == 0, result.stderr
    m.dump(run/'package_verification.json', dict(passed=True, zip_sha256=m.sha(target), members=len(inventory)+1,
        checks=['exact allowlist', 'every member hash', 'no private data files', 'CSV identifier exclusion', 'extracted source compilation', 'extracted archive tests']))
    return target


def main(args):
    run, report = args.run.resolve(), args.report.resolve()
    if report.exists():
        raise FileExistsError('Choose a new report directory')
    manifest, pred = audit(run)
    report.mkdir(parents=True)
    shutil.copytree(run/'tables', report/'tables')
    tables = {name: pl.read_csv(run/'tables'/f'{name}.csv') for name in REQUIRED}
    figures(report, tables, pred, manifest)
    documents(report, tables, manifest)
    result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
        cwd=ROOT, capture_output=True, text=True)
    (run/'tests.txt').write_text(result.stdout+result.stderr, encoding='utf-8')
    assert result.returncode == 0, result.stderr
    checks = ['historical tree hashes unchanged', 'historical verifier read-only redirection', 'source hash',
        'saved output and executed code hashes', 'identical IDs/outcomes/groups/folds', 'historical LR score identity',
        'one OOF prediction per configuration/record', 'training-fold weights', 'XGBoost weighting-only parameter difference',
        'aggregate recomputation', 'independent confusion identities', 'all required aggregates', 'private outputs ignored']
    m.dump(report/'validation.json', dict(passed=True, checks=checks, unittest_returncode=result.returncode,
        runtime_checks=['training-only vocabulary/IDF', 'reconstructed NMF components match historical', 'test transform reproduces historical full LR scores', 'no group overlap', 'training medians/scaler counts', 'no LR convergence warnings']))
    summary = '\n'.join(line for line in (result.stdout+result.stderr).splitlines() if line.startswith('Ran ') or line == 'OK')
    (report/'validation_results.md').write_text('# Validation results\n\nExecuted successfully:\n\n'+summary+'\n\n'+
        '\n'.join('- '+x for x in checks)+'\n\nRuntime training safeguards are recorded in validation.json and the private fit_log.json. Historical verifier output was redirected in memory to preserve its existing verification.json. The gstack wrapper detected no checks; the repository-documented unittest discovery command was executed directly.\n\nPackaging performs exact-member and hash validation, excludes private files by allowlist, compiles extracted source and runs its included tests. The separate private package_verification.json records the completed archive checks.\n', encoding='utf-8')
    public_manifest = {k: v for k, v in manifest.items() if k not in ['frozen_trees', 'base', 'pca', 'historical', 'source', 'historical_checks', 'output_sha256']}
    public_manifest['private_input_requirements'] = ['frozen preprocessing v2', 'frozen PCA v3', 'complete Analysis 1 v1 run', 'corrected source parquet']
    public_manifest['aggregate_sha256'] = {f'tables/{n}.csv': m.sha(report/'tables'/f'{n}.csv') for n in REQUIRED}
    m.dump(report/'run_manifest_public.json', public_manifest)
    (report/'reproduction.md').write_text('''# Reproduction and public review

The ZIP includes commented analysis/delivery code, aggregate tables, figures and exact direct dependencies. It intentionally excludes copyrighted lyrics, record-level data/predictions, vocabularies and fitted objects. The ZIP alone cannot rerun training or fully verify private historical artifacts.

## Public code review

Use Python 3.12.14. From the extracted code directory:

```powershell
uv venv --python 3.12
uv pip install -r requirements-analysis2.txt
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

The historical pyproject.toml and uv.lock are included unchanged for provenance. requirements-analysis2.txt is the additive Analysis 2 dependency specification, including XGBoost 3.4.1. Do not use uv sync to remove that additive dependency. Existing historical packages were not upgraded. Installed direct versions and Python are in run_manifest_public.json; historical exact versions remain checked by the historical verifier.

## Full private reproduction

Requires the original repository layout and four trusted private inputs: preprocessing_ii_20261115_v2, preprocessing_ii_pca_20261115_v3, the complete analysis_1_20261121_v1 run, and billboard_lyrics_corrected_2000_2022.parquet. Transfer these privately. The full Analysis 1 directory must contain its original manifests, saved folds, predictions and five fold model pickles, including packaging-era executed-code evidence. Never load model pickles from an untrusted source.

From the repository root, choose NEW run and report directories. On the original machine:

```powershell
.venv/Scripts/python.exe src/20_analysis_2.py --base data/processed/preprocessing_ii_20261115_v2 --pca data/processed/preprocessing_ii_pca_20261115_v3 --historical .analysis-1-worktree/data/processed/analysis_1_20261121_v1 --source data/processed/billboard_lyrics_corrected_2000_2022.parquet --output data/processed/analysis_2_reproduction_v1
.venv/Scripts/python.exe src/21_analysis_2_delivery.py --run data/processed/analysis_2_reproduction_v1 --report reports/analysis_2_reproduction_v1
```

Replace input paths for relocation; the historical verifier accepts explicit v2/v3 overrides without modifying old evidence. The new run manifest records those resolved paths, software, source/code/output hashes and frozen trees. The script refuses existing run/report directories. Preserving the original ignored historical trees and repository .gitignore is required. For a fresh private checkout install the project with uv pip install -e . after installing the pinned requirements, or put src on PYTHONPATH.

The 15 standard LR fold predictions are reused; 45 new fits are executed. New standard LR training is not claimed. Threshold comparisons are descriptive. No hyperparameter/threshold selection takes place.

The completed private run is data/processed/analysis_2_20261128_v2. The earlier v1 directory records an aborted validation attempt before model fitting: comparing pickled NMF state caught mutable iteration metadata, so the check now explicitly compares learned components, vocabulary and IDF. No result was selected between runs. All historical trees were unchanged.
''', encoding='utf-8')
    target = package(run, report)
    print(f'Validated report: {report}\nSubmission ZIP: {target}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    main(parser.parse_args())
