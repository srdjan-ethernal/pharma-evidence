# Pharma Evidence research and development log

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
