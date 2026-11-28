# Analysis 2 final handover

Documentation-only publication update: see [PUBLICATION_READINESS.md](PUBLICATION_READINESS.md)
for the revised final submission ZIP and exact staging list. That list excludes
the personal learning guide and supersedes the publication advice below.
The execution results and original ZIP verification recorded here remain historical evidence.

Status: **DONE**, with the scientific limitations below. Prepared 28 November 2026 for the 30 November, 08:00 Budapest deadline. No push, merge, course upload or messages to teammates were performed. Changes remain uncommitted for review.

## Implemented and changed since Analysis 1

Four classifiers by three feature configurations, using the unchanged 6,385 records, 984 positives, 2,159 groups and five saved folds. Standard logistic regression reuses verified historical A/B/C predictions. Balanced LR, standard XGBoost and weighted XGBoost contribute 45 new fits. Added six fixed-threshold comparisons, a fixed 15% per-fold ranking budget, 11 aggregate tables, six figures, a concise report, personal learning guide and nine-slide 12-minute outline. No PowerPoint was generated.

XGBoost 3.4.1 was added to the Python 3.12.14 environment without upgrading historical dependencies. requirements-analysis2.txt supplies the additive pinned specification; historical pyproject.toml and uv.lock remain unchanged. No sample, cleaning, matching, target or grouping changes were made.

## Exact verified results

AP and ROC-AUC below are equal-fold means; precision/recall are pooled at threshold .5 for full configuration C.

| Full classifier | Mean AP | Mean ROC-AUC | Precision | Recall | TP | FP | TN | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Historical LR, reused | 0.287331 | 0.681300 | 0.523810 | 0.011179 | 11 | 10 | 5391 | 973 |
| Weighted LR, new | 0.282921 | 0.681548 | 0.237711 | 0.629065 | 619 | 1985 | 3416 | 365 |
| XGBoost, new | 0.297460 | 0.681049 | 0.469388 | 0.023374 | 23 | 26 | 5375 | 961 |
| Weighted XGBoost, new | 0.299968 | 0.682769 | 0.253620 | 0.551829 | 543 | 1598 | 3803 | 441 |

Full minus audio mean AP: LR +0.053966, weighted LR +0.050273, XGBoost +0.060079, weighted XGBoost +0.060889. C-B jointly measures cumulative SD and NMF.

At the fixed budget, each model flags 959 records (ceiling of 15% in each fold). LR finds 315 positives, weighted LR 316, XGBoost 309, weighted XGBoost 310. Pooled prevalence is 0.1541111981; mean-fold dummy AP is 0.1541013656.

All 12 configurations and full-precision values are in [model_comparison.csv](tables/model_comparison.csv). The other tables include every required metric, threshold and comparison.

## Main conclusions

Lyrics improve observed ranking across both classifier families. XGBoost provides modest mean AP gains, but the fixed-budget result does not favor it. Weighting greatly increases recall at .5 by flagging many more records, with lower precision and more false positives. Weighting lowers full LR AP and slightly raises full XGBoost AP. These are descriptive predictive comparisons, not significance tests or evidence of causality.

## Files and locations

New source/dependency files, relative to repository root:

- `src/20_analysis_2.py`: commented execution, frozen-history checks, metrics and aggregates.
- `src/21_analysis_2_delivery.py`: saved-run audit, figures, documents and allowlisted packaging.
- `tests/test_analysis_2.py`: six focused automated tests.
- `requirements-analysis2.txt`: exact direct dependencies for the additive environment.

New public/report directory: `reports/analysis_2_20261128/`, containing:

- [report.md](report.md), [methods.md](methods.md), [reproduction.md](reproduction.md).
- [presentation_12_minutes.md](presentation_12_minutes.md), with timed notes and backup suggestions.
- [learning_guide.md](learning_guide.md), kept outside the formal ZIP.
- `tables/` with nine requested tables plus nonlinearity and dummy references.
- `figures/` with all six requested PNGs, visually inspected for readable labels and consistent scales.
- [validation_results.md](validation_results.md), `validation.json`, `run_manifest_public.json`, and this handover.

