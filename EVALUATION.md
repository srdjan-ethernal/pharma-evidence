# Offline evaluation corpus manifest

Before preparing a corpus, review the unapproved [pilot annotation protocol draft](PILOT_PROTOCOL.md). It distinguishes document-level P/S/N/U screening from ICSR decisions and requires accounting for unresolved records before selecting a freeze-eligible subset. It supplies proposed human procedures, not new CLI enforcement or institutional approval.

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

## JSON input handling across the offline tools

Manifest verification compares the rebuilt snapshot using the project's existing sorted JSON digest, rather than Python container equality. Booleans cannot stand in for numeric counters or reference rounds, and integer metadata must retain the integer form generated by `freeze` (for example, `1.0` is rejected in place of `1`). JSON object-key order and whitespace remain irrelevant. This is the project's frozen-artifact comparison policy; JSON itself permits decimal numbers, and this is not RFC 8785 canonicalization, a signature or exporter authentication. Original app-generated manifests need no migration. Retain externally edited/type-converted artifacts privately, investigate their origin and obtain a separately reviewed replacement rather than silently coercing values to make verification pass. The same check gates matching and descriptive policy reports.

The freeze/verify, prediction-matching and descriptive-policy CLIs share the same bounded file reader. It rejects repeated object keys and the nonstandard numeric literal tokens `NaN`, `Infinity` and `-Infinity` at any nesting level, including otherwise unused fields. Quoted strings containing those words remain ordinary text. A JSON parser `RecursionError` is converted into a controlled validation error; all four command paths return status 1 before opening their output for these rejected inputs. Inputs and existing output files remain unchanged.

This is an input-decoding policy, not scientific validation or a complete JSON/schema/numeric-range check. For example, it does not introduce range checks for syntactically valid exponent numbers. The existing 8 MB per-file limit remains; nesting capacity depends on the Python interpreter, with no portable fixed maximum or complete CPU/memory isolation. No recursion limit is increased, no input is automatically repaired and no old artifact is rewritten. If an existing artifact contains rejected tokens, retain it and its original application commit privately, investigate its origin and create a separately reviewed replacement rather than silently editing it to pass.

## DOI comparison and existing manifests

