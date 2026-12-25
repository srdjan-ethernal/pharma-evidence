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

## Limits and next step

The manifest remains a sensitive local artifact: document/account IDs and categories can identify participants or leak study information. Digests do not anonymize data. It is an unsigned snapshot; an owner can change it and recompute a different valid snapshot. Use an independently retained approved copy and appropriate access/change controls. This tool does not enforce database immutability, hide a test set from developers, detect pretraining contamination, validate source rights, or provide regulatory ICSR qualification.

Next: agree a reference-label protocol and corpus grouping with the academic team, retain an approved manifest outside the development workflow, then implement explicit matching between frozen references and recorded model runs. Task metrics must report exclusions and denominators and distinguish category evaluation from field-level evaluation. No such model-performance score is produced here.
