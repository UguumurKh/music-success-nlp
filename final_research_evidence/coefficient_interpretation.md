# Coefficient interpretation

Unweighted L2 C=1 logistic regression. Numerical columns are median-imputed and standardized using only each training fold. StandardScaler uses population SD (ddof=0). Coefficients multiply log odds; OR=exp(beta). Hold all other columns fixed. These are regularized conditional predictive associations, not causal effects. Correlated inputs and model specification affect signs and magnitude.

## Compact table: combined model

| Predictor | Mean beta | Median beta | Fold range | Geometric mean OR | Positive / negative folds | Interpretation |
| --- | ---: | ---: | --- | ---: | --- | --- |
| p2_log_word_count | 0.4922 | 0.4865 | 0.4534 to 0.5435 | 1.636 | 5 / 0 | More words, measured on the log scale, have a positive conditional association; not an effect of adding lyrics. |
| p2_line_repetition | 0.2757 | 0.2763 | 0.2546 to 0.2995 | 1.318 | 5 / 0 | Higher recurring-line fraction has a positive conditional association; line layout and retained choruses affect measurement. |
| danceability_median | 0.2876 | 0.3021 | 0.2496 to 0.3097 | 1.333 | 5 / 0 | Higher danceability is positively associated with predicted Top-10 odds conditional on the other inputs. |
| energy_median | -0.2575 | -0.2621 | -0.3216 to -0.1934 | 0.773 | 0 / 5 | Higher energy has a negative conditional association after accounting for correlated loudness and other inputs. |
| loudness_median | 0.1757 | 0.1776 | 0.1195 to 0.2255 | 1.192 | 5 / 0 | Higher loudness is positively associated conditional on energy and the remaining inputs. |
| duration_ms_median | 0.0556 | 0.0612 | 0.0225 to 0.0947 | 1.057 | 5 / 0 | The duration association is much smaller after adding lyric information; this is not evidence of mediation. |
| p2_sentiment | 0.0032 | 0.0054 | -0.0104 to 0.0152 | 1.003 | 3 / 2 | Near-zero average coefficient with mixed signs; no stable directional sentiment interpretation. |
| cumulative_mean_sd | 0.0130 | 0.0130 | -0.0029 to 0.0294 | 1.013 | 4 / 1 | Tiny coefficient and a sign reversal across folds; do not describe emotional variability as a strong predictor. |

## Actual fold-1 examples

- `p2_log_word_count`: training mean 5.943880, SD 0.415791; beta 0.486505, OR 1.626621. A one-SD increase multiplies model odds by 1.627, holding other inputs fixed.
- `p2_line_repetition`: training mean 0.329328, SD 0.142290; beta 0.264462, OR 1.302731. A one-SD increase multiplies model odds by 1.303, holding other inputs fixed.
- `danceability_median`: training mean 0.629638, SD 0.146376; beta 0.302108, OR 1.352707. A one-SD increase multiplies model odds by 1.353, holding other inputs fixed.
- `energy_median`: training mean 0.677516, SD 0.172373; beta -0.248102, OR 0.780280. A one-SD increase multiplies model odds by 0.780, holding other inputs fixed.

For log length the increase is in log(1+count): one SD is about .415–.425 log units across folds, so (1+count) is multiplied by about 1.51–1.53. Recurring-line fraction SD is about .141–.143, or 14.1–14.3 percentage points. Neither means one additional word or one additional repeated line.

Odds are p/(1-p), not probability. For OR r, a starting model probability p becomes r*p/(1-p+r*p). Illustratively p=.15 and r=1.636 gives .224; this is not a measured probability change or a treatment effect.

All three configurations, all comparable numerical predictors and median/min/max/sign summaries are in coefficient_summary.csv. coefficient_by_fold.csv also retains each fold-specific NMF coefficient, but NMF axes are not aligned and are excluded from cross-fold summaries and the plot. OR ranges and coefficient ranges describe fold variation, not confidence intervals. exp(mean beta) is the geometric mean of fold ORs, not an arithmetic mean or a pooled fitted effect.

Length/repetition signs agree with the historical ablation and permutation evidence. Sentiment and cumulative SD coefficients agree with their near-zero full-model permutation drops. Duration beta falls from .2454 in audio-only to .0556 in combined; speechiness changes from -.0127 to +.0591. Energy/loudness rho=.7077 and speechiness/log-length rho=.6030 illustrate correlated predictors. A coefficient, retrained removal and held-out permutation answer different questions; do not rank their magnitudes interchangeably.