DOI grouping now preserves non-ASCII code points and suffix punctuation, folding only ASCII A–Z. Supported `doi:` and doi.org URL prefixes and surrounding whitespace are removed as presentation wrappers. The [DOI Foundation September 2025 handbook, section 4.3.4](https://www.doi.info/doi-handbook/DOIHandbook_2025.pdf) specifies comparison without Unicode normalization and with ASCII-only case equivalence. The implementation previously applied NFKC, broader lowercasing and trailing punctuation stripping, which could merge distinct placeholder identifiers in synthetic regressions.

This remains the application's restricted recognizer: it is not a complete DOI grammar, URL decoder, resolver or registration check. Percent-encoded URL spellings are not decoded, unsupported formats may miss a match, and copied bibliographic punctuation must be resolved manually against an authorized source. No source strings or stored annotations are rewritten. Normalized text grouping is a separate conservative rule and can still group records with distinct DOI keys; human related-publication/patient grouping remains necessary.

An older manifest whose groups depended on the removed transformations can now fail verification. Keep that original manifest, source snapshot and application commit; do not overwrite it or silently relabel partitions to obtain a pass. Use the recorded earlier code in an isolated environment to reproduce the old grouping, review the affected identities and study assignments, and create a separately approved new freeze if needed. Unaffected ASCII groups retain the same behavior. No automatic migration, old-artifact rewriting or approval is provided.

## Match recorded model outputs to frozen references

The separate offline matcher uses two original workspace exports: retain the frozen reference snapshot for verification, and supply a prediction snapshot containing the saved `analysisRun` from the local adapter. It reads the initial result **after citation filtering**, never the editable working category or manually corrected fields. No inference is run and no accuracy, sensitivity or F1 is calculated.

```text
python backend/prediction_matching.py --reference-workspace data/evaluation/reference-workspace.json --manifest data/evaluation/corpus-v1.json --predictions data/evaluation/prediction-workspace.json --output data/evaluation/matching-v1.json
```

Verification of the original reference snapshot must pass first. Matching checks document ID, exact text/source-identifier digests and synthetic labels. A usable run needs valid timestamps, input metadata, original category/fields/warnings, literal source quotes and bounded sampling parameters. Configuration comparison requires the operator-declared revision, quantization and runtime, plus requested model, adapter/prompt versions, system-prompt digest and requested sampling parameters. Missing declarations are explicitly excluded; configure `PHARMA_MODEL_REVISION`, `PHARMA_MODEL_QUANTIZATION` and `PHARMA_MODEL_RUNTIME` before generating comparison runs. The optional service-reported model label is part of the configuration too. The current matcher accepts the adapter's `temperature`/`max_tokens` request contract; future parameter contracts require an explicit tool update.

The report has one row for every frozen record, with `matched` or an exclusion code (`missing_prediction_document`, `missing_run`, `source_mismatch`, `invalid_run`, `incomplete_configuration`). It includes coverage counts per partition and extra prediction IDs separately. A valid U prediction remains matched and counts as an abstention; it is not silently removed to improve apparent performance. Matched outputs with different configurations or a reused run UUID abort the report, instead of producing an ambiguous aggregate. All records can be excluded; the resulting zero-coverage report is explicit and is not an evaluation score.

The JSON output contains IDs, reference/prediction categories, run IDs, warning counts and declared configuration labels. It excludes source text, extracted field values/citations, reviewer names and rationales. It remains private study data, not guaranteed anonymous output. Existing output files are never overwritten. The report is unsigned; it does not authenticate the exporting process, attest deployed weights or verify that a server honored the parameters. It does not enforce blinding or prove the model was generated before a reference was seen. Full backup validation precedes matching; a malformed backup fails as a whole rather than being silently skipped.

## Limits and next step

### Explicit descriptive reporting policy

Before reviewing model results, the study team should specify which partitions and category grouping it intends to inspect and what coverage is acceptable. The separate `backend/evaluation_policy.py` tool requires a JSON policy with every field explicitly supplied; there is no default positive mapping or threshold. The policy is bound to the manifest's canonical SHA-256 and protocol label. For example, **this is only a software-usage illustration, not an approved scientific policy**:

```json
{
  "schemaVersion": 1,
  "label": "replace-with-your-approved-policy-label",
  "protocol": "replace-with-the-manifest-protocol",
  "manifestSha256": "replace-with-the-canonical-manifest-digest",
  "partitions": ["test"],
  "positiveCategories": ["P", "S"],
  "minimumDecidedCoverage": 1.0,
  "abstentions": "separate",
  "missing": "separate"
}
```

Obtain the digest using the same canonical serialization as the application (not the file's byte digest):

```text
python -c "import sys; sys.path.insert(0, 'backend'); from evaluation import read_json,digest; print(digest(read_json('data/evaluation/corpus-v1.json')))"
python backend/evaluation_policy.py --reference-workspace data/evaluation/reference-workspace.json --manifest data/evaluation/corpus-v1.json --predictions data/evaluation/prediction-workspace.json --policy data/evaluation/policy-v1.json --output data/evaluation/policy-report-v1.json
```

`positiveCategories` must explicitly choose P, S or both; N remains outside that chosen positive group. This is a category grouping, not regulatory case validity or a clinical diagnosis. `partitions` must explicitly choose one or more unique development/validation/test partitions. The finite coverage threshold must be 0-1 inclusive; even an explicit zero threshold is only an operator setting, not scientific adequacy. The tool cannot determine whether any choice was agreed by the faculty or specified before model outputs were seen.

The report recomputes matching from the original inputs and produces a 3-by-5 table: reference P/S/N against predicted P/S/N/U/MISSING. It also provides grouped positive/negative counts with separate U and MISSING columns, exclusion reasons and synthetic counts. `decidedCoverage` is **decided P/S/N outputs divided by every selected frozen record**; U and missing/excluded records stay in the denominator. Numerator, denominator and fraction are all reported. An empty selected partition yields `no_records` and a null fraction, never a passing zero-sample result.

`coverage_met` means only that the declared coverage threshold was reached; `insufficient_coverage` means it was not. Neither is a model-quality or clinical pass/fail result. The report computes no sensitivity, specificity, F1 or accuracy. It does not impute U/missing outputs as correct/incorrect. Policy and manifest digests, the complete policy and configuration labels remain in the output. Individual document/account IDs and extracted text are not included, but small-cell counts, labels and protocol details can still be sensitive. Files remain unsigned and exclusive-create; no policy immutability or approval is attested. Global matcher consistency checks run before partition selection, including rejecting mixed matched configurations anywhere in the input snapshot.

The reporting rationale draws on the [FDA's March 13, 2007 statistical guidance for diagnostic tests](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/statistical-guidance-reporting-results-studies-evaluating-diagnostic-tests-guidance-industry-and-fda), particularly reporting/accounting and equivocal-result sections. Its discussion of incomplete outcomes and limits on interpreting agreement is useful by analogy. This literature-review prototype is not a diagnostic device, and this tool is not a claim of FDA compliance or an implementation of that guidance's full statistical methods.

The manifest remains a sensitive local artifact: document/account IDs and categories can identify participants or leak study information. Digests do not anonymize data. It is an unsigned snapshot; an owner can change it and recompute a different valid snapshot. Use an independently retained approved copy and appropriate access/change controls. This tool does not enforce database immutability, hide a test set from developers, detect pretraining contamination, validate source rights, or provide regulatory ICSR qualification.

Next: obtain an agreed reference-label/grouping protocol and descriptive reporting policy, retain approved copies outside the development workflow, and exercise the complete workflow on an authorized representative corpus. Any later category-performance measures require an explicit scientific interpretation of the reference labels, missingness and sampling. Field-level evaluation requires separate field-reference annotations and matching rules. No model-performance score is produced here.
