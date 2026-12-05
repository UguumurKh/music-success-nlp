# Do Lyrics Matter for Music Success?

## Confirmed dataset sources

The following source URLs were recovered from the project's historical Data
Summary and confirmed by the project owner on 5 December 2026:

| Historical local input | Confirmed source |
| --- | --- |
| `songs_with_attributes_and_lyrics.csv` | [Spotify songs with attributes and lyrics](https://www.kaggle.com/datasets/bwandowando/spotify-songs-with-attributes-and-lyrics) |
| `hot100.csv` | [Billboard Hot 100](https://www.kaggle.com/datasets/ludmin/billboard) |
| `grammies_v4.csv` | [Grammy winners and nominees from 1965 to 2024](https://www.kaggle.com/datasets/johnpendenque/grammy-winners-and-nominees-from-1965-to-2024) |

These URLs identify the source pages, not the original downloaded versions or
redistribution permissions. The frozen analysis remains the same 6,385 eligible
records (984 Top-10 outcomes), selected by first chart appearance in 2000–2022,
with unchanged saved folds. Current page titles or downloads do not redefine
historical coverage. See [final data provenance](DATA_PROVENANCE.md) for the
version, coverage and permissions boundaries. Databases, lyrics, private
predictions, fitted models and ZIP archives remain outside Git.

## Latest completed stage: Final Project (5 December 2026)

The final project restores comparable unweighted logistic-regression baselines
and interprets their coefficients on the same 6,385 records and five saved folds.

| Model | Equal-fold mean AP | Equal-fold mean ROC-AUC |
| --- | ---: | ---: |
| Dummy | 0.154101 | 0.500000 |
| Audio only (10 predictors) | 0.233365 | 0.628082 |
| Simple lyrics only (3) | 0.249528 | 0.647030 |
| NMF only (10) | 0.188440 | 0.549183 |
| All lyrics only (14) | 0.271082 | 0.664414 |
| Audio + all lyrics (24) | 0.287331 | 0.681300 |

Combined-model odds ratios per training-fold standard deviation are 1.636 for
log lyric length, 1.318 for recurring-line fraction, 1.333 for danceability and
0.773 for energy (geometric means across folds). Sentiment coefficients are
near zero. These are regularized conditional predictive associations, not causal
effects or probability changes. Fold ranges describe variation, not confidence
intervals; independently fitted NMF axes are not averaged by component number.

- [Consolidated research evidence](FINAL_RESEARCH_EVIDENCE.md)
- [Baseline figure](final_research_evidence/baseline_comparison.png) and
  [exact results](final_research_evidence/baseline_comparison.csv)
- [Coefficient figure](final_research_evidence/coefficient_plot.png) and
  [interpretations](final_research_evidence/coefficient_interpretation.md)
- [Analytical settings](final_research_evidence/analytical_settings.md) and
  [completed validation](final_research_evidence/validation_results.md)

Only the missing all-lyrics model was newly evaluated; audio fits were
reconstructed solely for coefficients and full-model fits recovered. Historical
results and preprocessing remain frozen. No analyses or tests were rerun for
GitHub publication. Source URLs are confirmed; downloaded versions and data
redistribution permissions remain unresolved as documented above.

## Historical Analysis 2 (28 November 2026)

Analysis 2 asks whether lyric-derived features improve Billboard Top-10
prediction beyond audio among our matched Billboard-charting records. The
analytical scope is frozen: four classifier configurations, three feature sets,
the unchanged eligible sample and five saved grouped folds.

Verified findings (AP is the equal-fold mean):

- Lyrics improve observed mean AP across all four classifier configurations.
- Full historical logistic regression AP: **0.287331** (reused verified predictions).
- Full XGBoost AP: **0.297460**; full weighted XGBoost AP: **0.299968**.
- Class weighting substantially increases recall at threshold 0.5, alongside
  additional false positives. Increased recall alone does not establish better ranking.
- Fixed-budget performance does not uniformly favour XGBoost.

These are descriptive predictive comparisons, not causal findings or significance
tests. Complete-credit groups can share performers; reused development folds
limit generalization claims.

- [Analysis 2 report](reports/analysis_2_20261128/report.md)
- [Methods](reports/analysis_2_20261128/methods.md)
- [Reproduction instructions](reports/analysis_2_20261128/reproduction.md)
- [12-minute presentation outline](reports/analysis_2_20261128/presentation_12_minutes.md)
- [Validation results](reports/analysis_2_20261128/validation_results.md)
- [Aggregate tables](reports/analysis_2_20261128/tables/)
- [Presentation figures](reports/analysis_2_20261128/figures/)
- [Publication readiness and exact staging instructions](reports/analysis_2_20261128/PUBLICATION_READINESS.md)

Private runs, predictions, fitted models and submission ZIPs stay outside Git.
The personal learning guide is excluded from the recommended publication list.
No new analytical experiments are authorized; the commands in historical
documentation below are retained for provenance, not as instructions to rerun.

## Historical Preprocessing II documentation

The historical presentation comparison includes centered PCA (eleven model families).
See the [final teammate handover](HANDOVER_PREPROCESSING_II.md) for authoritative
v3 reports, private OneDrive transfer folders and reproduction/path requirements.

### Preprocessing II update (15 November 2026)

The project now includes matched 2000–2022 data and an executed nine-family
grouped prediction analysis. The Phase 2A documentation below is historical.
The current question is whether lyric-derived features improve Billboard
Top-10 prediction beyond audio among Billboard-charting songs.

- Branch: `preprocessing-ii-update`; no push or merge is part of this update.
- [Preprocessing summary](reports/preprocessing_ii_20261115/01_preprocessing_summary.md)
- [Actual analysis results](reports/preprocessing_ii_20261115/04_analysis_update.md)
- [Methods and reproduction](reports/preprocessing_ii_20261115/02_methods_and_reproduction.md)
- [Twelve-minute presentation outline](reports/preprocessing_ii_20261115/05_presentation_12_minutes.md)
- Private submission: `data/processed/preprocessing_ii_20261115_v2/submission/`.
  Contains complete lyrics and must remain Git-ignored. Project members must
  review explanatory materials and the sample before manually uploading.

```powershell
uv sync --locked
uv run python -m unittest discover -s tests -v
uv run python src/14_preprocessing_ii_analysis.py --output data/processed/preprocessing_ii_reproduction
uv run python src/15_package_preprocessing_ii.py --run data/processed/preprocessing_ii_reproduction
```

Existing inputs, historical results, language eligibility and folds are preserved.
Stage 14 refuses to overwrite an existing run. No upstream matching stage needs
to be rerun. Stage 15 packages verified outputs without refitting models.

## Historical Phase 2A documentation

An NLP group project investigating whether lyrics help explain music success.
The eventual analysis period is 2000–2024, with one unique song–artist combination
as the intended unit of analysis. The current stage is **Phase 2A: separate,
standardized source tables**. No dataset matching or modelling has been done.

## Datasets

- `grammies_v4.csv`: Grammy award nomination records, categories, award years,
  winners, titles, artists and producer/contributor information.
- `hot100.csv`: Billboard Hot 100 weekly song–artist chart entries, ranks and
  chart-history fields. Repeated songs across weeks are expected.
- `songs_with_attributes_and_lyrics.csv`: Spotify track IDs, titles, artists,
  audio attributes and lyrics; approximately 1.55 GB.

**Never modify or overwrite raw datasets, and never commit them to Git.**
Place the three supplied CSVs in `data/raw/`. They are intentionally excluded
from version control, along with interim and processed data.

## Structure

```text
data/
  raw/          # original CSVs, read-only inputs
  interim/      # three source Parquet tables; ignored by Git
  processed/    # reserved; no prepared data yet
notebooks/
src/
  01_profile_raw_data.py
  02_prepare_source_tables.py
  music_success_nlp/
    normalization.py
reports/
  raw_profile.md
  raw_profile.json
  preparation_summary.md
  preparation_summary.json
  *_review.csv  # conflict, performer and version review evidence; no lyrics
  *_exclusions.csv
  *_normalization_collisions.csv
tests/
pyproject.toml
uv.lock
.python-version
```

## Setup and run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run
these commands from the project folder in PowerShell:

```powershell
uv python install 3.12
uv sync --locked
uv run python src/01_profile_raw_data.py
```

`.python-version` selects Python 3.12; the script also enforces it. `uv.lock`
records the dependency versions. Profiling uses Polars, never pandas.
The script locates inputs relative to its own project root and replaces only
the two generated reports on each run. A failure is recorded in both reports
and produces a nonzero exit status while other files are still profiled.

The reports contain file sizes and SHA-256 checksums before/after execution,
inferred schemas, completeness, duplicates, dataset-specific checks and five
bounded examples. Lyric values are omitted entirely. Missing and blank values
are reported separately; no sentinel recoding or key normalization is applied.
Strict UTF-8 parsing never ignores errors. Parser source-value quotations are
redacted in errors to prevent accidental lyric disclosure.
Billboard's `Weeks in Charts` is explicitly read as text because a full strict
scan found `-` after the inference sample. The override preserves that sentinel
and all records; the original error is documented in the reports.

Spotify scans use the streaming engine, with projected key sets and numeric
lyric lengths retained for exact counts and quantiles. Full-row Spotify
duplicates are intentionally not calculated because of long lyric payloads.
The profiling script itself produces no prepared data.

## Phase 2A: standardized source tables

```powershell
uv run python -m unittest discover -s tests -v
uv run python src/02_prepare_source_tables.py
```

This creates these Parquet files in `data/interim/`:

- `billboard_song_level_2000_2024.parquet`: aggregate original `Song`/`Artist`
  combinations over the full chart history, then select first chart dates in
  2000–2024. Chart outcomes include later observed weeks, including after 2024.
  Entire song histories with unresolved weekly conflicts are quarantined.
- `grammy_soty_2000_2024.parquet`: deduplicated Song of the Year nominations
  during 2000–2024. Original contributors remain intact; performers are not inferred.
- `spotify_track_index.parquet`: original metadata/audio fields plus normalized
  keys, lyric missing/blank flags, word count and stable SHA-256. No full lyrics
  and no year filter. Conflicting duplicate IDs remain flagged; only exact
  equivalent records can be removed, with actual lyric equality verified.

Original titles and artists are preserved. Conservative keys retain version
words and artist ordering; normalization never merges records. Collision and
multiple-version review CSVs expose ambiguous keys. Exclusion ledgers identify
each removed source record by its 1-based CSV record number, excluding the header.
The preparation summary records counts, decisions, risks and raw-file SHA-256
checks against the original profiling report and before/after preparation.
Re-running replaces the generated Phase 2A outputs. Review files can be large;
they contain metadata only. No fuzzy matching, NLP modelling features or models
are produced. Stop here until the next phase is authorized.
