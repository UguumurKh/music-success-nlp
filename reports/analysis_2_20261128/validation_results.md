# Validation results

Executed successfully:

Ran 145 tests in 5.598s
OK

- historical tree hashes unchanged
- historical verifier read-only redirection
- source hash
- saved output and executed code hashes
- identical IDs/outcomes/groups/folds
- historical LR score identity
- one OOF prediction per configuration/record
- training-fold weights
- XGBoost weighting-only parameter difference
- aggregate recomputation
- independent confusion identities
- all required aggregates
- private outputs ignored

Runtime training safeguards are recorded in validation.json and the private fit_log.json. Historical verifier output was redirected in memory to preserve its existing verification.json. The gstack wrapper detected no checks; the repository-documented unittest discovery command was executed directly.

Packaging performs exact-member and hash validation, excludes private files by allowlist, compiles extracted source and runs its included tests. The separate private package_verification.json records the completed archive checks.
