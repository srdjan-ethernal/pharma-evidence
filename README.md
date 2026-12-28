# Pharma Evidence 0.6

[SEARCH_RECORD.md](SEARCH_RECORD.md) is a proposed blank, private-copy worksheet for recording exact literature queries, platform translations, retrieval/export counts and corpus-selection decisions. Draft 0.4 adds vocabulary-version evidence and a proposed check around annual MeSH updates; existing translation and known-example checks remain. It also distinguishes publication dates from record-creation dates and records failed attempts separately from the last successful coverage. It is separate from per-publication checks; no pilot corpus search or search-completeness validation has been performed.

[SOURCE_CHECKS.md](SOURCE_CHECKS.md) supplies a proposed manual source-status procedure, a blank CSV register and explicitly fictional examples. Draft 0.3 adds a two-record PubMed check for inconsistent related-citation links; draft 0.2 covered Crossref service freshness, update direction and notice-type coverage. It records provider-specific checks without interpreting an absent update as proof of reliability. It is not an automatic retraction check or an application import format.

[PILOT_PROTOCOL.md](PILOT_PROTOCOL.md) is a Serbian-language draft for departmental discussion: proposed category rules, synthetic calibration examples, independent annotation/adjudication, unresolved-record handling and decisions required before non-synthetic data collection. Draft 0.5 distinguishes outcome, intensity and seriousness in proposed annotator training; the app has no structured seriousness assessment. It also includes a proposed private change/deviation record, linking study versions, timing, prior exposure to results and affected records. It is not an approved faculty protocol or a regulatory reporting specification.

For an isolated real-login/role/session HTTP rehearsal, run `python backend/auth_rehearsal.py`. [AUTH_UAT.md](AUTH_UAT.md) explains the temporary setup, sanitized summary and separate browser acceptance cases, all initially marked NOT RUN.

To rehearse the complete evaluation command-line workflow with fictional data and a local mock only, run `python backend/rehearsal.py --output data/rehearsal-001`. See [REHEARSAL.md](REHEARSAL.md) for expected counts, artifact descriptions and the explicit limits of this component-and-CLI check.

Offline evaluation preparation is now available through [the corpus-manifest tool](EVALUATION.md). It checks explicit partitions and account-bound current category references before any model-performance scoring. The app version and browser demonstration remain 0.6; no real model evaluation is bundled.

