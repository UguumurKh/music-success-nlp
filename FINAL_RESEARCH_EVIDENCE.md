# Final research evidence: Do lyrics matter for music success?

Consolidated 5 December 2026 for a 15-minute presentation and a research note of at most six main pages. Deadline: 7 December 2026, 23:00 Europe/Budapest. This is an evidence record, not the final paper or slide deck. Paths below are relative to `D:/Projects/music-success-nlp/` unless absolute. The portable evidence package contains the selected tables and figures, with their original paths in `asset_manifest.csv`.

## Research question, hypotheses and literature provenance

**Final question:** Do lyric-derived features improve prediction of Billboard Top-10 status beyond audio characteristics among matched Billboard-charting records? Success is observed peak rank at most 10, not sales, artistic quality, Grammy recognition or success among all released music.

The supplied `C:/Users/User/Downloads/literature_review.pdf` (three pages, “Literature Review and First-Version Research Question”) establishes the original broader question on page 2: how lyrical themes and style explain Billboard performance and Grammy recognition after accounting for audio and artist establishment. It explicitly anticipated narrowing the scope. It proposed artist-history controls, two outcome pipelines and possible emotion, readability, rhyme, LDA/BERTopic features. These were **proposals**, not completed analyses. The final project narrowed to observed Billboard Top-10 status with audio and the documented lyric features, without artist-prominence controls. The exact date of this PDF is not established by its text; do not identify it as the 18 October submission solely from the later notes.

The supplied review does **not** enumerate H1–H3. A locally recovered 20 October presenter guide (`C:/Users/User/Downloads/NLP_Music_Success_Detailed_Presenter_Guide.docx`, section “Slide 2”) documents H1: audio alone helps classify Top-10 songs; H2: lyrics alone helps; H3: combined input outperforms audio alone on held-out data. Attribute these operational hypotheses to that later guide, not to the literature review. The guide used “PR-AUC”; the implemented metric is average precision (AP), not trapezoidal area. Do not silently substitute their definitions.

### Semester literature recovered from the supplied review

The following bibliographic entries are transcribed from page 3 of `literature_review.pdf`; the relevance summaries reflect pages 1–2. The original papers were not independently checked in this local-only consolidation. In particular, do not treat the review's quoted accuracies, explicit-content percentages or claims about all streaming recommenders as newly verified facts. Their tasks, outcomes, features and metrics differ from this project's AP comparison.

| Reference as supplied | Role in the research design | Boundary for final interpretation |
| --- | --- | --- |
| Fell, M., & Sporleder, C. (2014). *Lyrics-based analysis and classification of music*. In J. Tsujii & J. Hajic (Eds.), Proceedings of COLING 2014, the 25th International Conference on Computational Linguistics: Technical Papers, pp. 620–631. Dublin City University and Association for Computational Linguistics. https://aclanthology.org/C14-1059/ | The review describes lexical, stylistic and structural lyric features for genre, ratings and era classification. Motivates testing non-topic lyric measures. | These are not this project's Billboard Top-10 target or causal effects. |
| Interiano, M., Kazemi, K., Wang, L., Yang, J., Yu, Z., & Komarova, N. L. (2018). *Musical trends and predictability of success in contemporary songs in and out of the top charts*. Royal Society Open Science, 5(5), 171274. https://doi.org/10.1098/rsos.171274 | The review describes acoustic prediction and a prior-hit/superstar variable, motivating an audio baseline and attention to artist context. | Artist establishment was proposed but not controlled in the completed project. |
| Zhao, M., Harvey, M., Cameron, D., Hopfgartner, F., & Gillet, V. J. (2023). *An analysis of classification approaches for hit song prediction using engineered metadata features with lyrics and audio features*. arXiv:2301.13507. https://arxiv.org/abs/2301.13507 | The review describes combining audio, lyric topics and chart-history metadata; motivates incremental feature-set comparisons. | Joint gains with metadata do not isolate lyrics. This project excludes chart history from predictors; accuracy is not comparable to AP. |
| Chandra, R., Suresh, Y., Sinha, D. R., & Jindal, S. (2025). *Language models for longitudinal analysis of abusive content in Billboard Music Charts*. arXiv:2510.06266. https://arxiv.org/abs/2510.06266 | The review describes longitudinal abusive-language analysis and Billboard/lyrics/audio enrichment. | This is contextual motivation, not hit prediction. This project did not fine-tune BERT/RoBERTa or reproduce explicitness trends. |