Completed private run: `D:/Projects/music-success-nlp/data/processed/analysis_2_20261128_v2/`. Contains predictions, fold assignments, fit logs, complete hash manifest, test logs and package verification. The new v1 directory is an aborted check attempt, not a competing result.

**Submission ZIP:** `D:/Projects/music-success-nlp/data/processed/analysis_2_20261128_v2/Analysis_2_submission.zip`.

ZIP SHA-256: `d68cd26ca2b566f17dece7b96afce092410b0191754924a4d9fbe73db308b23a`.

No pre-existing tracked project files were modified. The pre-existing `.analysis-1-worktree/` and preprocessing presentation PDF remain untouched.

## Verification outcomes

- All **145 repository unit tests passed**, including six new tests.
- All **23 tests included in the extracted ZIP passed**; extracted source compiled.
- Historical Analysis 1 saved-data verification passed. Its status write was redirected in memory, preserving the old verification file.
- Frozen v2/v3/Analysis 1 tree hashes matched before and after execution and again during delivery audit.
- IDs, outcomes, groups, folds and historical LR prediction values matched exactly.
- Each record has one held-out prediction in each of 12 configurations.
- Training-only IDF, NMF components, imputation medians, scaler counts, training class weights and no group overlap were checked.
- Reconstructed NMF components and saved full-model held-out predictions matched to 1e-12 tolerance.
- Saved XGBoost parameter dictionaries differ only in positive weighting, accounting for the identical NaN missing-value defaults.
- Every aggregate was regenerated from saved predictions and compared. Confusion identities were independently checked.
- ZIP inventory: 42 exact allowlisted members with SHA-256 verification. No lyrics, record-level data, predictions, vocabularies, fitted models, credentials, personal guide or caches are included.
- Six generated figures were visually inspected. No PowerPoint application inspection is claimed.

Full command outputs: private `tests.txt`, `archive_tests.txt`, `package_verification.json`. The generic gstack wrapper did not detect the repository's unittest suite, so the README-documented `python -m unittest discover -s tests -v` was used directly.

## Blockers and limitations

No unresolved execution blocker. Full training reproduction needs the private historical inputs; the public ZIP supports aggregate/code review only. Matched English-language charting records do not represent all released songs. Complete-credit groups can share performers, and repeated development-fold use limits generalization. No naive five-fold significance testing, calibration analysis or optimal-threshold selection was performed. Both members still need to rehearse and review before submission.

## Git state and recommended publication, after review

Branch: `analysis-2-nonlinear-imbalance`, based on `master` commit `841e51b0c660c087accaa8fbc190a551f3a1111e`. Remote tips were checked: master was unchanged and analysis-1-update remained at `7aa108a8c21aacba86ff0c1d6bd5226d0111b85d`. Those branches had identical tracked file trees. All new files are currently uncommitted.

After reviewing the outputs, run from the repository root:

```powershell
git fetch origin
git log --oneline --left-right origin/master...HEAD
# Use the exact allowlisted staging command in PUBLICATION_READINESS.md.
git diff --cached --stat
git diff --cached --check
git diff --cached --name-only
git commit -m "Complete Analysis 2 nonlinear and class-weighted comparisons"
git push -u origin analysis-2-nonlinear-imbalance
```

Review any newer teammate changes before publishing. Use an ordinary PR into master; do not force-push or merge automatically. Do not use `git add .`, which could include the pre-existing nested worktree or unrelated PDF. Keep the ZIP/private run outside Git and submit through the course channel only after review. Exclude the personal learning guide from staging, as specified in PUBLICATION_READINESS.md.

## Durable implementation notes

Saved sklearn NMF objects retain components but not the original fit_transform training W. Reconstruct W with the historical fit function and verify H, rather than assuming transform(training X) returns the original W. NMF transforms can update iteration metadata without changing learned components. XGBoost get_params includes missing=NaN, so naive dictionary value comparisons incorrectly report a difference even when both missing defaults are identical. Preserve historical verification JSON by redirecting its writer, never editing old evidence or checks.
