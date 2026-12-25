# Synthetic component-and-CLI rehearsal

This command exercises the evaluation toolchain using only the five bundled fictional examples and a temporary loopback HTTP mock. It downloads no model, uses no real patient or publication records, reads no model-server credentials, purchases no resources and does not open the user's working database. It requires the same Python 3.10+ standard-library runtime as the local backend.

From the repository root, choose a **new** output directory:

```text
python backend/rehearsal.py --output data/rehearsal-001
```

The command refuses to replace an existing directory. Generated files stay local; `data/` is ignored by Git, but that alone is not access control or a backup policy. All generated workspace records remain labeled synthetic. If execution fails, it may leave a partial output directory; absence of `rehearsal-summary.json` means the rehearsal did not complete. Inspect the error and choose a new destination after resolving it. The tool does not delete or silently repair existing artifacts.

## What is exercised

1. Create a temporary SQLite store and load the existing bundled synthetic examples.
2. Exercise the core role-gated A/B submission and adjudication methods with explicitly simulated identity claims. These are fixture identities, not registered or institutionally verified accounts; no passwords are created.
3. Export the reference workspace, assign all five records to the test partition, then execute the real `evaluation.py freeze` and `verify` command-line interfaces. Synthetic opt-in is explicit.
4. Write the corpus-bound fixture reporting policy before generating any mock outputs. Its label and protocol explicitly say `SYNTHETIC-REHEARSAL-ONLY`.
5. Start a mock HTTP service on `127.0.0.1` with an ephemeral port, send four requests through the existing `model_request` adapter with an explicit mock-only configuration and save the initial checked results through the core store method. One fifth output is deliberately missing. No configured MedGemma endpoint or token is selected.
6. Execute the real matching and reporting CLIs and verify the expected synthetic counts. Close the mock service and temporary database, and write a completion summary.

This is a **component-and-CLI** rehearsal, not a browser test, login test, expert annotation study or actual inference experiment. In the running application, synthetic documents are intentionally routed to authored reference annotations, not to a live model. The rehearsal exercises adapter/store components directly for its mock-output stage and does not change that application behavior. The fixture's reference categories, answers and identities are scripted; they have no scientific interpretation.

## Artifacts and expected result

The new directory contains:

| File | Purpose |
| --- | --- |
| `reference-workspace.json` | Original synthetic reference snapshot and local activity history |
| `assignments.json` | Explicit test-partition membership |
| `manifest.json` | Frozen corpus and reference claims |
| `policy.json` | Explicit mock-only grouping and coverage threshold |
| `prediction-workspace.json` | Synthetic sources and four mock-run snapshots |
| `matching.json` | Per-record matches and the deliberately missing run |
| `policy-report.json` | Descriptive tables and coverage accounting |
| `rehearsal-summary.json` | Completion marker, flags, steps and asserted counts |
| `README.txt` | Synthetic-only reminder |

Expected scripted outcome: **5 total; 4 matched; 3 decided P/S/N; 1 U abstention; 1 missing run; all 5 synthetic**. Decided coverage is **3/5 = 0.6**. With the explicit fixture threshold of 1, status is `insufficient_coverage`. These are software-fixture counts, not accuracy, sensitivity, F1 or evidence of MedGemma capability. All unmatched, U and missing records remain visible.

The summary marks `realModelUsed`, `clinicalValidation`, `uiTested` and `authenticationServiceTested` as false, and `simulatedIdentityClaims` as true. No SQLite database, account password or model token is exported into the output directory. Source text and synthetic identity labels are present in workspace exports by design; this command is not an anonymization example.

## Replay the operator-facing checks

Use a new filename for each replayed report:

```text
python backend/evaluation.py verify --workspace data/rehearsal-001/reference-workspace.json --manifest data/rehearsal-001/manifest.json
python backend/prediction_matching.py --reference-workspace data/rehearsal-001/reference-workspace.json --manifest data/rehearsal-001/manifest.json --predictions data/rehearsal-001/prediction-workspace.json --output data/rehearsal-001/matching-replay.json
python backend/evaluation_policy.py --reference-workspace data/rehearsal-001/reference-workspace.json --manifest data/rehearsal-001/manifest.json --predictions data/rehearsal-001/prediction-workspace.json --policy data/rehearsal-001/policy.json --output data/rehearsal-001/policy-report-replay.json
```

Matching/report timestamps can differ on replay. Their corpus membership, categories, exclusions and coverage counts should agree. Changing a frozen source or reference should make verification fail. Reusing an existing output filename should also fail rather than overwrite it.

Before an actual departmental pilot, separately rehearse real account creation/login and the browser workflow, agree the academic protocol, establish source/processing rights and choose a representative authorized corpus. Actual model deployment and task evaluation remain separate work. This script is not clinical or regulatory validation.