The review's claim that none of these papers addresses the proposed Grammy comparison is its own literature synthesis, not an exhaustive novelty finding established here. Its suggested Kaggle/Genius/Spotify sources do not identify the download URLs or licenses of our actual three supplied CSVs.

An additional implemented-method reference is Hutto, C. J., & Gilbert, E. (2014), *VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text*, ICWSM. Source: `reports/preprocessing_ii_20261115/02_methods_and_reproduction.md`, which records consultation of the authors' documentation on 15 November. Word-weighted line aggregation and cumulative SD are project adaptations, not validated song-emotion measures claimed by that paper. Historical methods also cite sklearn TruncatedSVD, LogisticRegression and XGBoost parameter documentation; these are software references.

## Data, coverage and selection

Raw filenames: `data/raw/hot100.csv` (weekly Billboard chart observations), `data/raw/songs_with_attributes_and_lyrics.csv` (Spotify-associated track metadata, audio and lyrics; 955,320 track IDs), and `data/raw/grammies_v4.csv` (award nominations). Exact dataset download URLs, release versions and redistribution grants are not documented in the inspected repository. The Spotify audio documentation URL in `reports/raw_profile.md` describes fields; it is not the download URL or license for the supplied CSV. Raw hashes and profiles are in `reports/raw_profile.json`; no raw data were changed.

The source Billboard cohort contains 11,008 song–artist records first charting during 2000–2024. Conservative title/artist matching accepted 5,886 exact and 753 additional safe Tier-1 records, totaling 6,639 (60.31%); 4,369 remained unmatched. Normalization collisions and ambiguous versions were quarantined, not automatically accepted. Top-10 matching coverage was 1,000/1,433 = 69.78%, versus 5,639/9,575 = 58.89% otherwise: an outcome-related selection risk. Accepted candidate sets can include several track IDs; outcome-blind lyric consistency groups choose a representative and numeric audio fields use candidate medians. Sources: `reports/match_policy_audit.md`, `reports/song_input_consolidation.md`, `src/05_apply_match_policy.py`, `src/07_consolidate_song_inputs.py`.

Date restriction uses **first_chart_date**, not release year: 6,546 of 6,639 records fall in 2000–2022, excluding 93 from 2023–2024. Observed master bounds are 2000-01-05 to 2022-12-28. The 6,546-row master has 993 Top-10 records and 2,253 normalized artist-credit strings. Frozen automated `lyric_language == 'en'` eligibility retains 6,385 records, 984 positives and 5,401 negatives; 161 remain in the master outside modelling. No exclusion near the rank-10 cutoff, confidence-based restriction, new language threshold or new match was introduced. The ten selected numeric audio variables have no missing cells; earlier statements about missing audio included unused categorical key/mode ties. Sources: `reports/analysis_sample_2000_2022.md`, `reports/preprocessing_ii_20261115/01_preprocessing_summary.md`.

Target `top10 == (peak_rank <= 10)` reflects all available chart history, without a common follow-up duration. One observation remains the existing Billboard song–artist record, keyed by `billboard_source_row`; it is not a deduplicated composition or unique individual performer. Source and title identities are not predictors. Five frozen folds contain 1,273/1,289/1,280/1,272/1,271 records and 195/203/198/194/194 positives. Pooled prevalence is 0.154111; mean-fold dummy AP is 0.154101. These use different denominators.

Grouping connects complete normalized artist credits, equal nonblank source-text hashes, existing duplicate links and one documented shared-text/cover pair. Groups are constructed before language screening; revised-text checking added zero links and did not repartition. There are 2,159 eligible groups (min/median/max sizes 1/1/134). Individual performers can still cross folds through solo/collaborative credits. This is neither perfectly artist-disjoint nor future-year evaluation. Sources: `src/12_topics_and_top10_prediction.py::make_groups`, `src/14_preprocessing_ii_analysis.py::partition`, `data/processed/preprocessing_ii_20261115_v2/fold_assignments.csv`.

