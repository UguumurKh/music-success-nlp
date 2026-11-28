# Reproduction and public review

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
