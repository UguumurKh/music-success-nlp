# Fixed analytical settings

analytical_settings.json is the historical exact Preprocessing II configuration, including the stopword list and regex. It predates cumulative SD; that fourth numerical lyric feature is defined in data_dictionary.csv. Final model columns: ten audio + four numeric lyric + ten fold-specific NMF. No outcome, rank, artist, ID, date or quality flag enters a model.

Five saved grouped folds, 6,385 records, 984 positives. No search. TF-IDF vocabulary/IDF and ten-component NMF fit only on training rows. NMF training W uses fit_transform. LR: training-only median imputation, StandardScaler (population variance), unweighted pure L2, C=1, lbfgs, tolerance 1e-4, random_state=42, max_iter=2000 (4000 only for convergence). Training/test NMF convergence-only retries are inherited unchanged. Equal-fold AP and ROC-AUC are primary summaries; pooled results elsewhere are explicitly labelled. Coefficient OR is exp(beta) per training SD; NMF axes are not averaged. No full-data regression was fitted.

Final work: five missing all-lyrics LR fits, five audio reconstructions solely for coefficients, five recovered combined fits; historical Dummy/audio/combined and simple/NMF predictions reused. XGBoost/weighting/threshold results are historical and unchanged. Pin Python 3.12.14 and requirements-analysis2.txt for reproduction.