## Preprocessing and exact predictor definitions

Historical cleaning preserves source versions, normalizes Unicode/whitespace and removes supported standalone section labels and music-note-only lines. Stage 11 shortened one supported duplicate full text. Preprocessing II conservatively normalized substantial exactly tiled whole texts: 947 newly normalized, one prior correction preserved, seven retained by policy, 5,591 unchanged; all 955 historical flags reconcile. The smallest retained unit requires 12 nonblank lines, 100 whitespace tokens and six distinct normalized lines. This is an operational rule, not evidence that every flagged repetition was an extraction error. Internal choruses and vocal syllables remain. A narrow encoding repair and one-letter-prefix contraction handling were added historically; no new cleaning occurred now. Source: `reports/preprocessing_ii_20261115/01_preprocessing_summary.md`.

The **ten audio predictors**, in order, are `danceability_median`, `energy_median`, `loudness_median`, `speechiness_median`, `acousticness_median`, `instrumentalness_median`, `liveness_median`, `valence_median`, `tempo_median`, `duration_ms_median`. Tempo is BPM, duration milliseconds, loudness dB; remaining fields retain source numeric scales. Audio valence and lyric sentiment measure different constructs.

The **14 lyric predictors** comprise four common numerical axes and ten training-fold NMF scores:

| Field | Exact definition |
| --- | --- |
| `p2_log_word_count` | Natural log of 1 + whitespace-delimited token count on revised text; includes punctuation-only tokens. |
| `p2_line_repetition` | (Nonblank lines − distinct normalized nonblank lines) / nonblank lines. Casefold and collapse whitespace; retain punctuation. |
| `p2_sentiment` | VADER 3.3.2 compound score on every nonblank natural line, averaged with line whitespace word counts as weights. Preserve punctuation/negation; normalize apostrophe variants. |
| `cumulative_mean_sd` | Population SD (`ddof=0`) of successive cumulative word-weighted sentiment means, with equal weight for each line endpoint. Final cumulative mean equals the existing sentiment feature. |
| Ten NMF scores | Nonnegative component activations of fold-fitted unigram TF-IDF; numbers identify different axes in different folds. Not topic probabilities. |

No lexical-diversity feature, emotion-category model, LDA, BERT, embeddings, artist controls or raw TF-IDF classifier was fitted in this final comparison. TF-IDF feeds NMF/SVD/PCA; those are not direct word-level LR models. Sources: `src/music_success_nlp/preprocessing_ii.py`, `src/music_success_nlp/cumulative_sentiment.py`, `reports/analysis_2_20261128/methods.md`. Full field types, roles and missingness appear in `final_research_evidence/data_dictionary.csv`.

TF-IDF: apostrophe-aware lowercase word unigrams; min_df=5, max_df=.95, no feature cap; fixed sklearn English stopwords except the saved negators; linear counts, smooth IDF, L2 row normalization, no lemmatization. NMF: ten components, NNDSVDa, coordinate descent/Frobenius loss, seed 42, tolerance 1e-4, max_iter=500 with a convergence-only retry at 1,000, no added factor penalty. LR: training-only median imputation, StandardScaler, L2 C=1, no class weighting, lbfgs, tolerance 1e-4, max_iter=2,000 with convergence-only 4,000 retry, seed 42. Every vocabulary, IDF, factorization, imputer and scaler is training-only. Final work reuses saved fold representations and reconstructs training NMF W using `fit_transform`, verifying H against saved components at 1e-12; `transform(training)` is not interchangeable with that W. Sources: `src/22_final_consolidation.py`, historical methods and configuration JSON.

## Final restored baselines

Equal-fold means; counts exclude intercepts. All six share exact IDs, outcomes and folds. Dummy is training prevalence. New execution is limited to five all-lyrics fits; five audio fits were reconstructed for coefficients and reproduce historical probabilities to 1e-12. Full coefficients were recovered. No XGBoost experiment was rerun.

