# Final data provenance

Documentation update: 5 December 2026. The project owner recovered and confirmed
these URLs from the historical Data Summary. This update records that provenance;
it does not independently inspect the current Kaggle pages or replace the local
source files.

| Source | Historical local file | Confirmed dataset page |
| --- | --- | --- |
| Spotify-associated attributes and lyrics | `data/raw/songs_with_attributes_and_lyrics.csv` | https://www.kaggle.com/datasets/bwandowando/spotify-songs-with-attributes-and-lyrics |
| Billboard Hot 100 chart observations | `data/raw/hot100.csv` | https://www.kaggle.com/datasets/ludmin/billboard |
| Grammy awards nominations and winners | `data/raw/grammies_v4.csv` | https://www.kaggle.com/datasets/johnpendenque/grammy-winners-and-nominees-from-1965-to-2024 |

## Version and coverage boundaries

The original download date, Kaggle version number and equivalence to any current
download remain unverified. In particular, `grammies_v4.csv` is the historical
filename, not proof of Kaggle version 4. The Grammy URL's “1965 to 2024” wording
does not establish the coverage of the downloaded snapshot or its analytical
subset. Historical file hashes and profiling evidence in
`reports/raw_profile.json` and `reports/preparation_summary.json` remain the
record of the actual local inputs.

The frozen sample is unchanged:

- 11,008 Billboard song–artist records in the original 2000–2024 matching cohort;
  6,639 accepted matched records and 4,369 unmatched.
- 6,546 matched records with `first_chart_date` in 2000–2022, after excluding 93
  records from 2023–2024. The date describes first chart appearance, not release.
- 6,385 records with the existing automated English label: 984 Top-10 outcomes
  and 5,401 other charting records. The remaining 161 stay outside primary modelling.
- Actual eligible first-chart dates: 2000-01-05 through 2022-12-28. Target is
  observed `peak_rank <= 10`; chart history is not restricted to a uniform
  follow-up window. The five frozen folds and 2,159 groups are unchanged.
- Grammy Song of the Year fields were linked descriptively: 105 nominees and
  19 winners in the 6,546-row date-restricted master. Grammy outcomes were not
  final prediction targets or predictor inputs.

Sources: `reports/match_policy_audit.md`, `reports/analysis_sample_2000_2022.md`,
`reports/preprocessing_ii_20261115/01_preprocessing_summary.md`,
`reports/analysis_2_20261128/methods.md`, and the saved final validation records.

## Permissions and reproduction

Dataset-page attribution is not a license grant. Original dataset license terms,
permission to redistribute lyric text, and permission to redistribute source-derived
metadata/features and linkable identifiers remain unresolved. Private academic
access is not assumed to permit redistribution. Keep both the complete database
and the separate text-free candidate local until the relevant permissions are
established; neither belongs in public GitHub publication.

The text-free candidate retains 6,385 rows and 19 numerical columns exactly from
the frozen complete database, including IDs, outcomes, numerical features and
fold/group assignments. It cannot reproduce lyric measurements, training-fold
TF-IDF/IDF or NMF. No globally fitted predictive NMF representation exists in this
candidate. Full text-model reproduction requires separately authorized access to
the historical natural text or appropriate trusted fold artifacts.

## Relationship to frozen submission artifacts

This document supersedes only earlier statements that the dataset URLs had not
been recovered, including such statements in `FINAL_RESEARCH_EVIDENCE.md` and the
frozen submission documentation. Their uncertainty about download versions and
redistribution rights still applies. Existing evidence and code ZIPs remain
unchanged snapshots; supply this provenance addendum separately when needed.
No database, analytical result, preprocessing rule, model or archive was changed
for this documentation update.
