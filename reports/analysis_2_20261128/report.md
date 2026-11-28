# Analysis 2: nonlinear classification and class imbalance

Pre-final analysis for 30 November 2026, 08:00 Europe/Budapest. Executed 28 November 2026.

## Research question and historical findings

Do lyric-derived features improve prediction of Billboard Top-10 status beyond audio characteristics among our matched Billboard-charting records?

Analysis 1, presented on 24 November, reported LR mean AP of 0.233365 (audio), 0.263675 (audio + simple lyrics), and 0.287331 (full 24). The 23-predictor configuration had AP 0.287041 and ROC-AUC 0.681415; the 14-predictor configuration had AP 0.263793 and ROC-AUC 0.663594. These are historical reference values, now verified against saved evidence, not newly trained standard LR results. Both historical full configurations found 11/984 positives at threshold .5. Analysis 1 found little incremental contribution from cumulative SD and greater reliance on length/repetition than the tested sentiment features. No additional verified preprocessing correction was identified.

## Feedback and what is new

The professors requested nonlinear classifiers and a response to class imbalance. Analysis 2 adds standard and weighted XGBoost, balanced LR, a threshold description promised in Analysis 1, and a fixed 15% ranking budget. The experiment contains four classifiers by three feature sets, 12 configurations in total, with 45 new fits and 15 reused fold/configuration predictions. No resampling, other classifier families, new cleaning or large parameter search was introduced.

## Experimental design, XGBoost, weighting and safeguards

There are 6,385 eligible records, 984 positives and 5,401 negatives, with 2,159 existing groups and five unchanged saved folds. Pooled prevalence is 0.154111; mean-fold dummy AP is 0.154101. These have different denominators and should not be conflated. Historical dummy predictions were verified and rescored.

A has the original ten audio predictors. B adds log word count, recurring-line fraction and word-weighted mean VADER sentiment. C adds cumulative_mean_sd and ten fold-specific NMF columns, totaling 24 predictors. **C minus B is the joint addition of cumulative SD and NMF.** No new sentiment features were constructed.

Standard LR reuses verified historical predictions for A, B and C. Weighted LR retains L2, C=1, lbfgs, max_iter=2000 and random_state=42, changing only class_weight to balanced. Both retain median imputation and StandardScaler. XGBoost uses training-fold median imputation without scaling. Every learner sees the same raw numeric and fold-specific text representations.

The saved TF-IDF vocabulary and IDF are reused. Because saved NMF objects contain components but not the original training W matrix, the historical training-only NMF fit is reconstructed and its components checked against the saved model to 1e-12 tolerance. Test text uses the saved fold transform, and saved full-LR predictions are reproduced to 1e-12. Learned vocabulary, IDF and NMF components remain unchanged during held-out transformation. The all-data descriptive NMF is never a predictive input.

XGBoost 3.4.1 uses objective=binary:logistic, 200 trees, depth=3, learning_rate=.05, subsample=.8, colsample_bytree=.8, min_child_weight=1, reg_lambda=1, reg_alpha=0, tree_method=hist, eval_metric=logloss, random_state=42 and four CPU threads. Standard scale_pos_weight=1; weighted scale_pos_weight=n_negative/n_positive in that training fold. These are prespecified starting settings, with no search, early stopping or held-out tuning.

Balanced LR assigns w0=n/(2*n0) and w1=n/(2*n1). XGBoost assigns relative weights 1 and n0/n1. Both have the same within-fold positive/negative ratio (5.4722–5.5250), but different absolute normalization and different objectives/regularization. They need not yield equivalent fits.

AP is primary and ROC-AUC secondary. Precision, recall, F1, balanced accuracy and accuracy use p>=0.5 in the primary comparison. Precision and F1 are defined as zero when there are no predicted positives (zero_division=0). Equal-fold means give each fold equal weight; pooled metrics combine all out-of-fold records. Each record has exactly one held-out prediction per configuration. Counts are pooled separately from fold means.

The four full models are described at thresholds .10, .15, .20, .30, .40 and .50 without selecting an optimum. A supplementary fixed budget takes ceil(.15*n_fold) records per held-out fold, ordered by descending score then ascending numeric record ID. It selects 959 records overall, slightly above 15% due to rounding, and was not chosen using outcomes.

## Actual results

All values below are observed. AP and ROC-AUC are equal-fold means.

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

Full-model operating results below are pooled at threshold .5.