| Model | Predictors | AP | ROC-AUC | Provenance |
| --- | ---: | ---: | ---: | --- |
| Dummy | 0 | 0.154101 | 0.500000 | Historical predictions reused |
| Audio only | 10 | 0.233365 | 0.628082 | Historical predictions reused |
| Simple lyrics only | 3 | 0.249528 | 0.647030 | Historical predictions reused; different specification |
| NMF only | 10 | 0.188440 | 0.549183 | Historical predictions reused; different specification |
| All lyrics only | 14 | 0.271082 | 0.664414 | Newly fitted missing configuration |
| Audio + all lyrics | 24 | 0.287331 | 0.681300 | Historical predictions reused |

Combined minus audio: AP +0.053966, ROC-AUC +0.053218. Combined minus all lyrics: +0.016249, +0.016886. All lyrics minus audio: +0.037717, +0.036332. All three comparisons are positive in all five saved folds; this is descriptive consistency, not a significance test. Sources: `reports/final_results_20261205/tables/baseline_folds.csv`, `incremental_folds.csv`; final six-model outputs in `final_research_evidence/baseline_comparison.csv` and `baseline_by_fold.csv`; historical three-feature/NMF scores in `reports/preprocessing_ii_pca_20261115/model_means.csv` and `data/processed/preprocessing_ii_20261115_v2/predictions.csv`.

The earlier Stage 12 “Topics” model used ten NMF scores under the old tokenizer/text specification (AP about .1891, combined about .2527). It is separately labelled in `historical_stage12.csv`; it is not the new 14-lyric model. Preprocessing II's “Simple lyrics” has three features; Analysis 1's 14-predictor model has ten audio + four numeric lyric features (AP .263793), not all-lyrics-only. Do not merge these labels.

## Coefficients and interpretation

For fold f, `z = (imputed x − training mean_f) / training SD_f`, using population variance (`ddof=0`). A coefficient beta changes log odds per one **training-fold SD** of that transformed predictor, holding all other model inputs fixed. OR=exp(beta). For log length, this is one SD of log(1+count), not one word. Fold-specific means/scales, coefficients, raw-unit slopes and ORs are in `coefficient_by_fold.csv`; common-axis mean/median/min/max/sign counts are in `coefficient_summary.csv`. Mean-coefficient OR is exp(mean beta), the geometric mean of fold ORs, not an arithmetic mean or a separately fitted pooled model. The same numerical scales were verified between configurations within each fold.

| Selected predictor | Audio beta / OR | Lyrics beta / OR | Combined beta / OR | Combined sign |
| --- | ---: | ---: | ---: | --- |
| Log(1+word count) | — | .6362 / 1.889 | .4922 / 1.636 | Positive 5/5 |
| Recurring-line fraction | — | .2828 / 1.327 | .2757 / 1.318 | Positive 5/5 |
| Danceability | .3178 / 1.374 | — | .2876 / 1.333 | Positive 5/5 |
| Energy | −.2188 / .804 | — | −.2575 / .773 | Negative 5/5 |
| Loudness | .2368 / 1.267 | — | .1757 / 1.192 | Positive 5/5 |
| Duration | .2454 / 1.278 | — | .0556 / 1.057 | Positive 5/5 |
| Mean lyric sentiment | — | .0021 / 1.002 | .0032 / 1.003 | Positive 3/5 |
| Cumulative sentiment SD | — | .0141 / 1.014 | .0130 / 1.013 | Positive 4/5 |

The combined length association corresponds descriptively to about 64% higher odds per training SD, repetition 32% higher, danceability 33% higher, and energy 23% lower, conditional on the other predictors. They do not imply those percentage-point changes in probability. For any actual fold OR r and starting model probability p, the changed probability is `r*p/(1-p+r*p)`. An illustrative p=.15 and r=1.636 gives about .224, not .786; this is arithmetic illustration, not observed intervention evidence. Detailed actual-fold examples are in `coefficient_interpretation.md`.

Duration attenuates from .2454 to .0556 with lyrics included; speechiness changes from −.0127 to +.0591. These show specification dependence, not causal mediation. Coefficients are regularized conditional predictive associations; correlated inputs can share, mask or reverse associations. Energy/loudness Spearman rho=.707670 and speechiness/log-length rho=.602971 make unconditional “energy is bad” or “speechiness is good” claims particularly inappropriate. No p-values, confidence intervals or significance claims are supplied. Coefficient plot ranges are observed fold variation. NMF coefficients remain labelled per fold and are never averaged by index. No extra full-data classifier was needed or fitted.

