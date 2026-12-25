# Offline evaluation corpus manifest

This tool snapshots a **category-reference corpus**, before model scoring is introduced. It does not train or call a model, calculate sensitivity/F1, establish clinical validity, or modify the application database. The public demo remains synthetic. Use an authorized original workspace JSON export from a local account-mode pilot with completed A/B assessments and adjudication. An additively re-imported backup has no active pilot references and cannot qualify.

## Freeze an explicitly assigned cohort

Prepare `assignments.json` with exactly one entry for every document ID in the input snapshot. Each value must be `development`, `validation` or `test`. For example, using placeholder IDs:

```json
{
  "replace-with-first-document-id": "development",
  "replace-with-second-document-id": "validation",
  "replace-with-third-document-id": "test"
}
```

The tool requires full coverage of the supplied snapshot; missing/extra IDs, duplicate JSON keys and unknown partitions are rejected. To evaluate a selected cohort, prepare a separate authorized snapshot containing only those selected records; the tool never silently chooses records, assigns partitions randomly or drops failures. Empty partitions are permitted and counted explicitly; this is not a sample-size adequacy assessment.

Keep all inputs and outputs in private storage. The repository's `data/` directory is ignored by Git, but that alone is not an access-control or backup policy. Create a private destination first, for example:

```text
python -c "from pathlib import Path; Path('data/evaluation').mkdir(parents=True, exist_ok=True)"
python backend/evaluation.py freeze --workspace data/evaluation/workspace.json --assignments data/evaluation/assignments.json --protocol pilot-protocol-v1 --output data/evaluation/corpus-v1.json
python backend/evaluation.py verify --workspace data/evaluation/workspace.json --manifest data/evaluation/corpus-v1.json
```

`--protocol` is a short operator-supplied protocol label, not a claim that a faculty approved the protocol. There are no shipped patient records, faculty references or precomputed clinical scores. Synthetic records are rejected by default; a deliberate software demonstration may use `--allow-synthetic`. The permission and per-record synthetic flags are retained in the manifest. Such a corpus is not clinical validation.

## Eligibility and checks

- Each current pilot round must have A and B votes, a final P/S/N adjudication, timestamps, rationales and three distinct account IDs. A/B may use U; the adjudicated reference must be decided. These are exported account claims, not verified institutional identities. The offline tool does not authenticate the exporter, query account membership or prove scientific independence.
- Records sharing a normalized DOI or normalized full text are joined into one group, including transitive connections. A group cannot span partitions. This is a conservative grouping rule, not exhaustive publication, patient or case deduplication. Different versions, translations and paraphrases without matching keys can evade it. Related publications/patients must still be grouped by the study team before use.
- The manifest records sorted document IDs, partitions, synthetic labels, exact-text/source-identifier digests, group digests and reference category/round/account IDs. It retains a digest of the full current assessments and adjudication, so changes to rationales or account claims are detected too. Raw source text, document titles, reviewer names, rationales and model predictions are not copied into the manifest.
- Verification rebuilds the snapshot from the provided workspace and compares all fields. Changed source text, source identifiers, selected membership, current reference rounds or manifest metadata cause failure. Manual edits to unrelated working fields and subsequent model processing do not invalidate a fixed source/reference snapshot. Archived reference rounds are excluded. A new current round requires a new manifest.
- Outputs use exclusive creation: an existing destination, including an input path, is never silently overwritten. Inputs are bounded to 8 MB and the application backup schema limits; failures return a nonzero exit status. A process/storage failure can leave a partial new output; preserve the failed artifact for inspection and choose a new destination after resolving the cause.

## Match recorded model outputs to frozen references

The separate offline matcher uses two original workspace exports: retain the frozen reference snapshot for verification, and supply a prediction snapshot containing the saved `analysisRun` from the local adapter. It reads the initial result **after citation filtering**, never the editable working category or manually corrected fields. No inference is run and no accuracy, sensitivity or F1 is calculated.

```text
python backend/prediction_matching.py --reference-workspace data/evaluation/reference-workspace.json --manifest data/evaluation/corpus-v1.json --predictions data/evaluation/prediction-workspace.json --output data/evaluation/matching-v1.json
```

Verification of the original reference snapshot must pass first. Matching checks document ID, exact text/source-identifier digests and synthetic labels. A usable run needs valid timestamps, input metadata, original category/fields/warnings, literal source quotes and bounded sampling parameters. Configuration comparison requires the operator-declared revision, quantization and runtime, plus requested model, adapter/prompt versions, system-prompt digest and requested sampling parameters. Missing declarations are explicitly excluded; configure `PHARMA_MODEL_REVISION`, `PHARMA_MODEL_QUANTIZATION` and `PHARMA_MODEL_RUNTIME` before generating comparison runs. The optional service-reported model label is part of the configuration too. The current matcher accepts the adapter's `temperature`/`max_tokens` request contract; future parameter contracts require an explicit tool update.

The report has one row for every frozen record, with `matched` or an exclusion code (`missing_prediction_document`, `missing_run`, `source_mismatch`, `invalid_run`, `incomplete_configuration`). It includes coverage counts per partition and extra prediction IDs separately. A valid U prediction remains matched and counts as an abstention; it is not silently removed to improve apparent performance. Matched outputs with different configurations or a reused run UUID abort the report, instead of producing an ambiguous aggregate. All records can be excluded; the resulting zero-coverage report is explicit and is not an evaluation score.

The JSON output contains IDs, reference/prediction categories, run IDs, warning counts and declared configuration labels. It excludes source text, extracted field values/citations, reviewer names and rationales. It remains private study data, not guaranteed anonymous output. Existing output files are never overwritten. The report is unsigned; it does not authenticate the exporting process, attest deployed weights or verify that a server honored the parameters. It does not enforce blinding or prove the model was generated before a reference was seen. Full backup validation precedes matching; a malformed backup fails as a whole rather than being silently skipped.

## Limits and next step

The manifest remains a sensitive local artifact: document/account IDs and categories can identify participants or leak study information. Digests do not anonymize data. It is an unsigned snapshot; an owner can change it and recompute a different valid snapshot. Use an independently retained approved copy and appropriate access/change controls. This tool does not enforce database immutability, hide a test set from developers, detect pretraining contamination, validate source rights, or provide regulatory ICSR qualification.

Next: agree a reference-label protocol and corpus grouping with the academic team and retain an approved manifest outside the development workflow. Define the positive category mapping, handling of U/missing outputs and required coverage before introducing category-performance metrics. Field-level evaluation requires separate field-reference annotations and matching rules. No model-performance score is produced here.