| model | pooled_precision | pooled_recall | pooled_TP | pooled_FP | pooled_predicted_positive |
| --- | --- | --- | --- | --- | --- |
| LR | 0.523810 | 0.011179 | 11 | 10 | 21 |
| Weighted LR | 0.237711 | 0.629065 | 619 | 1985 | 2604 |
| XGBoost | 0.469388 | 0.023374 | 23 | 26 | 49 |
| Weighted XGBoost | 0.253620 | 0.551829 | 543 | 1598 | 2141 |

**New observed results:** full standard XGBoost raises equal-fold mean AP from 0.287331 to 0.297460 (+0.010129) relative to historical LR, while mean ROC-AUC is nearly unchanged (0.681049 versus 0.681300). Full weighted XGBoost reaches AP 0.299968; weighted LR reaches 0.282921. XGBoost exceeds the corresponding LR mean AP for A, B and C under both weighting choices, but this does not establish a substantive nonlinear mechanism.

Weighting changes decisions much more than ranking. For full LR, pooled recall at 0.5 rises from 1.12% to 62.91%, while precision falls from 52.38% to 23.77% and false positives rise from 10 to 1,985. AP falls by 0.004409. For full XGBoost, recall rises from 2.34% to 55.18%, precision falls from 46.94% to 25.36%, and false positives rise from 26 to 1,598. AP rises by 0.002508. More detected positives alone is not evidence of better discrimination.

All four classifier configurations gain AP when lyrics are added. Full minus audio AP gains are 0.053966 (LR), 0.050273 (weighted LR), 0.060079 (XGBoost) and 0.060889 (weighted XGBoost). C minus B gains are 0.023655, 0.021955, 0.028380 and 0.030241 respectively; these combine NMF and cumulative SD.

At the fixed 15% budget, LR identifies 315 actual Top-10 records, weighted LR 316, XGBoost 309 and weighted XGBoost 310. Thus the higher XGBoost AP across the complete ranking does not translate into a better result at this particular budget. Differences of a few records are descriptive, not evidence of statistical superiority.

Lowering thresholds increases or preserves recall and the number of predicted positives and false positives. Precision need not be monotonic in general; the complete observed values are supplied. No threshold is recommended as an unbiased optimum.

Fixed-budget pooled results:

| model | precision | recall | TP | predicted_positive |
| --- | --- | --- | --- | --- |
| LR | 0.328467 | 0.320122 | 315 | 959 |
| Weighted LR | 0.329510 | 0.321138 | 316 | 959 |
| XGBoost | 0.322211 | 0.314024 | 309 | 959 |
| Weighted XGBoost | 0.323253 | 0.315041 | 310 | 959 |

Fold AP ranges (descriptive, not confidence intervals):

| model | ap_min | ap_max | ap_std |
| --- | --- | --- | --- |
| LR | 0.247797 | 0.339172 | 0.033301 |
| Weighted LR | 0.245851 | 0.332146 | 0.032131 |
| XGBoost | 0.270522 | 0.340489 | 0.027269 |
| Weighted XGBoost | 0.280984 | 0.322253 | 0.014709 |

## Answers to the four questions

1. **Can XGBoost improve ranking?** It gives higher observed mean AP than the corresponding LR in all three feature sets. The gain is modest; ROC-AUC and the 15% budget do not uniformly favor it.
2. **Can weighting improve detection?** Yes at threshold .5, with many more false positives and lower precision. Its AP effect differs by family.
3. **Do lyrics help across families?** Yes descriptively in all four classifier configurations. C versus B measures two additions jointly.
4. **What do thresholds change?** They change binary decisions, recall and false-positive burden without changing a model's ranking or AP. The tables describe trade-offs, not a selected optimal rule.

## Limitations

The sample contains matched English-language Billboard-charting records, not all released music. This is an observational predictive comparison, not a causal estimate of lyrics' effect on success. Complete-credit grouping can share individual performers across folds, so evaluation is not perfectly artist-disjoint. Repeated use of these development folds limits generalization claims. Five folds are not independent experiments; variation is descriptive and no significance tests were conducted. Fixed conservative XGBoost settings do not establish the best achievable performance. Weighted scores are not automatically calibrated probabilities; equal numerical thresholds need not represent equal operating conditions. Pooled ranking also compares scores from different fold models. Matching, outcomes, eligibility and cleaning were not changed.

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