## Earlier representation, sentiment and importance results

All Preprocessing II representation results below use revised text and the same five folds. SVD is uncentered randomized TruncatedSVD; PCA is truly centered on training TF-IDF column means using sparse ARPACK (ten components, seed 42, whiten=False). Word columns are not standardized for PCA; final classifier inputs are scaled. Equal component counts do not equalize whole-pipeline capacity.

| Representation | Lyrics-only AP / ROC-AUC | Audio + representation AP / ROC-AUC |
| --- | ---: | ---: |
| NMF, 10 | .188440 / .549183 | .253970 / .649168 |
| SVD, 10 | .192060 / .564601 | .252555 / .651460 |
| Centered PCA, 10 | .194723 / .573727 | .254464 / .652534 |

PCA's small lead is descriptive. Audio + simple lyrics AP=.263675; audio + simple lyrics + NMF AP=.287041, ROC-AUC=.681415 (23 predictors). Sources: `reports/preprocessing_ii_pca_20261115/model_means.csv`, `04_analysis_update.md`, `pca_explained_variance.csv`; reuse `model_ap.png`.

Sentiment means were verified equal to terminal cumulative means within 1e-12 for all scored records; all 6,546 scored successfully. Adding cumulative SD increases mean AP by .000117 without NMF and .000290 with NMF, while mean ROC-AUC changes by −.000263 and −.000115. Full pooled AP slightly decreases (.280365 to .280251) despite the tiny fold-mean increase. Cumulative SD medians overlap: .060236 for Top-10 versus .063756 otherwise. It measures dispersion of cumulative averages, not direct line-to-line emotional volatility. Sources: `reports/analysis_1_20261121/report.md`, `tables/paired_means.csv`, `tables/cumulative_distribution.csv`.

Retrained removal from the 13-predictor audio + simple-lyrics model lowers mean AP by .013614 for repetition (5/5 folds), .010444 for length (4/5), and .002912 for sentiment (4/5). Frozen 24-predictor held-out permutation drops are .06938 length, .06205 joint ten-column NMF, .02927 repetition and .02813 danceability; sentiment .000006 and cumulative SD .000149 are tiny. Twenty permutations per fold were used. This agrees with large consistent length/repetition coefficients and near-zero sentiment coefficients. Ablation and permutation measure different models and interventions: sentiment can contribute slightly when refitting a smaller model but be redundant in the larger fixed model. A small coefficient is not automatically useless, nor is a large one causal importance. Sources: `reports/analysis_1_20261121/tables/permutation_summary.csv`, `paired_means.csv`, `correlation_pairs.csv`.

The saved **descriptive all-data NMF** supports provisional lexical labels, independently of predictive fold axes. Component 2 emphasizes oh/whoa; 8 love/heart/need; 1 broad conversational language; 3 explicit status vocabulary. Several axes are dominated by vocal syllables. Representative records were reviewed historically but are not included in the public evidence package. Top words and limitations are reused in `selected_results/nmf_component_interpretation.csv`; no topic-level coefficient or “love causes success” claim follows. Source: `reports/analysis_1_20261121/component_interpretation.md` and `tables/component_interpretation.csv`.

## Analysis 2: nonlinearity, weighting and decision rules

The supplied `C:/Users/User/Downloads/Analysis_2_Presentation.pptx` has 16 slides and displays **1 December 2026** as its presentation date. This is separate from the 28 November analytical execution date and earlier planned dates in historical reports. Slides 3, 7–8, 10 and 12 agree with the saved sample, feature sets, AP, threshold and fixed-budget values. All six embedded result images match the historical Analysis 2 PNGs byte-for-byte. Slides 4–6 and 9 explicitly contain toy examples; their invented song counts, tree rules and scores are teaching illustrations, not analytical observations. The deck was inspected for content and image identity, not edited or subjected to a new layout review. Its SHA-256 is `4cefcdf1b5d3670f786dfa9b6241eb9d1f91b7c90e855cce4094bcac8a6c1905`.

