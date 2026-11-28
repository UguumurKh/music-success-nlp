# Method details

There are 6,385 eligible records, 984 positives and 5,401 negatives, with 2,159 existing groups and five unchanged saved folds. Pooled prevalence is 0.154111; mean-fold dummy AP is 0.154101. These have different denominators and should not be conflated. Historical dummy predictions were verified and rescored.

A has the original ten audio predictors. B adds log word count, recurring-line fraction and word-weighted mean VADER sentiment. C adds cumulative_mean_sd and ten fold-specific NMF columns, totaling 24 predictors. **C minus B is the joint addition of cumulative SD and NMF.** No new sentiment features were constructed.

Standard LR reuses verified historical predictions for A, B and C. Weighted LR retains L2, C=1, lbfgs, max_iter=2000 and random_state=42, changing only class_weight to balanced. Both retain median imputation and StandardScaler. XGBoost uses training-fold median imputation without scaling. Every learner sees the same raw numeric and fold-specific text representations.

The saved TF-IDF vocabulary and IDF are reused. Because saved NMF objects contain components but not the original training W matrix, the historical training-only NMF fit is reconstructed and its components checked against the saved model to 1e-12 tolerance. Test text uses the saved fold transform, and saved full-LR predictions are reproduced to 1e-12. Learned vocabulary, IDF and NMF components remain unchanged during held-out transformation. The all-data descriptive NMF is never a predictive input.

XGBoost 3.4.1 uses objective=binary:logistic, 200 trees, depth=3, learning_rate=.05, subsample=.8, colsample_bytree=.8, min_child_weight=1, reg_lambda=1, reg_alpha=0, tree_method=hist, eval_metric=logloss, random_state=42 and four CPU threads. Standard scale_pos_weight=1; weighted scale_pos_weight=n_negative/n_positive in that training fold. These are prespecified starting settings, with no search, early stopping or held-out tuning.

Balanced LR assigns w0=n/(2*n0) and w1=n/(2*n1). XGBoost assigns relative weights 1 and n0/n1. Both have the same within-fold positive/negative ratio (5.4722–5.5250), but different absolute normalization and different objectives/regularization. They need not yield equivalent fits.

AP is primary and ROC-AUC secondary. Precision, recall, F1, balanced accuracy and accuracy use p>=0.5 in the primary comparison. Precision and F1 are defined as zero when there are no predicted positives (zero_division=0). Equal-fold means give each fold equal weight; pooled metrics combine all out-of-fold records. Each record has exactly one held-out prediction per configuration. Counts are pooled separately from fold means.

The four full models are described at thresholds .10, .15, .20, .30, .40 and .50 without selecting an optimum. A supplementary fixed budget takes ceil(.15*n_fold) records per held-out fold, ordered by descending score then ascending numeric record ID. It selects 959 records overall, slightly above 15% due to rounding, and was not chosen using outcomes.

## Actual training-fold class weights

| fold | train_n | negatives | positives | lr_negative | lr_positive | xgb_negative | xgb_positive | relative_ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5112 | 4323 | 789 | 0.591256 | 3.239544 | 1.000000 | 5.479087 | 5.479087 |
| 2 | 5096 | 4315 | 781 | 0.590498 | 3.262484 | 1.000000 | 5.524968 | 5.524968 |
| 3 | 5105 | 4319 | 786 | 0.590993 | 3.247455 | 1.000000 | 5.494911 | 5.494911 |
| 4 | 5113 | 4323 | 790 | 0.591372 | 3.236076 | 1.000000 | 5.472152 | 5.472152 |
| 5 | 5114 | 4324 | 790 | 0.591351 | 3.236709 | 1.000000 | 5.473418 | 5.473418 |

## Predictor order

danceability_median, energy_median, loudness_median, speechiness_median, acousticness_median, instrumentalness_median, liveness_median, valence_median, tempo_median, duration_ms_median, p2_log_word_count, p2_line_repetition, p2_sentiment, cumulative_mean_sd, followed by ten fold-specific NMF scores.
