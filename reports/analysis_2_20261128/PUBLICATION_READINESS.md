# Analysis 2: documentation and publication readiness

The analytical scope is frozen. This update changes documentation only; no model fits,
preprocessing, tuning, threshold selection or existing-run overwrite occurred.

## Changes

- Root README now identifies Analysis 2 (28 November 2026) as the latest completed
  analytical stage, links its deliverables and preserves the historical material below.
- The nine-slide presentation remains 12 minutes. Its two-minute slide 7 compares
  full standard LR at .5 and .15 with weighted LR at .5 using verified saved counts.
  Similar operating results do not imply identical rankings or better discrimination.
  The comparison is descriptive, not a selected optimal threshold. Larger figures
  and budget details are backup material.
- The delivery script's module documentation identifies its generated narrative as
  specific to frozen run analysis_2_20261128_v2. Its executable AST is unchanged.
  Later presentation edits are maintained in the Markdown outline; do not rerun the
  delivery script to apply this documentation revision.
- FINAL_HANDOVER.md links this update and withdraws its broad report-directory staging advice.

## Final submission package

Use **Analysis_2_submission_docs_v2.zip**, located at:

`data/processed/analysis_2_documentation_20261128_v1/Analysis_2_submission_docs_v2.zip`

This separately versioned package starts from the validated original, replacing only
the presentation outline and the delivery script's module documentation, and adding
this publication note. Its submission manifest is rebuilt for the complete inventory.
All numerical tables, figures, analytical code and earlier validation evidence remain
byte-identical. The original code/README.md stays as historical reproduction evidence;
the updated repository landing page is available in the repository root.

Original preserved package:
`data/processed/analysis_2_20261128_v2/Analysis_2_submission.zip`

Original SHA-256: `d68cd26ca2b566f17dece7b96afce092410b0191754924a4d9fbe73db308b23a`.
The new ZIP's full inventory and member hashes are in its submission_manifest.json.
Its archive SHA-256, inventory comparison and preservation checks are recorded in
`data/processed/analysis_2_documentation_20261128_v1/documentation_package_verification.json`.
The original run is preserved in full, including its manifests and original ZIP.

## Validation and remaining blocker

The documentation-only verification checks all original and new archive members and
their hashes, all unchanged payloads, the three threshold rows, the delivery script AST,
README relative links, the exact staging allowlist and unchanged original-run hashes.
It imports no analytical modules. The previously executed 145 repository tests and 23
archive tests remain historical evidence; they were not rerun for this documentation update.
There is no remaining documentation or packaging blocker. Private inputs remain necessary
for full analytical reproduction. No commit, push or merge has been performed.

## Git inspection and exact publication instructions

Current branch: analysis-2-nonlinear-imbalance. Existing private data, fitted models,
predictions, runs and ZIPs are ignored under data/. The unrelated preprocessing PDF and
nested .analysis-1-worktree are untracked. The personal learning guide is untracked and
is deliberately excluded below. Do not stage a whole report directory or use git add .

After approval, run from the repository root. Fetch and review teammate changes before
publishing; stop to resolve any unexpected divergence. These commands are recommendations,
not actions performed by this update.

```powershell
git status --short
git fetch origin
git log --oneline --left-right origin/master...HEAD
git add -- "README.md" `
  "requirements-analysis2.txt" `
  "src/20_analysis_2.py" `
  "src/21_analysis_2_delivery.py" `
  "tests/test_analysis_2.py" `
  "reports/analysis_2_20261128/FINAL_HANDOVER.md" `
  "reports/analysis_2_20261128/figures/01_model_ap_comparison.png" `
  "reports/analysis_2_20261128/figures/02_incremental_lyrics_value.png" `
  "reports/analysis_2_20261128/figures/03_precision_recall_tradeoff.png" `
  "reports/analysis_2_20261128/figures/04_precision_recall_curves.png" `
  "reports/analysis_2_20261128/figures/05_confusion_matrices.png" `
  "reports/analysis_2_20261128/figures/06_threshold_sensitivity.png" `
  "reports/analysis_2_20261128/methods.md" `
  "reports/analysis_2_20261128/presentation_12_minutes.md" `
  "reports/analysis_2_20261128/report.md" `
  "reports/analysis_2_20261128/reproduction.md" `
  "reports/analysis_2_20261128/run_manifest_public.json" `
  "reports/analysis_2_20261128/tables/confusion_matrices.csv" `
  "reports/analysis_2_20261128/tables/dummy_reference.csv" `
  "reports/analysis_2_20261128/tables/experiment_settings.csv" `
  "reports/analysis_2_20261128/tables/fixed_budget_comparison.csv" `
  "reports/analysis_2_20261128/tables/fold_class_weights.csv" `
  "reports/analysis_2_20261128/tables/fold_metrics.csv" `
  "reports/analysis_2_20261128/tables/incremental_lyrics_value.csv" `
  "reports/analysis_2_20261128/tables/model_comparison.csv" `
  "reports/analysis_2_20261128/tables/nonlinearity_comparison.csv" `
  "reports/analysis_2_20261128/tables/threshold_comparison.csv" `
  "reports/analysis_2_20261128/tables/weighting_comparison.csv" `
  "reports/analysis_2_20261128/validation.json" `
  "reports/analysis_2_20261128/validation_results.md" `
  "reports/analysis_2_20261128/PUBLICATION_READINESS.md"
git diff --cached --name-only
git diff --cached --stat
git diff --cached --check
git diff --cached
git commit -m "Complete Analysis 2 and finalize publication documentation"
git push -u origin analysis-2-nonlinear-imbalance
```

The git add command above is the exact 31-file allowlist. Review the staged names
against it before committing. It excludes the personal learning guide, private runs,
both submission ZIPs, copyrighted lyrics, fitted models, private predictions, unrelated
PDFs, caches and nested worktrees. Open a PR into master for review after the ordinary
push. Do not force-push or merge automatically.
