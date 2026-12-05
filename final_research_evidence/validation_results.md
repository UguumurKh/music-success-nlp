# Validation results

All 30 fold AP/ROC-AUC pairs (six configurations) independently recalculated with tie-aware cumulative precision and rank-sum AUC, matching sklearn at 1e-12. Same 6,385 ordered IDs, 984 targets, five saved folds and 2,159 nonoverlapping groups. Original v2/PCA/Analysis 1/Analysis 2 trees and final run outputs verified by SHA-256; no historical file changed.

Training vocabulary/IDF independently reproduced; reconstructed training NMF H matches saved H at 1e-12. Saved full and reconstructed audio probabilities match historical values at 1e-12. Training medians, means and population variances verified. All 240 fold coefficients and scales match saved fitted models; 140 common-numeric rows summarized with mean, median, range and signs. NMF excluded from cross-fold summaries. OR and raw-unit slope arithmetic checked independently.

All 145 pre-existing tests passed. Four new focused tests passed (149 total). The packaged code also passed database/fold validation without fitting. Final archive and actual eligible date checks passed; see final_checks.json. Both new figures visually inspected. Copied historical figures/tables are byte-identical to their source; source hashes are in asset_manifest.csv. This is numerical/structural verification, not a fresh manual source-lyrics audit.

The fit run completed its calculations and saved manifests before a Windows console Unicode-print error. Executed source bytes are preserved; the final source changes only the print to CSV. No fit was repeated. Compact academic input validation is run from the packaged code; full optional refitting is intentionally not repeated. The evidence ZIP and code ZIP exclude restricted records, lyrics and models; restricted inputs remain separately labelled locally.
