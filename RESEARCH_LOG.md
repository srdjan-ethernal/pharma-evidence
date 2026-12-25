# Pharma Evidence research and development log

## 2026-12-25 — match frozen category references to recorded model runs

Baseline inspected: main `37869e7b7bdb34c805a030aacc1cc28d5204aefc`, with successful CI and Pages deployment and no open issues or active workflow returned. The current source, README, evaluation guide and preceding results were read from GitHub. Work uses an isolated desktop source copy; the older checkout and local databases remain untouched.

The [official MedGemma model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card), rechecked on 2026-12-25, continues to distinguish deployment/quantization and validation limitations. No new vendor performance claim is inferred. The engineering gap is now concrete: the corpus snapshot and model-run snapshots exist separately, so accidental comparisons with working human-corrected categories or mixed model configurations were possible in an external analysis.

Added `backend/prediction_matching.py`: verify the retained reference snapshot, match each frozen ID to the initial citation-filtered prediction, check source/configuration metadata, and report coverage and exclusion codes. Missing configuration labels do not qualify. U outputs remain visible abstentions. Mixed matched configurations and reused run IDs stop the report. Extra prediction IDs are listed separately. There is no model execution, clinical score, source-text export or modification of annotations.

Eight new tests cover original versus working categories, U coverage, missing inputs/runs, source/reference changes, incomplete configuration, invalid evidence/parameters, mixed configurations, reused IDs, extra records and exclusive output creation. Fixtures remain fictional; full existing checks run before publication. The current matcher supports the adapter's existing sampling contract and declared configuration labels, not verified weights or experimental blinding. Outputs remain sensitive and unsigned. See [EVALUATION.md](EVALUATION.md) for commands and limits.

Next priority: predefine relevant-category mapping, U/missing-output handling and coverage requirements with the pilot team before implementing category-performance metrics. Independent field-level reference annotations are still needed before field F1. Actual MedGemma inference and faculty protocol approval remain unestablished.

## 2026-12-25 — category corpus snapshot and partition checks

Baseline inspected: main `d29a72fc63c03ca96ada0d6bc6616235f461a55f` (v0.6), with successful CI and Pages deployment and no open issues/PRs returned. The desktop environment was unavailable; a fresh cloud source copy was retrieved from the pinned GitHub commit. No in-progress repository workflow was returned. No existing user checkout or database was modified.

The previous iteration identified frozen corpus partitions and reference-label provenance as the next priority. On 2026-12-25, the [official MedGemma model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card), Usage and Limitations, was rechecked: it highlights representative validation data and the risk that prior exposure to evaluation material inflates measured generalization. A local split check cannot determine pretraining exposure. The new contribution is the concrete corpus-control implementation below, not a claim that this underlying concern is newly discovered.

Engineering decision: add a separate offline CLI (`backend/evaluation.py`) rather than an automatic score or changes to live annotations. It freezes explicit development/validation/test assignments, requires completed account-bound category references, rejects cross-partition groups linked by DOI or normalized text, and verifies later source/reference changes. Synthetic records require explicit opt-in. The output avoids raw text/names/rationales but is still sensitive and unsigned. Distinct exported account IDs do not prove independent humans, and exact-key grouping does not detect all related papers or cases.

Validation adds eight focused tests for round-trip verification, changes to source/reference/manifest, exact membership, incomplete or legacy references, synthetic opt-in, transitive duplicate grouping, exclusive file output and duplicate JSON keys/IDs. All fixtures are fictional. Existing app/backend suites and the standalone build check are run before publication; exact totals and deployment outcomes are recorded by GitHub Actions and the completion report. No actual MedGemma inference or clinical-performance measurement is performed.

Next priority: obtain an agreed annotation/grouping protocol and representative authorized corpus, then add model-run/reference matching with explicit exclusions and denominators. An independently retained manifest and operational change controls are needed before describing a test set as access-controlled or immutable. See [EVALUATION.md](EVALUATION.md) for usage and limitations.

## 2026-12-25 — v0.6: preserve model-run context before evaluating performance

Baseline inspected: main `f4bae022402c39bc868443b6e3117260ce76c1a1` (v0.5). Its CI and Pages deployment succeeded; no open GitHub issues or pull requests were returned. Local source was compared with the current remote tree before editing. Public Pages assets are preserved. Existing scope remains a synthetic static demo and an optional loopback backend.

### Verified external findings

Google's current model card distinguishes MedGemma versions and warns that quantized/converted models can behave differently and require separate validation. It also identifies representative validation data and possible pretraining contamination as concerns. Google's setup guide separates full-precision and converted deployment options; its cookbook examples are educational building blocks that still require adaptation and evaluation.

Primary sources consulted on 2026-12-25:

- [Google MedGemma model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card), particularly Usage and Limitations.
- [Google MedGemma setup guide](https://developers.google.com/health-ai-developer-foundations/medgemma/get-started).

These sources support documenting configuration and evaluating the chosen deployment. They do not establish pharmacovigilance performance, Serbian-language quality or faculty endorsement for this application. No weights were downloaded, service purchased, model upgraded or real clinical material processed in this iteration.

### Project finding and implementation decision

The adapter previously stored the latest editable fields and a generic `medgemma` analysis source, but not the requested deployment labels or a separate pre-edit result. This made later comparisons vulnerable to mixing configurations and manually corrected outputs. As an engineering response, v0.6 stores bounded run context and a separate, citation-filtered initial prediction. Requested sampling settings are preserved; their suitability for any actual checkpoint remains unmeasured. This decision is an inference from the application gap, not a vendor-mandated implementation.

Client updates cannot overwrite run snapshots. SQLite revisions retain preceding snapshots, while JSON export carries the current one. Imported run claims are discarded. Account-mode reviewer/adjudicator responses exclude model predictions throughout the paired workflow. Operator/service labels remain unverified, and source digests are not anonymization. Successful execution and mock contract tests do not establish clinical suitability.

### Validation and continuation

Validation covers exact request metadata, omission of endpoint credentials, preserved filtered predictions across manual edits, prior SQLite revisions, stale-write rejection, API persistence/failure behavior, role projections, import behavior and shipped HTML rendering. The inference service in these checks is a local mock. Exact test totals and deployment results are reported in the iteration's GitHub Actions run and conversation after completion.

Next priority: design a versioned evaluation manifest with explicit corpus partitions, reference-label provenance and eligibility rules before calculating task sensitivity or field-level F1. The pilot team must agree the annotation protocol, source rights and representative evaluation material. Model-run metadata alone does not solve train/test leakage, independence of reviewers or regulatory ICSR validity.