The offline freeze/verify, matching and policy-report tools now reject nonstandard JSON number tokens and report parser nesting-capacity failures as controlled input errors before writing output. This complements their existing duplicate-key and 8 MB checks; it does not establish annotation quality or model performance. See [input handling and compatibility limits](EVALUATION.md#json-input-handling-across-the-offline-tools).

Frozen manifest verification also preserves scalar distinctions: `true` cannot replace `1`, and integer metadata converted to `1.0` no longer passes as the original snapshot. Object-key order and formatting remain flexible. This strengthens artifact comparison without authenticating the exporter or validating the reference labels; existing app-generated manifests are unchanged.

Research prototype for evidence-linked pharmacovigilance literature review. It is not clinically validated or a production pharmacovigilance system. All five bundled examples are fictional, including their descriptions of medicines and events. They are not publications, patient reports, or medical evidence.

## Open the demo immediately

The demo interface, dialogs, browser validation, report labels and CSV headers are in English. All five bundled fictional examples are now in English, with their exact supporting quotes checked. Existing browser workspaces and imported records retain their original text, notes and history; translation does not rewrite saved annotations. An old workspace can therefore still show Serbian record content. To inspect the new bundled examples without changing existing work, use a separate browser profile/private window. The existing recorded video and research protocol documents retain their original language. JSON keys, category codes and stored records are unchanged.

Published demo: https://srdjan-ethernal.github.io/pharma-evidence/ .

Open `Pharma_Evidence_Demo.html` directly in a modern browser. This bundled file requires no installation or server and supports manual review, citation linking, approval and exports. It uses this browser's local storage. Live MedGemma and PDF extraction require the local server below.

## Run locally on Windows

Requires Python 3.10 or newer. No web framework or Node installation is required for the local application.

```powershell
.\start.ps1
```

Alternatively:

```powershell
python backend/server.py
```

Open **http://127.0.0.1:8765**. The server binds only to loopback. SQLite data is created in `data/`, excluded from source control. To choose a different port: `python backend/server.py --port 8766`.

Optional PDF text extraction:

```powershell
python -m pip install -r backend/requirements.txt
```

TXT, Markdown and pasted text do not require dependencies. PDF upload is limited to 8 MB and 150 pages. Encrypted files and scanned documents without extractable text are not supported. There is no OCR in this version. Source text is limited to 150,000 characters; model requests to 60,000 characters.

A successful PDF import does not establish complete or faithful extraction. Tables, page images and existing OCR layers need comparison with the authorized original before pilot annotation; a literal quote match checks only the saved text. [Pilot protocol section 6](PILOT_PROTOCOL.md#6-nezavisna-procena-i-usaglašavanje) proposes a private manual review record. The app does not enforce that procedure or certify extraction quality.

## First workflow

1. Open a fictional example from **Literature**.
2. **Show demo annotations** restores its authored reference annotations; it does not run AI.
3. Click a citation to locate it in the source. Select source text and use **Link quote** to attach it to a field.
4. Edit fields, select category P/S/N, enter a reviewer name and check the review confirmation.
5. Save a draft or approve. An approved record must be reopened before edits.
6. Export approved records as CSV, or the workspace as JSON.

Citation navigation reports how many exact occurrences exist in the saved text (including overlapping matches) and initially highlights the first. Use **Previous occurrence / Next occurrence** to inspect the others; the status reports the current occurrence and the controls stop at the first/last match. A repeated quote can belong to a different person or context: check the full source, or attach a longer sufficiently specific passage. Navigation is temporary, resets when a citation/document is opened or linked, and does not save or approve the record. It is a display aid, not semantic validation or a saved occurrence selector; existing annotations store the quote text only. Missing quotes are explicitly reported.

The [synthetic citation/context calibration worksheet](CITATION_CALIBRATION.md) and separate proposed coordinator key support discussion before the pilot. Five fictional cases cover repeated quotations, negation, unsupported relationships, missing source text and an update affecting a cited table. No reviewer exercise has been run; these public teaching examples are not independent evaluation references.

Actual papers may be added by pasting text or loading TXT/MD/PDF when the appropriate processing rights exist. Newly uploaded documents are never given fabricated AI annotations. Without a configured model, review and annotation are manual.

DOI duplicate keys now fold ASCII letters only, preserving non-ASCII code points and suffix punctuation. Text/title similarity keeps its existing separate heuristic. Bibliographic punctuation must be reviewed rather than silently stripped from an identifier. This is a bounded comparison helper, not a full DOI/URL parser, registration lookup or source-quality check. See [evaluation compatibility notes](EVALUATION.md#doi-comparison-and-existing-manifests) before verifying older corpus manifests.

## Connect MedGemma

The application does not download or host model weights. Run a licensed MedGemma checkpoint in a separately managed inference server exposing an OpenAI-compatible chat completions endpoint, then set:

```powershell
$env:PHARMA_MODEL_URL = 'http://127.0.0.1:8000/v1/chat/completions'
$env:PHARMA_MODEL_NAME = 'your-served-medgemma-model'
# Optional, when your inference server requires authentication:
$env:PHARMA_MODEL_TOKEN = 'your-server-token'
python backend/server.py
```

For remote inference, HTTPS is required. Review model licence terms, infrastructure, access and processing rights before sending real documents. The token is never sent to the browser. “Configured” does not mean connected or validated. A real processing request is needed to verify interoperability, and clinical/task evaluation is separate.

The adapter asks for structured fields with verbatim quotes, removes outputs whose quotes are missing from the source, and sets category U when checks fail. Quote existence is only a structural check; it does not prove that the interpretation is correct. The reviewer remains responsible for the assessment. Model failures leave the saved record unchanged; stale results cannot overwrite a concurrent edit.

Before choosing a checkpoint, review the [version-specific response-contract check M00](AUTH_UAT.md#version-specific-response-contract-before-m01). Google's generic model-card URL currently describes MedGemma 2, with separate cards for earlier versions. The app expects final-answer JSON in the server's message content; it does not parse raw reasoning channels or execute tool calls. Record the selected card and server/template settings privately and test the actual adapter boundary. M00 is proposed and NOT RUN; no model upgrade or server compatibility is claimed.

## Browser-only demo

The `dist/` directory is also a standalone static app. Serve it over HTTP rather than opening `index.html` via `file://`. In this mode, data is saved only in this browser's localStorage, PDF extraction and live model processing are unavailable. The static demo has no shared database, user authentication, or server-side audit trail. Do not treat browser storage as a reliable archive.

The local server uses SQLite for documents, version snapshots and activity history. Browser-demo names remain self-declared. The optional local account mode described below adds account-bound roles, but does not provide institutional identity proof, internet deployment controls, immutable regulatory records, electronic signatures or validated regulatory submissions. There is no MedDRA integration. CSV contains approved records only, with citations and explicit synthetic-data labels; CSV formula injection is escaped. JSON export and additive backup import are included; see the backup section below.

### Read CSV exports without changing annotation values

For pilot analysis, retain the downloaded CSV and contemporaneous JSON in a restricted project folder; work on copies. These exports have different scopes, and CSV is not a full workspace backup. The original JSON preserves current field values before CSV formula escaping; see the backup and pilot sections for recovery limits. Do not upload actual exports to this public repository or demo.

[Microsoft's Excel guidance](https://support.microsoft.com/en-us/excel/keeping-leading-zeros-and-large-numbers), checked 27 December 2026, describes automatic conversion of leading-zero identifiers, long numbers and date-like text. CSV quoting does not declare a spreadsheet column type. Proposed operator procedure:

1. Import a working CSV copy through **Data > From Text/CSV**. In the import/query editor, set identifier and annotation columns to **Text** before loading; replace any automatically inferred type conversion. Menu names depend on the Excel version.
2. Before analysis, compare column alignment, row counts and selected values with the retained originals. Include fictional formatting controls such as `00123`, `1234567890123456`, `1E10`, `MAR1`, accented text and text with commas, quotes or line breaks. These are formatting strings, not clinical examples. Record spreadsheet version, locale and import settings privately.
3. The existing CSV encoder prefixes formula-looking values with an apostrophe. A literal CSV reader may retain that added character. Keep the escaped original and distinguish it from the JSON value when comparing annotations; do not bulk-strip apostrophes or infer a reviewer edit from this prefix.
4. If values changed, reimport from the untouched export with explicit text types. Formatting already-converted cells cannot recover discarded digits. Keep derived workbooks separate; they are not application import files or frozen evaluation inputs.

This is a proposed manual check, not enforced by the app. UTF-8 BOM, quoting and formula escaping do not establish compatibility with every spreadsheet/import path. No Excel or LibreOffice acceptance test has been completed for this procedure; perform it on synthetic controls in the pilot's actual environment before handling authorized exports.

## Tests

```powershell
node --test
python -m unittest discover -s backend -p 'test_*.py' -v
```

Tests cover source quotes, approval prerequisites, immutable source text, stale writes, reopening and version snapshots, CSV protection, loopback origin restrictions and an adapter contract using a **mock** endpoint. They do not measure actual MedGemma performance.

### Local API request JSON

Request bodies reject repeated object member names (including Unicode-escape equivalents and nested members) and the unquoted tokens `NaN`, `Infinity` and `-Infinity`. A decoder nesting-capacity failure is also returned as a controlled HTTP 400 before endpoint dispatch. Invalid JSON does not write records, revisions or audit, or start model processing. Quoted strings containing those words and distinct case-sensitive keys remain valid.

The existing 12 MB request-size limit is unchanged. This is a decoding policy, not complete schema/numeric-range validation, a fixed cross-runtime nesting limit or proof of resource isolation. A standard number such as `1e999` is not a nonstandard token and is still subject to downstream validation. Model responses retain their existing decoding policy; no inference setting or adapter version changes.

### Version preconditions for local API mutations

Send the current document `version` as a JSON integer token (for example, `1`). Save, reopen, pilot and analysis requests reject booleans, decimal/exponent forms such as `1.0`/`1e0`, strings, missing/null values and stale versions with HTTP 409. The analysis route checks this before invoking a model; storage checks it again before committing a result. Rejected requests do not change the document, revisions or audit. Read the current authorized record before constructing a new request; do not automatically retry or replace its version on conflict.

This is an application contract, not a JSON-wide integer rule or proof of production concurrency controls. The browser already serializes its integer document versions in the expected form. Custom clients that sent decimal/exponent forms must use integer tokens. No saved records or database schema are migrated.

## Next development stage

- Confirm the academic protocol, source rights and annotated evaluation corpus.
- Run and evaluate an actual MedGemma server on approved material.
- Integrate institutional identity, HTTPS hosting and operational controls before collaborative clinical-data use.
- Verify annotation roles against institutional identity, and add frozen test partitions plus task-performance evaluation.
- Add licensed terminology, monitored source ingestion and qualified downstream integrations only after validation.

The 12-week pilot plan shown in the UI is a proposal. Partnership with the faculty and model performance have not been established.

## GitHub Pages

The `docs/` directory contains the self-contained browser demo. In repository Settings → Pages, select **Deploy from a branch**, then **main** and **/docs**. The static demo keeps data in the visitor's browser. It does not run the Python server or MedGemma. No real patient data, model tokens, local database, or private business documents are included in this repository.

## Version 0.2: literature workflow and backup import

[Open the live demo](https://srdjan-ethernal.github.io/pharma-evidence/) · [Watch the 48-second overview](https://srdjan-ethernal.github.io/pharma-evidence/Pharma_Evidence_Demo.mp4) (the video shows the original 0.1 interface).

Literature can be filtered by category and status, searched and sorted by entry date or title. **Next unreviewed** follows the current category/search/sort selection and skips approved records. Possible duplicates are suggested from DOI, matching source text or matching title. These are review prompts, not proof that two publications are the same. A deliberate duplicate import needs confirmation; the local API also enforces this check within its write transaction.

**Backups** exports a schema-version-1 JSON file and previews additive import from a prior file (up to 8 MB and 1,000 records). The complete file is validated before any record is inserted. A pre-existing document ID is always skipped, even when the backup contains newer annotations. Different source/title/text under the same ID is reported as a conflict and preserved without overwriting. New records retain source text, quotes, category, notes and synthetic labels, but start in review with no active reviewer or approval. The prior reviewer, status and version are kept as unverified provenance. Imported audit entries are not adopted as local history. Imported synthetic records use manual review rather than loading bundled reference annotations.

This transfers current record snapshots; it is not a full SQLite/revision-history recovery tool. Use a separately managed database backup when historical revisions are required. Browser import writes the complete merged snapshot to localStorage before switching the displayed workspace; a storage failure leaves the displayed records unchanged. The local API uses a transaction for the whole import. Browser storage and multiple-tab editing still do not provide production multiuser concurrency or a trusted audit trail.

## Local SQLite snapshot backup

The separate local command preserves the database, including revision/audit history and any account/session tables, rather than using additive JSON import. Choose an existing trusted private directory and a new output filename. Example paths below are placeholders for your authorized local files:

```text
python backend/db_backup.py --source data/pharma-evidence.sqlite3 --output data/private-backups/pilot-001.sqlite3
```

The command opens an existing source with SQLite read-only mode, uses the standard-library SQLite backup API and checks the destination with `PRAGMA integrity_check`. Existing outputs, the source and its standard SQLite sidecar paths are rejected; directories are not created automatically. The backup loop has a 30-second progress-callback budget, not a hard OS-level deadline for all I/O/integrity checking. A failure returns a nonzero status and can retain a newly created incomplete file; inspect it and select a new destination after resolving the cause. Do not mistake such a file for a completed backup.

**The output is unencrypted sensitive data.** It can contain source text, private assessments, password hashes and session/account state. Keep it outside public sharing, under approved storage, access, retention and backup controls. POSIX file creation requests mode 0600; this is not a Windows ACL or encryption policy. The tool assumes a trusted directory and does not defend against hostile path replacement, authenticate the source or attest scientific data quality.

Automated tests reopen fictional snapshots and compare saved document/revision/audit rows, and exercise a live WAL connection with an uncommitted transaction. This is not a full departmental restore acceptance test. Before any operational recovery, verify the retained backup in an isolated private environment, account for its age and preserve the current database. Recovery can restore old credentials/session-revocation state; access/session handling must be reviewed before exposing the recovered instance. This tool never replaces a working database, starts a recovered server, encrypts data or uploads a backup. Pages remains a static synthetic demo.

A separate synthetic integration regression now invokes the backup CLI, reopens its output through `Store`/`Accounts` and compares documents, revisions, audit, account and session rows. It proves that logout and account disabling performed **after** the snapshot are absent from that older copy: an otherwise unexpired saved session can be accepted there. Changing passwords in the recovered fixture revokes its old sessions and rejects the previous passwords while preserving account IDs/roles. All passwords/tokens are temporary in-memory values; the test checks that the CLI does not print them. This uses an artificial clock and account methods, not a browser, restored HTTP deployment or a real pilot database.

For an approved recovery drill, reconcile recovered account activation/roles with the current authorized list before exposure; a previously disabled account can be active in an older snapshot. Use the existing `manage_users.py --db PATH disable USERNAME` for accounts that must stay disabled, and its interactive `password USERNAME` command for authorized accounts requiring credential/session renewal. Verify old-session rejection and new access in the isolated instance before operational acceptance. The synthetic regression does not make those institutional decisions, enforce a recovery policy, or pass browser B01–B14/model-service M01–M04.

Before exposing an isolated recovered instance, a host administrator can explicitly revoke **all saved sessions in the selected existing database**:

```text
python backend/manage_users.py --db data/private-recovery/pilot.sqlite3 revoke-sessions --all
```

Run this with the recovered service stopped and verify the chosen path. `--all` is required; a missing database is rejected instead of created. Session deletion and an `auth.sessions.revoked` audit entry commit together; the output/audit detail contains a count, not tokens or user lists. Repetition with no sessions reports zero and records the action. Accounts, activation, roles, password hashes, source records and revisions remain unchanged. This does not rotate old credentials or reconcile current authorization: authorized users can still log in with their unchanged passwords. It neither cancels requests already authorized before revocation nor prevents later new logins; clients clear their workspace upon their next rejected API request or existing timeout. No new HTTP administration endpoint or Pages control is added. Filesystem access to the database is the existing local administration boundary, not institutional identity verification.

The revocation command checks expected application/account tables and required column names through a separate SQLite read-only connection **before** initializing `Store` or `Accounts`. Unrelated/empty databases, application databases without account tables, incompatible columns and non-SQLite files are rejected without initializing application schema. This preflight is specific to `revoke-sessions`; provisioning commands retain their existing behavior. It checks structural compatibility, not database authenticity, complete integrity or authorization, and assumes a trusted stable path with the service stopped. A deliberately imitated schema or path replacement between checking and opening is outside this check's guarantee.

## Build the standalone demo

Run `python scripts/build_demo.py` after changing `dist/`. It creates both the root offline HTML and `docs/index.html` from the same source. `python scripts/build_demo.py --check` verifies that committed outputs match source. CI runs this check, the shipped HTML bootstrap test, workflow unit tests and local API/storage tests. No actual MedGemma performance is measured by these checks.

## Version 0.3: paired pilot category assessments

Open **Pilot assessments** and select a document and workstation A or B. Each assessment uses source text rather than the document's working category or extracted model fields. A reviewer supplies a name, category P/S/N/U, a rationale and an explicit source-review confirmation. Submitted assessments are locked for that round. A and B must have different normalized names. After both are submitted, their categories and rationales appear together. A third, differently named reviewer records a final P/S/N category and a reason of at least 20 characters, even when the initial categories agree.

These are category assessments, not independent field-level reference annotations. The user interface withholds the other workstation's assessment before both submissions; this is not a security boundary. Names are self-declared, all saved data is readable by a person with access to the workspace, and the application does not authenticate distinct people or enforce experimental independence. Account separation and server-side access controls are required for a real blinded multiuser study.

Pilot actions do not reclassify or approve the main record. Approved records must first be reopened through the existing expert-review workflow. Pilot actions use document versions, preserve SQLite revision snapshots, and record the self-declared actor. A new round requires a named coordinator, reason and confirmation; prior rounds are archived, not overwritten. Up to 20 rounds may be archived per record in this prototype.

The dashboard shows started records, complete pairs, category disagreements and adjudicated records. Descriptive agreement is exact category agreement among current pairs where both chose P/S/N. Pairs containing U and incomplete pairs are reported separately and excluded from that percentage. No score is shown with a zero denominator. This is not model accuracy, sensitivity, F1 or a clinical validation result. **Export pilot CSV** includes active and archived rounds, rationales, final categories and synthetic labels; spreadsheet formula escaping also applies here.

JSON backup export retains the raw current pilot data inside each document, but additive backup import deliberately does not activate old pilot votes or adjudications. Keep the original JSON and pilot CSV to retain those research records. Full revision-history recovery requires a managed database backup. Tests exercise reviewer separation by name, locked submissions, version conflicts, adjudication prerequisites, preserved rounds, dashboard denominators and import behavior. They do not establish scientific independence or actual MedGemma quality.

## Version 0.4: local pilot accounts and API role enforcement

GitHub Pages remains a public, browser-only demonstration with synthetic examples. It cannot run the Python API or authenticate pilot accounts. Account mode is available in the local backend and is opt-in; ordinary startup keeps the previous single-user demonstration behavior. No real accounts, default passwords, session tokens or model credentials are shipped in source.

Create the four role accounts on the host using interactive password entry, then enable authentication:

```powershell
python backend/manage_users.py add coordinator --name "Pilot Coordinator" --role coordinator
python backend/manage_users.py add reviewer-a --name "Researcher A" --role reviewer-a
python backend/manage_users.py add reviewer-b --name "Researcher B" --role reviewer-b
python backend/manage_users.py add adjudicator --name "Researcher C" --role adjudicator
python backend/server.py --auth
```

Passwords are requested with `getpass`, must have 15-128 characters and are not command-line arguments. `manage_users.py list`, `password USERNAME` and `disable USERNAME` manage local accounts; password changes and disabling a user revoke their existing sessions. `--db PATH` may be passed before the subcommand to select another database. Use the same database with `server.py --db PATH --auth`. On Windows, `start.ps1 -Auth` also selects account mode when the local policy permits running this script.

| Role | Allowed work |
| --- | --- |
| Coordinator | Import and manage source documents, approve/reopen the main record, manage backup imports, export data, view audit history and open new pilot rounds. Coordinator access is privileged and includes all assessments. |
| Reviewer A | Submit the A assessment from the assigned account; cannot submit B, adjudicate, manage documents or read coordinator audit/export endpoints. |
| Reviewer B | Submit the B assessment from the assigned account, with the corresponding restrictions. |
| Adjudicator | Read the pair after both submissions and record the final category and rationale; cannot submit A/B or restart rounds. |

The server replaces caller-supplied reviewer names with the authenticated account label and stores the immutable account ID on each new vote and adjudication. Separate reviewer/adjudicator roles and IDs are enforced in the API. Before both current-round submissions, non-coordinator document responses omit the other assessment, previous-round assessment contents, model-extracted fields, working categories and main-review notes. This applies to read responses and the result of a pilot mutation, rather than relying on UI hiding. Source text and submission-completion flags remain visible. Once both submissions exist, the pair and prior-round assessments become visible for comparison. Coordinators are trusted administrators and may inspect all records throughout.

Legacy pilot rounds without account IDs cannot receive new account-mode votes or adjudications. A coordinator must open a fresh round; previous assessments stay archived and remain unverified historical data. Additive JSON import still does not activate pilot assessments. The account database and sessions are not included in JSON exports.

Sessions use random opaque tokens in an HttpOnly, SameSite=Strict cookie scoped to `/api`; only a digest of the session token is stored in SQLite. CSRF tokens are held in app memory and checked for authenticated mutations. Session data and authenticated documents are not written to localStorage by the account-mode client. Logout revokes the server session and clears the visible workspace. Server sessions expire after 30 minutes without requests or after 8 hours in total. The client also clears its workspace on its session timer or a 401 response. Cleanup resets the external import form/file selection, closes import/confirmation dialogs and cancels pending confirmation; actual browser acceptance remains open in [AUTH_UAT.md](AUTH_UAT.md). Late API responses and import-file reads from a cleared client session are discarded using an in-memory generation check; already-sent server mutations are not rolled back. **Extend session** renews activity without discarding an unsubmitted form; the absolute lifetime is unchanged. Login failures are limited per username and globally for the local server. Passwords use the standard-library scrypt implementation with independent salts (`N=131072, r=8, p=1`).

This is still a loopback research server bound to `127.0.0.1`, using local HTTP; its cookie is not marked Secure because the service does not provide TLS. It is not a public-network hosting configuration or a production identity service. Use separate browser profiles to exercise the roles locally. Institutional identity/SSO, HTTPS, deployment hardening, backup/retention controls and independent review are needed before departmental real-data operation. Account roles do not prove that distinct people are conducting a scientifically independent study. Enabling account mode does not erase pre-existing browser-demo copies; handle those separately under the study's data policy.

Implementation references: [Python hashlib.scrypt](https://docs.python.org/3/library/hashlib.html#hashlib.scrypt), [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html). These references do not constitute a compliance certification of this prototype. MedGemma integration remains unconfigured unless a separate inference server is provided.

A server-app bootstrap timeout, failed health request, or unexpected service response shows an unavailable screen without opening cached browser documents. Standalone HTML explicitly selects demo mode; an HTTP-served `dist/` with a missing (404) health endpoint also selects the documented static demo. An expired authenticated session never switches into that demo fallback.

## Version 0.5: coordinator progress report

**Pilot report** adds a coordinator work queue, cohort selection, a four-category A/B count matrix and an aggregate CSV. The report uses only the current round of each selected document; archived rounds remain in the detailed pilot CSV and are counted separately. Choose all records, synthetic examples, or records without a demo label. Absence of a synthetic label does not establish provenance or clinical validity. The stage filter affects only the work queue; summary statistics, matrix and export use the entire selected cohort. The queue is paginated in groups of 50, with previous/next controls and stage filtering; all records remain reachable. Pagination does not change summaries or exports.

Stages distinguish unstarted records, missing A, missing B, awaiting adjudication and completed rounds. Approved records that still need pilot work are flagged for reopening. In account mode, legacy current rounds lacking account IDs are listed separately and excluded from agreement and matrix counts until a coordinator starts a new round. The coordinator report is unavailable to reviewer and adjudicator accounts; their existing API projections remain in force.

Agreement is the number of matching P/S/N pairs divided by all complete P/S/N pairs. Complete pairs containing U appear in the matrix and a separate count, but are excluded from that fraction. With no eligible pairs the result is unavailable, not zero. These are descriptive reviewer-agreement counts, not model accuracy, clinical validation or proof of independent reviewers.

**Export summary CSV** exports timestamp, cohort, count definitions, stage totals, agreement numerator/denominator and all 16 matrix cells. It contains no source text, document titles/IDs, reviewer names or rationales. Counts can still be sensitive for small cohorts: this is not a guaranteed anonymous release. In backend mode export first reloads authorized workspace data; if reload fails the download is cancelled. The export request is recorded in local audit history. Browser demo data is taken from the current in-memory workspace.

Account mode remains local-only (`python backend/server.py --auth`). GitHub Pages is a static demo, and MedGemma remains unconfigured until a separate model service is supplied.

## Version 0.6: model-run provenance

Adapter provenance version `0.6.3` converts a JSON parser nesting-capacity failure into a controlled validation error in both the service envelope and generated content. Rejected responses preserve the previous document/run, revisions and audit entries. This uses the interpreter's parser capacity, not a fixed portable depth limit, and does not guarantee complete resource isolation. No recursion limit, prompt, inference parameter or retry behavior was changed.

Adapter provenance version `0.6.2` also rejects repeated JSON object names and nonstandard numeric literal tokens (`NaN`, `Infinity`, `-Infinity`) in both the service response envelope and the generated JSON content. Repeated names are checked after escape decoding at every nesting level; the adapter does not silently choose the last category or evidence quote. This is a bounded response-decoding policy, not complete schema, numeric-range or semantic validation. Quoted strings containing these words remain valid. Rejected responses preserve the previous document/run, revisions and audit entries. The prompt and request settings are unchanged; old run manifests retain their recorded versions. See the [research log](RESEARCH_LOG.md) for primary references and regression coverage.

Since adapter version `0.6.1`, a response is rejected when its first choice explicitly reports a `finish_reason` other than `stop` (including `length`, `content_filter`, tool calls or an unknown reason), even if the content is parseable JSON. The API returns a validation error and preserves the previous document/run, revisions and audit entries. It does not retry, increase the output budget or execute tools. A missing/null reason remains accepted for legacy endpoint compatibility; this means completion is unknown, not verified. A `stop` value itself does not prove semantic completeness, source coverage or correctness. Input over 60,000 characters is rejected rather than silently truncated; character limits are not token-budget checks on the deployed model server.

Successful local model requests now save an `analysisRun` alongside the document: a run UUID, UTC timestamps, elapsed duration, adapter/prompt versions, SHA-256 of the exact source text and system prompt, character count, requested model label, optional model label reported by the service and the parameters actually sent. The existing request settings remain `temperature=0` and `max_tokens=2400`; they are application settings, not a claim to reproduce vendor benchmarks. The operator can optionally declare deployment labels before starting the backend:

```powershell
$env:PHARMA_MODEL_REVISION = 'your-pinned-checkpoint-revision'
$env:PHARMA_MODEL_QUANTIZATION = 'your-deployed-precision'
$env:PHARMA_MODEL_RUNTIME = 'your-inference-runtime-and-version'
```

These labels are optional, bounded strings; missing values remain unknown. Do not put credentials, private hostnames or personal data in them. The application does not inspect the loaded weights, verify these labels or confirm that the server honored the requested parameters. The configured endpoint URL, query string, HTTP authorization headers and token are excluded from the run manifest. Source digests are identifiers, not anonymization or permission to share records.

Each run also retains the **initial result after structural citation filtering**, before manual corrections: category, fields and warnings. It does not retain the raw service response or additional service text. **Poreklo modelskog izlaza i pocetna predikcija** in expert review displays this snapshot separately from editable working fields. Ordinary client saves cannot replace the run metadata. New successful analyses replace the current run; previous successful snapshots remain in local SQLite revisions. Failed or stale analyses leave the saved document unchanged. Synthetic reference annotations never create a model run and clear any obsolete current model-run field. Earlier analyses are explicitly marked as lacking recorded configuration; metadata is not fabricated retroactively.

In account mode the coordinator may read this information; reviewer/adjudicator API projections exclude it before and after paired submissions. The existing workspace JSON export includes current run snapshots, so it may contain sensitive extracted text. Additive backup import deliberately strips supplied run metadata and predictions instead of treating them as trusted local model output. Full historical recovery still requires a managed SQLite backup.

This is a reproducibility aid, not a guarantee of deterministic inference, verified model identity, immutable records or clinical validity. No real MedGemma server is configured or evaluated by the tests. See [the research log](RESEARCH_LOG.md) for the source-backed motivation and next priority.
