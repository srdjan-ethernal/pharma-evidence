# Pharma Evidence research and development log

## 2026-12-26 — synthetic recovery evidence for account/session rollback

Baseline inspected: main `2bbaa177d2be80c242d6c1967d7472ad587e1bce`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the current tree. README, previous findings, backup tests and account/management code were reread. A fresh source copy was byte-verified against the pinned Git tree; prior databases/work were preserved.

Primary technical guidance checked on 2026-12-26: [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), Session Expiration/Logout and Reauthentication After Risk Events, requires server-side invalidation and discusses credential-change reauthentication. It does not certify this prototype or prescribe this project's database recovery procedure. The new project evidence below turns the previous snapshot-state warning into an executable regression rather than repeating the backup API finding.

Added one isolated integration test: create four temporary role accounts and random in-memory credentials, invoke the actual backup CLI as a subprocess, reopen its temporary output using Store/Accounts, and compare all document/revision/audit/account/session rows. Logout and account disabling after the snapshot remain effective in the source but are absent from the recovered copy; old unexpired sessions are accepted there. Password rotation in the recovered fixture revokes the old sessions, rejects old passwords and retains IDs/roles for new logins. CLI output is checked for absence of the generated credentials/tokens/CSRF values. The temporary databases are closed/removed; no working database or real account is used.

README records this bounded evidence and a proposed recovery step: reconcile account activation with current authorization, disable accounts that must remain disabled, renew credentials/sessions for authorized users and verify in isolation before exposure. Test success does not justify reactivating formerly disabled people. No runtime/authentication, backup, restore, browser, model or dependency behavior changed; no operational database was restored or exposed.

Targeted and full local suites, demo sync, UTF-8/whitespace and relative links are checked before separate-branch CI, expected-SHA non-forced main update and Pages confirmation. These are synthetic component/CLI results using an artificial clock, not authenticated-browser or restored-server acceptance. No database, token, password or private evidence is published.

Next priority: approved isolated operational recovery drill with independently retained authorization/retention records, then actual B01–B14 and M01–M04 in their authorized environments. Private corpus, annotation/reference decisions and MedGemma validation remain unresolved. Do not treat SQLite integrity or this regression as proof of institutional readiness.

## 2026-12-26 — local full-database snapshot before recovery acceptance

Baseline inspected: main `b8e1d6216119d3040457a3fbc2b993b1872fc9af`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the current tree. README, previous results, acceptance worksheet and existing persistence/import code were reread. A separate current source copy was byte-verified against the pinned Git tree; prior data/work were preserved.