Historical full-model equal-fold AP / ROC-AUC: LR .287331/.681300; weighted LR .282921/.681548; XGBoost .297460/.681049; weighted XGBoost .299968/.682769. Fixed XGBoost settings, no hyperparameter search or early stopping: 200 trees, depth 3, learning rate .05, subsample/column sample .8, min_child_weight=1, lambda=1, alpha=0, hist, seed 42. Weighted LR uses balanced weights; weighted XGBoost uses training negative/positive ratio. All four gain AP with lyrics relative to audio. C minus B jointly adds cumulative SD and NMF, not NMF alone.

At threshold .5, full LR finds 11/984 positives with 10 false positives (precision .523810, recall .011179); weighted LR finds 619 with 1,985 false positives (.237711/.629065). Standard XGBoost finds 23 with 26 false positives; weighted XGBoost 543 with 1,598. Weighting changes decisions much more than ranking, and weighted scores are not automatically calibrated. Thresholds .10/.15/.20/.30/.40/.50 were described, not optimized. At the prespecified 15% fold-wise review budget (ceil, numeric ID tie-break), all select 959 records; true positives are LR 315, weighted LR 316, XGBoost 309, weighted XGBoost 310. Higher AP does not imply dominance at every review budget. Sources: `reports/analysis_2_20261128/report.md`, `tables/model_comparison.csv`, `threshold_comparison.csv`, `fixed_budget_comparison.csv`; all reused unchanged.

## Grammy scope, answers and limits

Grammy Song of the Year nominations were linked and consolidated as descriptive fields: 105 nominees and 19 winners in the 6,546-row date-restricted master. They were **not** final predictive targets or model inputs. A false linked nomination field means no accepted link, not proof of no nomination. No Grammy prediction, chart-longevity model, winner model, rank-gap study or temporal holdout was completed. Sources: `reports/modelling_base_summary.md`, `reports/analysis_sample_2000_2022.md`.

For the secondary documented H1/H2/H3 formulation, audio and lyrics each exceed dummy AP, and combined exceeds audio in every saved fold. Thus evidence supports their predictive direction descriptively within this sample. It does not provide confirmatory hypothesis testing. Lyric-derived information adds to audio; structural/lexical features carry more observed signal than these sentiment measurements. The combined model also improves over all lyrics alone.

Limits: selected matched charting records, unequal match coverage, automated language errors/code-switching, transcription and version ambiguity, line-boundary sensitivity, lexicon validity, complete-credit rather than individual-artist separation, variable outcome follow-up, unobserved promotion/artist context, correlated predictors and L2 shrinkage, and repeatedly reused development folds. Five overlapping training folds are not five independent experiments. No causal, universal-population or untouched-test generalization claim is supported.

## Final execution and handover

Local and remote master were verified at `44340ad1dac890cc8fee87e07c3ef7b4842c6286`; Analysis 2 commit `7e69d32` is merged. Work is on `final-project-consolidation`; no commit, push or merge was performed. Existing untracked work was preserved.

New execution: `src/22_final_consolidation.py`; private run `data/processed/final_project_20261205_v1/`. Historical v2, PCA v3, Analysis 1 and Analysis 2 trees were hash-checked unchanged. Final console printing failed after saving successful results due to Windows encoding; only that print was corrected. `executed_22_final_consolidation.py` preserves the executed bytes and the original manifest hash. No fit was rerun to repair printing. Packaging and independent saved-data verification are in `src/24_package_final_evidence.py`.

Evidence ZIP: `data/processed/final_delivery_20261205/FINAL_RESEARCH_EVIDENCE.zip`; readable folder `final_research_evidence/`. Academic code package and restricted database candidate are separate under `data/processed/final_delivery_20261205/`. See `SUBMISSION_INVENTORY.md` for exact contents, permissions gaps and reproduction. The evidence ZIP excludes full lyrics, record-level IDs/predictions, fitted objects, credentials and personal guides. The database is prepared locally but **not cleared for redistribution**. The supplied literature review and Analysis 2 deck are now reconciled above. Original-paper verification and actual dataset download/license details remain documentary limits, not reasons to rerun analysis.
