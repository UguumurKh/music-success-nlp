# Analysis 2: 12-minute presentation outline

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

Visual: the compact comparison table below. Move the full four-model trade-off figure and precision-recall curves to backup so this slide remains within its existing two-minute allocation.

Audience wording:
- Weighting and lowering the threshold give similar operating results in this full-model example.
- More recall does not necessarily mean better ranking.
- This is a descriptive comparison, not a selected optimal threshold.

| Full classifier and threshold | TP | FP | Recall | Precision |
| --- | --- | --- | --- | --- |
| Standard LR, 0.50 | 11 | 10 | 1.12% | 52.38% |
| Standard LR, 0.15 | 639 | 2,074 | 64.94% | 23.55% |
| Weighted LR, 0.50 | 619 | 1,985 | 62.91% | 23.77% |

Notes (two minutes): use about 30 seconds for the original LR operating point, 45 seconds to compare the two higher-recall rows, and 45 seconds for the interpretation. Lowering standard LR's threshold to .15 finds 20 more positives and produces 89 more false positives than weighted LR at .5. Their precision and recall are similar here; this does not establish that the fitted models, rankings or flagged records are identical. Threshold changes leave standard LR's ranking and AP unchanged. Weighting changes the fitted model, and full weighted LR mean AP is actually lower (.282921 versus .287331). Thus increased recall alone does not demonstrate improved ranking. The .15 threshold was one of six prespecified descriptive thresholds, not an optimum selected for deployment. These are pooled out-of-fold operating results, verified in [threshold_comparison.csv](tables/threshold_comparison.csv).

Keep the fixed-budget detail in backup: at the same 15% budget, LR finds 315 positives, weighted LR 316, XGBoost 309 and weighted XGBoost 310; all flag 959 records. Mention only that the budget comparison does not uniformly favour XGBoost if time permits. The nine-slide schedule remains 12:00 total.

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

- figures/03_precision_recall_tradeoff.png: the four full classifiers at .5. Weighted XGBoost has recall 55.18%, precision 25.36% and 1,598 false positives.
- figures/05_confusion_matrices.png: shared colour scale, actual rows/predicted columns.
- figures/06_threshold_sensitivity.png: six fixed thresholds, solid/dashed weighting distinction.
- figures/04_precision_recall_curves.png: pooled curves and prevalence reference.
- tables/threshold_comparison.csv, tables/fold_class_weights.csv and methods.md for exact calculations.

Detailed AP/ROC-AUC reference:

| model | features | mean_ap | mean_roc_auc |
| --- | --- | --- | --- |
| LR | A | 0.233365 | 0.628082 |
| LR | B | 0.263675 | 0.663857 |
| LR | C | 0.287331 | 0.681300 |
| Weighted LR | A | 0.232649 | 0.628559 |
| Weighted LR | B | 0.260966 | 0.664298 |
| Weighted LR | C | 0.282921 | 0.681548 |
| XGBoost | A | 0.237381 | 0.643926 |
| XGBoost | B | 0.269080 | 0.661308 |
| XGBoost | C | 0.297460 | 0.681049 |
| Weighted XGBoost | A | 0.239079 | 0.641596 |
| Weighted XGBoost | B | 0.269727 | 0.660466 |
| Weighted XGBoost | C | 0.299968 | 0.682769 |

Pooled threshold .5 reference:

| model | pooled_precision | pooled_recall | pooled_TP | pooled_FP | pooled_predicted_positive |
| --- | --- | --- | --- | --- | --- |
| LR | 0.523810 | 0.011179 | 11 | 10 | 21 |
| Weighted LR | 0.237711 | 0.629065 | 619 | 1985 | 2604 |
| XGBoost | 0.469388 | 0.023374 | 23 | 26 | 49 |
| Weighted XGBoost | 0.253620 | 0.551829 | 543 | 1598 | 2141 |

Fixed-budget reference:

| model | precision | recall | TP | predicted_positive |
| --- | --- | --- | --- | --- |
| LR | 0.328467 | 0.320122 | 315 | 959 |
| Weighted LR | 0.329510 | 0.321138 | 316 | 959 |
| XGBoost | 0.322211 | 0.314024 | 309 | 959 |
| Weighted XGBoost | 0.323253 | 0.315041 | 310 | 959 |

Rehearsal check: each presenter should explain a tree split, boosting, the class-weight formula, AP versus recall, why C-B is joint, and why a higher recall alone does not prove better ranking. Practise to 11:30–12:00 without reading tables aloud.