New primary technical sources checked on 2026-12-26: [Python sqlite3.Connection.backup](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup) supports copying while other clients access the database; [SQLite's backup documentation](https://www.sqlite.org/backup.html) explains consistent snapshots and that concurrent writes can restart copying. This addresses a specific operational gap: additive JSON import does not retain full revisions/audit/account history, and the Store uses WAL. No claim of a fixed snapshot-start timestamp or complete recovery follows.

Added opt-in local `backend/db_backup.py`: existing read-only source, exclusive new output with private POSIX creation mode, standard SQLite backup API, progress budget and destination integrity check. Source/sidecar destinations and existing files are rejected. Failures are reported without dumping rows; a new partial output may remain. No automatic restore, database replacement, encryption, remote call or source-record mutation was added. README explains private storage, filesystem assumptions, partial files and recovery of old account/session state. Runtime/adapter and static UI versions remain unchanged.

Four temporary-fixture tests cover preserved document/revision/audit rows, committed live-WAL data versus an uncommitted write, snapshot independence, invalid/missing input, path collisions/sidecars and an expired backup budget. No working user database, real account or patient material is read or backed up. Only code/tests/docs are candidates for publication; no generated database is included. Targeted and full suites plus demo sync are checked locally, followed by separate-branch CI before expected-SHA, non-forced main update and Pages confirmation.

Limits/next priority: an integrity result does not establish application restore, source authenticity, data completeness at an agreed cutoff, access policy or clinical validity. Agree private storage/retention and an isolated recovery drill, including old-session handling, before departmental use. Browser B01–B14, model-service M01–M04 and private corpus/reference decisions remain open; do not substitute this utility test for their acceptance evidence.

## 2026-12-26 — calibrate mention versus drug-event relation

Baseline inspected: main `c053a9a7eb6a19716986eef0bb70ce56fe7b2788`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the current tree. README, prior results and pilot protocol were reread. A fresh isolated source copy was byte-verified against the pinned Git tree; previous data/work were preserved.

New-to-project primary reading on 2026-12-26: [Henry et al., JAMIA 2020, DOI 10.1093/jamia/ocz166](https://pubmed.ncbi.nlm.nih.gov/31584655/), organizer-authored n2c2 abstract. It separates concept extraction, relation classification and end-to-end evaluation, and identifies particular difficulty for ADEs and reasons where local context is insufficient. This is an established study, not a new 2026 publication or MedGemma result. PMC/publisher full-text routes were unavailable; detailed annotation rules, dataset examples and performance figures from search snippets were not adopted. No restricted corpus was downloaded.

Practical improvement: draft protocol 0.3 adds four explicitly fictional calibration examples for indication versus suspected reaction, different drug roles for one event, separate people and negation/time. Reviewers are asked to retain context and distinguish author-stated relations from inferred causality. Proposed private calibration notes separate mentions from relations without adding application categories or claiming independent field/span references. The document-level category decision still needs the complete source and agreed scope. This makes an existing protocol concern reviewable without inventing an automated causal classifier.

Only the protocol and this log changed. No runtime, prompt, model, dependency, scorer or benchmark change was justified. Local checks cover UTF-8, whitespace, relative links and unchanged demo synchronization. Existing full CI must pass on a separate branch before expected-SHA, non-forced main update and Pages confirmation; no new local runtime tests, real annotation, model inference or browser/service acceptance is claimed.

Next priority: departmental review of these examples and independent field/span/linking rules on authorized material; a saved quote match alone cannot validate the relation. Private corpus/source-fidelity decisions, selected-server M01–M04 and account-browser B01–B14 remain open. Avoid treating a document-level P label as a patient count or confirmed drug-event relation.

## 2026-12-26 — MedGemma terminology retrieval is a separate evaluation task

Baseline inspected: main `4dedfeb376190011d761eb0b585723d2fc88a7f0`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the current tree. README, previous findings and current pilot boundaries were reread. A fresh isolated source copy was byte-verified against the pinned Git tree; prior work/data were preserved.

New primary evidence checked on 2026-12-26: [Wada et al., BioHealth Informatics, DOI 10.67261/bhi.oa.2026-0005](https://www.jstage.jst.go.jp/article/bhi/1/1/1_oa.2026-0005/_html/-char/en), available 2026-09-17. Methods define Japanese call-center query generation for MedDRA/J LLT retrieval, comparing MedGemma 4B/27B with adapted/distilled models. Routine codes supplied references; span references were unavailable. Discussion/Conclusion distinguish rank quality from top-20 recall: the distilled model retained nDCG performance under the study's criterion but lost recall, particularly for special situations. Data/weights have access restrictions; single-institution generalizability is unresolved. No study performance number is transferred to this platform.

Project interpretation: this supports treating an eventual terminology-search assistant as a separate product task, not evidence for P/S/N/U screening, six-field citation extraction, Serbian-language validity or MedGemma 2 compatibility. A coding benchmark would need authorized terminology/version, independent reference codes, a fixed retriever and separately specified ranking/coverage and expert-review endpoints. A code label cannot substitute for a field/span reference. These are proposed study requirements, not implemented features or an approved departmental plan.

Decision: no justified runtime, prompt, sampling, dependency, model-selection or scorer change. Keep the current pilot focused on source-faithful document review and category references; do not add distillation, a retriever or licensed terminology from this paper alone. No restricted dataset/weights were fetched, no authors contacted and no model/coding experiment run. A separate candidate medRxiv full-text route was inaccessible, so its search snippets were not treated as substantive evidence.

Only this log changed. Local verification covers UTF-8, whitespace, relative links and unchanged demo build. Existing full CI must pass on a separate branch before expected-SHA, non-forced main update and Pages confirmation; no new local runtime tests or browser/model acceptance is claimed.

Next priority: agree the private corpus, source-fidelity responsibilities and independent field-reference design, then selected-server M01–M04 and account-browser B01–B14. Revisit terminology support only after explicit scope, licensing and outcome decisions. Descriptive reviewer agreement remains distinct from model accuracy.

## 2026-12-26 — controlled rejection of model JSON parser-depth failures

Baseline inspected: main `d5ccdf854088bb948203c2631f1d5625ad629506`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the current tree. README, previous results, model decoder and contract tests were reread. A fresh source copy was byte-verified against the pinned Git tree, preserving previous work/data.

Primary sources checked on 2026-12-26: [Python exception documentation](https://docs.python.org/3/library/exceptions.html#RecursionError) identifies RecursionError as a RuntimeError, not ValueError; [RFC 8259 section 9](https://www.rfc-editor.org/rfc/rfc8259.html#section-9) permits implementation nesting limits. The new evidence is a reproduced application failure, separate from the earlier duplicate-member policy: a fictional 10,000-level array in either response layer escaped the adapter's validation handling despite remaining below its byte cap. The new test errored on both baseline paths. An earlier 2,000-level probe was accepted locally; no portable depth threshold is inferred from the configured Python recursion limit.

Bounded fix: adapter `0.6.3` converts RecursionError at the shared model JSON decoder into ValueError, using existing safe validation responses in both layers. It does not raise interpreter limits, implement a custom parser, impose a new fixed depth threshold, change the prompt or inference settings, retry requests or add dependencies. Historical manifests retain their versions. This is error handling, not complete CPU/memory isolation or a claim about observed MedGemma output quality.

One new loopback-mock regression exercises both response layers. The existing real-HTTP API test also checks both failures preserve the saved document/run, revision count and audit count. Fixtures contain only invented material; no model server or patient data was used. Targeted and full local suites plus demo synchronization are checked before separate-branch CI, an expected-SHA non-forced main update and Pages confirmation. Actual browser/service acceptance remains unperformed.

Next priority remains authorized selected-server M01–M04 and account-browser B01–B14, plus departmental retrieval, source-fidelity and reference-label decisions. Retain malformed-output evidence privately when actual service tests become available; do not infer model integration or clinical validation from mock robustness checks.

## 2026-12-25 — PDF extraction fidelity before independent annotation

Baseline inspected: main `f495cf4be2d4ebff04989cc15582c8426c465d6f`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the current tree. README, research history, pilot/evaluation requirements, PDF handler and import flow were reread. A fresh source copy was byte-verified against the pinned Git tree, preserving previous data/work.

New primary source checked on 2026-12-25: [pypdf 6.21.0 extraction documentation](https://pypdf.readthedocs.io/en/6.21.0/user/extract-text.html) describes layout/table/whitespace ambiguities, absent image extraction and possible errors in existing OCR layers. This documented version is within the declared `>=5.0,<7.0` range; no installed version, corpus behavior or upgrade suitability is inferred. No dependency or extraction mode was changed.

Code finding: the handler joins page text, checks total length and returns a page count; import can then create a document. Those checks cannot establish that all visually relevant content survived. The model's substring citation check operates on that saved text, not the original PDF. A new automatic empty-page rejection would also reject legitimate blank pages and miss other corruption, so no unsupported heuristic was added.

Bounded improvement: draft pilot protocol 0.2 adds a proposed manual PDF-fidelity prerequisite with private source/version/tool context, exact inspected pages, layout/negation/unit/table checks, explicit incomplete-review status and controlled new-document handling for corrected text. README links to it. The procedure is not software-enforced or faculty-approved; no actual PDF corpus was inspected and no extraction/model quality metric was measured. Runtime, adapter and static-demo behavior are unchanged.

Local checks cover UTF-8, whitespace, relative Markdown files/section link and generated-demo synchronization. Existing full CI must pass on a separate branch before expected-SHA, non-forced main publication and Pages confirmation; no new local runtime tests, browser acceptance or OCR execution is claimed.

Next priority: agree retrieval/sampling and source-fidelity responsibilities plus field-reference rules with the department, then retain a privately reviewed initial corpus. M01–M04 selected-server and B01–B14 account-browser acceptance remain open. Future extraction code should follow observed authorized fixtures and agreed requirements rather than an unvalidated quality threshold.

## 2026-12-25 — record retrieval and selection before corpus freezing

Baseline inspected: main `b070a1f2c42375a795d9a10ccf360b541492307a`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the current tree. README, previous results, pilot/source procedures and evaluation requirements were reread. An isolated source copy was byte-verified against the pinned Git tree, preserving prior work and data.

New primary findings checked on 2026-12-25: [NLM training](https://www.nlm.nih.gov/oet/ed/pubmed/mesh/mod02/01-100.html) describes exported query history including automatic mappings and execution context. The [PubMed User Guide](https://pubmed.ncbi.nlm.nih.gov/help/), updated 2026-09-30, describes session-dependent settings/history expiry and standard 10,000-record display/export limits. These details make a URL or result count insufficient for the project's proposed retrieval record. PRISMA-S publisher/PMC full-text routes were unavailable here; their search snippets were not used as substantive evidence or a compliance basis.

Project finding: source-status checks and the corpus CLI operate on already selected records, without documenting how the search yielded that selection. Added SEARCH_RECORD.md, a blank Serbian private-copy worksheet for exact entered/translated queries, filters/date fields, times, export completeness, sampling decisions, exclusions and local-ID links. README/protocol link to it. This is a manual proposed procedure, not a validated search strategy, application gate, search service or new scoring method. No corpus search, patient query, paper download or model inference was performed; no regulatory-search or systematic-review completeness is claimed. Runtime and adapter versions remain unchanged.

Local verification is limited to UTF-8, whitespace, relative Markdown targets and unchanged demo synchronization; existing full CI must pass on a separate branch before expected-SHA, non-forced main update and Pages confirmation. No new runtime tests or model/browser acceptance results are claimed.

Next priority: departmental agreement on search scope, sampling and field-reference rules, with a privately retained first retrieval record before freezing a real corpus. Selected-server M01–M04 and account-browser B01–B14 remain NOT RUN; they require their authorized environments. Do not add retrieval automation or performance claims until those requirements and source rights are agreed.

## 2026-12-25 — reject ambiguous model JSON before saving analysis

Baseline inspected: main `02c6c65d9bea46cf1d20f07b6ad8b2c4fef36a26`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, research log, adapter/provenance and tests were reread. A separate source copy was byte-verified against the pinned Git tree; previous checkouts and data were preserved. No concurrent iteration was started.

New verified technical findings: [RFC 8259 sections 4 and 6](https://www.rfc-editor.org/rfc/rfc8259.html) recommend unique object names, describe varying receiver behavior for duplicates, and exclude NaN/Infinity numeric literals. [Python's official JSON documentation](https://docs.python.org/3/library/json.html#standard-compliance-and-interoperability) confirms its defaults accept those literals and retain the last duplicate value; `object_pairs_hook` and `parse_constant` allow stricter handling. Inspection found both model-response decoding stages used those defaults. A duplicate category or evidence quote could therefore be silently resolved before source checks. No actual provider response or clinical/model error rate was observed.

Engineering decision: adapter `0.6.2` rejects duplicate decoded names at every object depth, and the three nonstandard numeric literal tokens, in both envelope and generated content. Duplicate rejection is our explicit interoperability policy, not a claim that RFC grammar categorically bans duplicates. It covers escaped-equivalent names and unused metadata too. This is not complete schema, numeric-range or semantic validation; quoted words remain accepted. Existing finish-reason, size and citation checks remain. No prompt, inference parameters, model selection, retry, schema migration or frontend change was made; historical manifests are unchanged.

Regression coverage uses fictional loopback responses: conflicting categories, escaped names, nested evidence/field duplicates, envelope model/choices/finish-reason duplicates, and each numeric literal in both layers. The real HTTP API regression checks every rejection leaves the previous document/run, revision count and audit count unchanged. Ordinary JSON, repeated names in separate objects, and quoted literal words remain compatible. Local verification passed: 47 Node tests, 69 Python tests, JavaScript syntax, generated-demo synchronization and relative Markdown links. The same full CI must pass on a separate branch before expected-SHA, non-forced main publication and Pages confirmation. These checks do not run actual MedGemma or establish clinical validity.

Next priority: selected-server contract tests M01–M04 including malformed responses, completion and token/context behavior, after authorized configuration and corpus decisions. Browser B01–B14 and departmental field-reference/protocol approval remain open. Static Pages remains synthetic; local `--auth` is not public production hosting.

## 2026-12-25 — directly observed public static-demo smoke check

Baseline inspected: main `731cf0c16d345c398adb3dd497c6de91c3459cc2`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, research log and acceptance worksheet were reread. The source copy was byte-verified against the pinned tree, preserving previous checkouts/data.

New evidence: public Pages interactions were observed in cloud Chrome, separately from the previously denied loopback route. Five synthetic records and model-unconnected notices rendered; the report showed zero assessed pairs without an agreement score; the no-demo cohort showed zero records; cancelling unsaved-rationale navigation retained fictional draft text. The temporary draft was then discarded without submission, and the report restored to all five records. No stored records were reset and no CSV export, backend request, login or model inference was tested. Details and limits are retained as D01–D04 in [AUTH_UAT.md](AUTH_UAT.md), without passing authenticated B01–B14 or service M01–M04.

New primary guidance consulted on 2026-12-25: [W3C WCAG 2.2 Understanding Status Messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html). It distinguishes status feedback from context-changing dialogs. This informs test scope only; accessibility-tree observations are not a screen-reader or conformance audit.

Decision: no demonstrated runtime defect in these bounded interactions, so no code change. Only the worksheet and this log changed. Local checks cover UTF-8, whitespace, Markdown targets and unchanged demo build. Existing full CI must pass on a separate branch before expected-SHA, non-forced main update and Pages confirmation. No clinical/model-performance result is inferred from UI success.

Next priority remains actual local-account B01–B14 and selected-server M01–M04 after authorized setup, plus departmental protocol/reference decisions. A public static demonstration cannot supply those acceptance results. Repeat this smoke check after relevant UI changes; broaden it only for specific unresolved concerns or agreed usability requirements.

## 2026-12-25 — selected-server repeatability acceptance plan

Baseline inspected: main `aaea0cb20595c7626fc2ad059c17fe5a674b2594`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, prior results, pilot/browser protocol and provenance code were reread. An isolated copy was verified against the remote tree, preserving previous checkouts/data. The denied browser route was not retried.

New primary source checked on 2026-12-25: [vLLM reproducibility guidance](https://docs.vllm.ai/en/latest/usage/reproducibility/) says reproducibility is not guaranteed by default, distinguishes online/offline controls and conditions it on hardware/runtime version. No performance or clinical claim follows; this source does not establish the behavior of the user's eventual serving engine.

The existing provenance already states that input/prompt digests do not prove deterministic execution. The useful next step is concrete acceptance work rather than another client parameter: added proposed M01–M04 service cases in [AUTH_UAT.md](AUTH_UAT.md) for sequential repetition, concurrent load, restart and request/output limits. All remain NOT RUN, separately from browser B01–B14. Repeat counts and tolerances require prior agreement; category, field and evidence differences are retained with failures and deployment details, without calling agreement accuracy. No model endpoint, sampling setting, runtime flag, retry or benchmark scorer was added.

Only two documentation files changed. Local checks cover UTF-8, whitespace, relative links and unchanged demo build; existing full CI must pass on a separate branch before an expected-SHA, non-forced main update and Pages confirmation. Actual model inference, browser acceptance and scientific evaluation were not executed.

Next priority: agree and retain a private deployment/protocol record, then execute M01–M04 on an authorized configured service and B01–B14 in an authorized browser environment. Keep corpus/reference decisions separate; do not pool changed deployments or infer field accuracy from repeated outputs. Additional code should follow demonstrated failures or agreed requirements.

## 2026-12-25 — task-specific extraction baseline; no runtime change

Baseline inspected: main `c894638669ec1b4f73ba53a70f550013ed466ed2`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, prior findings, pilot protocol, evaluation guide and provenance code were reread. An isolated source copy was verified against the remote tree; existing data/checkouts were preserved. No attempt was made to bypass the previously denied browser route.

New primary evidence: [Zhang et al., Drug Safety, 12 December 2026, DOI 10.1007/s40264-026-01759-2](https://pubmed.ncbi.nlm.nih.gov/43179434/), author abstract and availability declarations inspected on 2026-12-25. They describe 829 ICSR narratives and 17 entity types; task-trained BERT had higher overall F1 than the two evaluated LLMs. Their FAERS expert annotations are not public and are subject to restrictions. The publisher full-text/PDF routes were inaccessible here, so detailed methodological claims from search snippets were not used. This limited reading does not establish comparative MedGemma performance or suitability for Serbian literature.

Project inference/proposal: a future extraction experiment should compare the chosen generative checkpoint with a task-specific baseline on the same independently annotated, authorized local corpus, retaining source splits and per-field errors. This is an experimental design option, not an instruction to substitute a provider or a claim that BERT will win locally. Existing category references are not field/span references; the six application fields and P/S/N/U cannot be treated as the paper's entity-label task. No study annotations were obtained, no authors contacted, and no corpus was downloaded.

Decision: no justified runtime, model-setting, scoring or deployment change in this iteration. The practical gate remains an agreed field-reference/annotation protocol and authorized material, together with selected-server contract tests and browser B01–B14. Do not build a scorer that labels current human-corrected fields as independent reference truth, or assume a paper's accessible abstract grants dataset access. The existing category workflow and synthetic Pages demo are preserved.

Only this research log changed. Local checks cover UTF-8, Markdown links/whitespace and unchanged demo build; the existing full CI must pass on a separate branch before expected-SHA, non-forced main publication and Pages confirmation. No new local runtime tests, actual inference, field benchmark or clinical validation is claimed.

## 2026-12-25 — reject explicitly abnormal model completions

Baseline inspected: main `5c33d78b290e131dc48b094b5c6d8e698af1587c`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. README, prior findings, adapter, provenance and relevant tests were reread from the pinned commit; a fresh source copy was verified against its Git tree. Existing data/checkouts were preserved. The denied browser route was not retried.

New vendor finding checked on 2026-12-25: Google's [current model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card) now describes MedGemma 2 with E4B and 26B MoE variants, separately from earlier cards. Its benchmark sampling guidance differs from this app's fixed settings. The [setup guide](https://developers.google.com/health-ai-developer-foundations/medgemma/get-started) distinguishes deployment/runtime options. This is not a compatibility test or pharmacovigilance validation; no checkpoint, settings, runtime, paid service or weights were changed. An eventual selected checkpoint must be separately tested.

New technical source: [vLLM engine documentation](https://docs.vllm.ai/en/latest/api/vllm/v1/engine/#vllm.v1.engine.FinishReason) distinguishes normal stop from length-limited termination, among other reasons. Project inspection confirmed that input above 60,000 characters is already rejected without slicing, but the adapter ignored output finish reasons. Thus parseable JSON could be accepted despite an explicitly abnormal termination signal.

Bounded implementation: adapter `0.6.1` rejects an explicit non-stop first-choice reason before any successful manifest/store update. Missing/null reasons remain compatible with legacy endpoints, without claiming completion was verified. No automatic retry, tool execution, budget increase, schema migration or frontend change was added. Provider signals remain untrusted and a normal stop does not prove factual correctness, context coverage or clinical validity. New version metadata distinguishes future runs from old adapter behavior; historical runs are not retroactively certified.

Two new focused tests cover abnormal reasons and normal/legacy compatibility using a loopback mock. The existing real-HTTP API test now checks that malformed and abnormal responses leave the saved document/run, revision count and audit count unchanged. All fixtures are fictional. Full Node/Python suites and demo sync are checked locally and on a separate branch before expected-SHA, non-forced main publication and Pages confirmation. No actual MedGemma inference or browser acceptance was performed.

Next priority: actual selected-server contract tests, including finish reasons and token/context behavior, after authorized configuration and corpus decisions. Departmental protocol review and browser B01–B14 remain open. Do not raise budgets or advertise a new model integration from vendor documentation alone.

## 2026-12-25 — external benchmark claims need section-level consistency checks

Baseline inspected: main `854f7e5cbf89d800b45cc0001658348998f9c59d`, successful CI/Pages, no open issues/PRs or active workflows returned, and no AGENTS.md in the remote tree. Current README, protocol, source-check procedure, evaluation guide and previous findings were reread. A fresh isolated source copy was verified against the pinned Git tree; prior checkouts and data were preserved. The denied browser route was not retried.

New primary-source finding: the [Horilyk and Levytska paper](https://pharmed.zsmu.edu.ua/article/view/366907) has a cross-language recall discrepancy, confirmed in the PDF's first-page image and Table 2. Exact locations are recorded in SOURCE_CHECKS.md. Its cause remains unresolved; no retraction or misconduct is inferred.

Additional primary reading: [Li et al. (27 June 2024)](https://www.frontiersin.org/journals/drug-safety-and-regulation/articles/10.3389/fdsfr.2024.1379260/full), Methods 2.1–2.2, evaluates binary chlorine-safety abstract screening with varying examples across repeated runs; that experiment is not a test of six-field extraction or this project's categories. No benchmark number from either paper is transferred to MedGemma. Some other candidate full-text pages were inaccessible, so their search-result performance claims were not used as evidence.

Decision: no runtime or scoring change is justified. Added a bounded section to [SOURCE_CHECKS.md](SOURCE_CHECKS.md) requiring cross-section/language consistency, explicit scope/denominators and an unresolved hold rather than selective citation. This is a proposed manual review rule; it reuses existing worksheet statuses and does not imply completed source-status screening, automated enforcement or faculty approval. No real study data, model inference, external contact or private material was used.

Validation is limited locally to Markdown targets, UTF-8, whitespace and unchanged demo build; the existing full CI must pass on a separate branch before an expected-SHA, non-forced main update and Pages confirmation. No new tests, clinical acceptance threshold or model-performance percentages are added. Next priority remains departmental protocol review and actual browser evidence B01–B14; a later model study must separately define category and field-reference outcomes before selecting an evaluation corpus or comparing models.

## 2026-12-25 — provider-specific source-status register

Baseline inspected: main `d0b15d41e76d6821ed72f95320408a9aee9117cf`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, protocol, evaluation guide, source and earlier findings were reread; an isolated source copy was verified against the remote Git tree. The denied browser route was not retried, and existing data/checkouts were preserved.

New primary sources checked on 2026-12-25: [Crossref Crossmark](https://www.crossref.org/documentation/crossmark/) cautions that its presence is not a guarantee; [NLM's linked-citation policy](https://www.nlm.nih.gov/bsd/policy/errata.html) describes correction/retraction and other links; [Crossref retrieval documentation](https://www.crossref.org/documentation/retrieve-metadata/) describes deposited/enriched metadata and logging of anonymous API requests. These findings support recording scope, timing and evidence rather than a global verified flag. No actual publication was screened in this iteration.

The prior protocol requested a private source register but supplied no reusable worksheet. Added [SOURCE_CHECKS.md](SOURCE_CHECKS.md), a header-only CSV template and two clearly fictional example rows with no real DOI/PMID. Proposed statuses distinguish not checked, unavailable, inconclusive, update found and no update found in one provider at a specific time. Manual eligibility/hold decisions are separate from P/S/N/U, and an update does not silently delete prior annotations. The worksheet is not imported/enforced by the app or evaluation CLIs. No runtime, database or demo content changed.

Local checks cover CSV shape, empty template, explicit synthetic examples, ID/back-reference consistency, UTF-8, Markdown targets and generated-demo sync. Existing CI must pass on a separate branch before expected-SHA non-forced main publication and Pages confirmation. No new test suite or live bibliographic requests were added. Private populated registers/evidence must stay outside the repository; the files do not prove permissions, source reliability, anonymity or completed checks.

Next priority: review the protocol and worksheet with the pilot team, retain decisions privately, and execute actual browser cases B01–B14 in an authorized environment. Only then apply agreed source checks to an authorized corpus. Automated provider integration should wait for an agreed data-sharing policy and demonstrated need; no model or clinical-validation claim is supported here.

## 2026-12-25 — draft annotation protocol for departmental review

Baseline inspected: main `01a507184a18683718a10e7eb0cb840313a27667`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, research log, browser worksheet, evaluation guide and category/pilot code were read from the pinned remote version. An isolated source copy was verified against the current Git tree; existing workspaces/data were preserved. The blocked browser route was not retried.

New primary findings checked on 2026-12-25: [EMA's current GVP page](https://www.ema.europa.eu/en/human-regulatory-overview/post-authorisation/pharmacovigilance-post-authorisation/good-pharmacovigilance-practices-gvp) calls for considering newer ICH guidance during GVP updates. The [official final ICH E2D(R1)](https://ich.org/wp-content/uploads/2026/10/ICH_E2DR1_Step4_FinalGuideline_2025_0819.pdf), adopted 15 September 2025, sections 2.2/4.2, provides context for separating literature screening, case requirements and duplicate/follow-up information. This does not determine Serbian obligations or faculty participation. No new model capability is asserted.

Project gap: prior work called for agreed reference rules but had no reviewable protocol document. Added [PILOT_PROTOCOL.md](PILOT_PROTOCOL.md), a clearly unapproved Serbian draft. All category rules, calibration examples, sampling choices and workflow gates are proposals requiring departmental review. It defines a document-level unit, separates P from regulatory validity, handles inaccessible text and U, proposes blinded A/B work and adjudication, and explicitly keeps unresolved adjudications outside freeze eligibility with a disclosed selection ledger. It maps manual source/protocol records to current tool limitations rather than claiming new schema fields or automated regulatory checks.

Only documentation changed; no runtime behavior, model integration, database or test fixtures were changed. Local checks cover relative Markdown targets, UTF-8, whitespace and unchanged generated demo. Existing full CI is required on a separate branch before an expected-SHA, non-forced main update; exact Actions/Pages outcomes are reported at completion. No clinical data, private protocol approvals or personal signatures are published.

Next priority: department review of scope/category examples and unresolved-record handling, plus actual browser evidence B01–B14 before accepting the local workflow. Until those external decisions/evidence exist, keep real-data and model-performance claims pending; further code changes should address a demonstrated gap rather than manufacture acceptance evidence.

## 2026-12-25 — reject late results from a cleared client session

Baseline inspected: main `bb5190a34dd54d21db42a4459ce841ebe22c20c8`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. Current README, prior findings, source and browser worksheet were retrieved from that SHA; an isolated source copy was byte-verified against the remote Git tree. Existing workspaces and databases were preserved. The previously denied browser route was not retried or bypassed.

New primary sources checked on 2026-12-25: [WHATWG Fetch Standard, fetch/abort algorithms](https://fetch.spec.whatwg.org/#fetch-method) and [W3C File API editor's draft, Blob text/arrayBuffer](https://w3c.github.io/FileAPI/#dom-blob-text). Fetch distinguishes response-promise completion from body processing; rejecting an already fulfilled promise is ineffective. File reads are asynchronous promises. These are web-platform mechanics, not evidence of pharmacovigilance suitability or a new MedGemma capability.

Source finding and engineering inference: `api()` could return a response after `clearAccount()` and allow its caller to refill cleared state; an old 401 could clear a later login. TXT/PDF local reads similarly had no session-bound completion check. Added a memory-only generation counter advanced by cleanup, checked after API JSON decoding and before status handling, plus guards around local import reads. No new dependencies, persistence or server authorization behavior were introduced. Already-sent requests may still commit; this change discards obsolete client results and does not claim cancellation, transactional rollback or complete cross-tab protection.

Five focused Node VM regressions delay response/body/old-401 delivery and TXT/PDF reads, using the shipped HTML, simulated DOM/fetch and fictional fixtures. Existing Node/Python suites, JS syntax and generated HTML synchronization are run before branch publication; exact counts and deployment results are retained in Actions and the completion report. No private data, accounts, model requests or browser evidence were produced. All actual-browser worksheet cases remain NOT RUN; [AUTH_UAT.md](AUTH_UAT.md) adds B14 and scope limits.

Next priority: actual browser evidence for B01–B14, including multi-profile sessions and Back/forward behavior. Before departmental data collection, agree the annotation protocol and authorized corpus; browser regression success would still not establish model accuracy or clinical validity.

## 2026-12-25 — blocked browser attempt and external-dialog session cleanup

Baseline inspected: main `ab6d9035facbdecba1ecc6afdd2a87714c741849`, successful CI/Pages, no open issues/PRs or active workflow returned, and no AGENTS.md in the remote tree. README, source, acceptance worksheet and prior results were read from a fresh pinned cloud copy. Existing checkouts/databases were untouched.

New primary source for this iteration: [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), sections on sensitive-content caching and client defenses, checked on 2026-12-25. It recommends `no-store` for sensitive session responses and cautions that browser-close handlers cannot replace server expiration. The API already sends `no-store`; no duplicate cache-header change was needed. No new MedGemma performance claim or repeated vendor finding is presented.

The planned authenticated browser walkthrough was blocked before page inspection: cloud navigation to the temporary loopback server failed, then browser URL policy denied inspection. The server was stopped and its temporary directory cleaned. No bypass was attempted. All browser cases remain NOT RUN; [AUTH_UAT.md](AUTH_UAT.md) records the attempt and required follow-up.

Verified source finding: import and confirmation dialogs sit outside `#app`, but `clearAccount()` previously cleared only workspace state/root rendering. Engineering response: reset the import form and file/rights selection, clear dialog messages and prior toast, close both dialogs and cancel a pending confirmation on session cleanup. This is a bounded client UI fix inferred from source, not an observed browser exploit or clinical requirement. It does not prove memory erasure, browser-history safety or cancellation of already-running asynchronous operations.

Three regression cases execute the generated HTML in a Node VM with a simulated DOM, testing logout, 401 and the registered session timer; pending confirmation must resolve false. Full Node/Python suites, JS syntax and standalone build synchronization are checked before branch publication. Exact totals and deployment outcomes are recorded in Actions and the completion report. No real patient data, model inference or persistent credentials were used or exported.

Next priority: complete B01–B13 with actual browser evidence in an authorized local environment; separately check late network/file-read completion across session changes. Departmental annotation protocol, authorized representative corpus and actual MedGemma validation remain prerequisites for a research pilot beyond this synthetic demonstration.

## 2026-12-25 — temporary authenticated HTTP rehearsal and browser worksheet

Baseline inspected: main `b8484640c583fb354262c0027fa651ea3695d596`, successful CI/Pages, no open issues or active workflow returned and no AGENTS.md in the remote tree. README, source and prior rehearsal results were reread from an isolated pinned cloud copy. The unavailable desktop and existing databases/checkouts are not used.

Primary source consulted on 2026-12-25: [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html). It distinguishes successful authentication from permission to perform each operation and recommends per-request enforcement with unit/integration checks. Engineering response: exercise actual local login/cookies/CSRF/role gates and session revocation through separate HTTP cookie jars, rather than treating the previous simulated-identity component rehearsal as authentication evidence.

Added `backend/auth_rehearsal.py`: create an isolated temporary authenticated loopback server, four temporary accounts with random in-memory passwords, and synthetic source records. Checks cover login/cookie attributes, anonymous/role/CSRF denials, server-bound actor identities, stale/locked votes, peer-content projections, pairing/adjudication, preserved new rounds and logout followed by replay of the revoked cookie. The output includes only check names/scope flags; no credentials, source content or persistent account/database exports. No model endpoint is contacted. Two tests exercise the real command plus summary preservation.

Added [AUTH_UAT.md](AUTH_UAT.md) with reproducible setup and twelve manual browser cases. Every browser case is explicitly NOT RUN; HTTP checks cannot validate browser storage, unsaved-form confirmation, Back/forward handling or actual visual behavior. This is not a security certification or clinical study, and it does not establish institutional identity. Existing production limitations remain.

Next priority: execute the browser worksheet in a controlled synthetic-only local session and record actual browser evidence, resolving any failures before calling that workflow accepted. Departmental protocol, authorized corpus, public-network deployment controls and actual MedGemma task validation remain separate prerequisites.

## 2026-12-25 — repeatable synthetic component-and-CLI rehearsal

Baseline inspected: main `027431286953b653898e9d61283a540b2613eb6b`, with successful CI/Pages and no open issues or active workflow returned. Current README, source, evaluation guide and prior research results were reread from a pinned remote source copy; no project AGENTS.md was present. The unavailable desktop is not used; the isolated cloud source copy does not touch existing checkouts or user databases.

The [official Google MedGemma setup guide](https://developers.google.com/health-ai-developer-foundations/medgemma/get-started), rechecked on 2026-12-25, distinguishes model deployment and task-specific adaptation/evaluation from cookbook starting points. No new vendor benchmark claim is made here. The practical gap was that the local corpus/matching/policy CLIs had separate tests but no single operator-facing way to exercise their artifact handoffs.

Added `backend/rehearsal.py` and [REHEARSAL.md](REHEARSAL.md). The command seeds only the five bundled fictional documents into temporary SQLite storage, supplies simulated role-bound A/B/adjudication claims, freezes/verifies the reference export through the actual CLIs, writes the fixture policy, and uses a loopback mock through the existing adapter/store components for four outputs. It then invokes the real matching/reporting CLIs and asserts five total, four matched, three decided, one U and one missing output. Coverage 3/5 and an insufficient-coverage status are scripted expected outcomes, not model-performance results.

The rehearsal exports nine clearly described local artifacts into a new directory only. No model weights, real accounts/passwords, patient records, model credentials or working database are used. It explicitly does not test browser behavior or login; simulated identity claims are not authenticated accounts. Synthetic processing uses the core mock adapter path, while the live application retains its separate authored-demo handling. Temporary storage/service cleanup and refusal to overwrite existing output are tested. Failures may leave partial outputs, and completion requires the summary marker.

Two new integration tests cover the complete component/CLI chain, snapshot verification, preserved synthetic flags, coverage counts, scope flags, absence of exported SQLite files and existing-output preservation. Full existing tests and the standalone build check run before publication. Exact test totals and CI/Pages outcomes are reported with completion.

Next priority: use this rehearsal for an operator walkthrough, then define acceptance checks for the actual authenticated browser workflow and departmental protocol. Actual model evaluation still requires an authorized representative corpus, agreed reference rules and a separately managed model deployment. No scientific or institutional readiness is inferred from software rehearsal success.

## 2026-12-25 — corpus-bound descriptive reporting policy

Baseline inspected: main `9eb3ebbf8e32b7b41a51d6f84da6e2d6bdda5b01`, successful CI/Pages and no open issues or active workflow returned. README, evaluation guide and prior results were reread. The desktop was unavailable; current sources were retrieved into an isolated cloud copy, preserving all user checkouts and databases. No project AGENTS.md was found in the remote tree.

New primary source consulted on 2026-12-25: [FDA Statistical Guidance on Reporting Results from Studies Evaluating Diagnostic Tests](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/statistical-guidance-reporting-results-studies-evaluating-diagnostic-tests-guidance-industry-and-fda), issued March 13, 2007. Its reporting and statistically-inappropriate-practices sections caution against dropping equivocal outcomes and overstating performance when the comparator is not an established reference standard. This is methodological context by analogy, not a claim that the guidance governs this research workspace or that its annotations are a diagnostic reference standard.

Engineering inference: before adding performance percentages, make partition selection, category grouping and coverage rules explicit, tied to the frozen corpus, and retain every selected record in descriptive accounting. Added `backend/evaluation_policy.py` with a fully specified policy, canonical manifest binding, coverage numerator/denominator, 3-by-5 category counts and grouped counts that retain U and MISSING columns. No sensitivity/specificity/F1/accuracy is computed. A coverage status is not a model-quality result, and an empty partition cannot pass. The policy is operator-declared, not evidence of prior specification, faculty approval or scientific adequacy.

Eight new tests cover U/missing denominator accounting, alternative explicit mappings, empty partitions, invalid/unbound policies, all fifteen category cells, aggregate privacy and exclusive CLI output. Fixtures are fictional; full backend/interface suites and the standalone check run before publication. No actual MedGemma inference or real patient/publication data was processed. Outputs remain sensitive and unsigned.

Next priority: agree and retain an academic protocol/policy, then exercise the complete export/freeze/match/report workflow on representative authorized material. Before adding category-performance statistics, document the interpretation and quality of reference labels and sampling; field F1 still requires independent field annotations. A synthetic end-to-end operator rehearsal can establish usability but cannot replace those scientific steps.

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
