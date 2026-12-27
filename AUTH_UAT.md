# Authenticated HTTP rehearsal and browser acceptance worksheet

## Automated local HTTP check

From the repository root:

```text
python backend/auth_rehearsal.py
```

Optionally save the sanitized summary to a **new** file in an existing private directory:

```text
python backend/auth_rehearsal.py --output data/auth-summary-001.json
```

The command creates its own temporary SQLite database, seeds only the five bundled fictional examples, binds a new authenticated server to `127.0.0.1` on an ephemeral port and creates four temporary accounts. Each account has an independently generated password held only in the process. HTTP clients use separate cookie jars and bypass HTTP proxies for these loopback requests. There is no configurable remote target, working-database argument or model request. The temporary server/store are closed and the temporary directory is removed when the check finishes. No passwords, CSRF values, cookies, source bodies or account IDs are included in the summary. Do not use this tool to create persistent user accounts; its accounts disappear after execution.

The script checks real login/session handling, HttpOnly/SameSite/path cookie attributes, role restrictions, missing-CSRF rejection, caller-supplied actor replacement, locked/stale submissions, withholding of peer/working fields, A/B pairing, adjudication, coordinator round restart and logout revocation including replay of the previous cookie. It also verifies that pilot decisions do not approve or reclassify the main record and that the prior round is archived but hidden again from a reviewer during a new incomplete round. These are bounded acceptance checks, not a penetration test, proof of all possible authorization properties or a security certification.

Successful output lists passed check names and explicitly records `authenticatedHttpTested: true`, `browserTested: false`, `realModelUsed: false`, `clinicalValidation: false`, `persistentAccountsCreated: false` and `credentialsExported: false`. Failure returns a nonzero status; no success summary is saved. An existing output file is never overwritten. A storage failure while writing a new summary can leave an incomplete file, which must not be treated as a completed result.

## Manual browser session — not yet executed by this worksheet

Use a separate fresh **synthetic-only** database, with four accounts administered locally. This is a manual operator procedure, not evidence that the browser cases below already passed. Pick a new directory name for each attempt:

```text
python -c "from pathlib import Path; Path('data/browser-uat-001').mkdir(parents=True, exist_ok=False)"
python backend/manage_users.py --db data/browser-uat-001/uat.sqlite3 add coordinator --name "UAT Coordinator" --role coordinator
python backend/manage_users.py --db data/browser-uat-001/uat.sqlite3 add reviewer-a --name "UAT Reviewer A" --role reviewer-a
python backend/manage_users.py --db data/browser-uat-001/uat.sqlite3 add reviewer-b --name "UAT Reviewer B" --role reviewer-b
python backend/manage_users.py --db data/browser-uat-001/uat.sqlite3 add adjudicator --name "UAT Adjudicator" --role adjudicator
python backend/server.py --db data/browser-uat-001/uat.sqlite3 --port 8766 --auth
```

Choose passwords through the hidden interactive prompts; none are supplied here. Account labels do not establish institutional identity. Run the following cases using separate browser profiles for each role. Sharing one normal browser profile shares cookies across tabs and does not provide independent role sessions. Open `http://127.0.0.1:8766`; GitHub Pages cannot perform this authenticated workflow. Use only the bundled synthetic examples and keep model processing unconfigured.

Record application commit, browser/version, local setup, operator, date, actual result and evidence for each case. Keep evidence private and exclude passwords, cookie values and tokens. The initial status of every row below is **NOT RUN**.

| Case | Action | Expected behavior | Status |
| --- | --- | --- | --- |
| B01 | Open the account-mode app without login; then log in for each role | Login view first; account label and role match the chosen account | NOT RUN |
| B02 | Inspect navigation as A, B and adjudicator | Pilot work only; coordinator reports, audit and document management are absent | NOT RUN |
| B03 | Submit A on one synthetic record; inspect the same record as B/adjudicator | No A rationale/category before both submissions; source stays readable | NOT RUN |
| B04 | Submit B and compare the pair | Both submitted categories/rationales become visible; submitted votes remain locked | NOT RUN |
| B05 | Adjudicate as the third account | Final category/reason shown; main record is not automatically approved or reclassified | NOT RUN |
| B06 | Open a new round as coordinator and revisit as B | Previous round preserved for coordinator; peer/history contents withheld during the new incomplete round | NOT RUN |
| B07 | Enter an unsubmitted rationale, then change document or navigate away | Confirmation precedes loss of unsaved text; cancel retains the form | NOT RUN |
| B08 | Use session refresh with an unsubmitted form | Session activity renewed without discarding that form; absolute lifetime unchanged | NOT RUN |
| B09 | Log out, use browser Back/refresh, then access a private API | Login view/private API denial; no restoration of the authenticated workspace from browser demo cache | NOT RUN |
| B10 | Inspect browser storage for the isolated account-mode session | No authenticated source records, passwords or session tokens written by the app into localStorage | NOT RUN |
| B11 | Simulate API unavailability during startup and refresh | Service-unavailable state; prior browser-demo records do not open as an authenticated fallback | NOT RUN |
| B12 | Visit the report as coordinator, select a cohort and export its aggregate CSV | Counts/selection match; CSV excludes document text and reviewer names; export is logged | NOT RUN |
| B13 | As coordinator, fill the import dialog (including a file); let the session expire. Repeat with a pending confirmation and with logout/401 | Dialogs close, import fields/file/rights reset, confirmation is cancelled, and the login view is available | NOT RUN |
| B14 | Delay a document response/body, TXT read or PDF read until after expiration; repeat a delayed 401 after logging in again | Old results do not refill workspace/forms or log out the new session; a PDF whose local read finished after expiry is not uploaded | NOT RUN |

Browser Back/forward restoration, refresh, multi-profile behavior and storage inspection must be observed in the actual chosen browser; HTTP success alone cannot establish them. Earlier unit tests are supporting evidence, not a substitute for this worksheet. A failed or unobserved row remains open; never mark the full browser workflow accepted based only on the automated script.

## Attempt record — 2026-12-25

Application baseline: `ab6d9035facbdecba1ecc6afdd2a87714c741849`. The cloud source copy was used to start a temporary authenticated loopback server on port 18765 with four temporary role accounts and bundled fictional records. No model was configured. The cloud Chrome navigation returned `ERR_CONNECTION_REFUSED`; subsequent inspection was denied by browser URL policy. No page DOM, screenshots, browser version, storage inspection or role workflow was obtained. The service was stopped and temporary storage was removed; no credentials or database are published. No alternative network route was attempted.

Outcome: **BLOCKED before B01**. Every browser case remains NOT RUN, including the newly added B13. This is an environment/access limitation, not an observed application UI failure or a passed UAT.

Separate source review found that import/confirmation dialogs live outside `#app`: replacing the workspace with the login view did not reset or close them. The session cleanup now resets the import form (including file selection and rights checkbox), clears dialog messages/old toast, closes both dialogs and cancels a pending confirmation. Three Node VM regression cases exercise shipped HTML handlers for logout, a 401 response and the actual registered client timeout callback, using a simulated DOM. They do not establish real browser rendering, Back/forward-cache behavior, cancellation of in-flight operations or secure erasure from browser/process memory.

Next action: run B01–B14 in an authorized local browser setup; retain private evidence and resolve failures before accepting the workflow.

## Separate asynchronous regression check — 2026-12-25

Starting from `bb5190a34dd54d21db42a4459ce841ebe22c20c8`, source review identified late API results and file reads that could outlive `clearAccount()`. The client now increments a memory-only session generation on cleanup, rejects API results from an earlier generation after JSON decoding (before status handling), and checks local file reads before applying text or uploading PDF bytes. Text selection also must still match the selected file. A stale import error does not replace the new session's form message.

Five additional Node VM cases delay response delivery, body decoding, a 401 until after a new login, text-file completion and PDF-byte completion. They use synthetic fixtures and a simulated DOM/fetch; they are supporting regression evidence, not browser acceptance. **B01–B14 remain NOT RUN.** Requests already sent can still finish on the server; the generation check discards client results rather than cancelling network traffic, revoking a cookie or reversing saved work. It does not establish cross-tab account synchronization, Back/forward-cache safety or secure memory erasure. Server role, CSRF, expiry and version checks remain authoritative.

## Proposed selected-model service checks — NOT RUN

These are separate **service** cases, not evidence that browser B01–B14 passed. Do not execute them against an arbitrary endpoint. First agree the authorized deployment, checkpoint/revision, quantization, runtime version, hardware, tokenizer/chat template, generation defaults/overrides, context/output limits and permitted data flow. Use approved fictional inputs for operational checks; scientific evaluation later needs its own authorized references. No model service has been configured or tested by this worksheet.

New technical rationale checked on 2026-12-25: [vLLM reproducibility documentation](https://docs.vllm.ai/en/latest/usage/reproducibility/) distinguishes offline and online controls and limits its reproducibility conditions to the same hardware/version. This applies to that runtime, not all possible serving engines. Client `temperature=0`, identical source/prompt digests and operator-supplied runtime labels do not establish deterministic execution.

Before running these cases, specify the number of repeats, workloads, restart procedure, acceptable variability and error handling in the private protocol. There is no universal repeat count or pass threshold supplied here. Record a private deployment/configuration reference, date, request/run IDs, source/prompt digests, finish reasons when supplied, errors, elapsed time and retained output evidence. Preserve unsuccessful attempts and all repetitions; do not select a favorable run. Keep endpoint credentials, private hostnames and raw clinical material out of the public repository and run labels. Current app manifests do not capture every server setting; retain the additional deployment record separately.

| Case | Proposed action | Evidence to assess | Status |
| --- | --- | --- | --- |
| M00 | Before repeatability testing, send one approved fictional extraction request through the chosen server and the actual app adapter | Final-answer JSON arrives as a string in `choices[0].message.content`; inspect parsed category/fields, citation filtering, warnings and finish reason against the fictional input; record failures too | NOT RUN |
| M01 | Repeat the same fictional input and exact request settings sequentially on the same deployment | Response validity, category/field/evidence differences, failures and finish reasons across all repeats | NOT RUN |
| M02 | Repeat that input while other approved fictional requests run concurrently; retain the workload description | Whether batching/load changes outputs or failure/latency behavior relative to M01 | NOT RUN |
| M03 | Restart the same service with the retained checkpoint/configuration on the same hardware, then repeat M01 | Restart procedure, effective settings and observed differences; no automatic equivalence assumed | NOT RUN |
| M04 | Exercise approved near-limit and over-limit inputs and output-budget exhaustion | Clear errors or explicitly accounted results; no silent source truncation; previous saved analysis preserved on rejected output | NOT RUN |

Compare categories, each of the six field values and their literal evidence separately; whole-JSON byte equality can change merely because of key order/formatting. Distinguish structured content changes from formatting, but keep the original private output evidence. Response agreement is a repeatability observation, **not accuracy or clinical validity**. `stop` is not proof of completeness; missing finish reasons remain unknown. Mock tests support adapter behavior only and cannot establish M01–M04 for a real engine.

For a different checkpoint, runtime, quantization, template, hardware or server default, retain a new deployment version and reassess comparability before pooling results. Do not toggle runtime flags or change sampling automatically from documentation: support, performance costs and actual behavior must be checked on the chosen installation. No such configuration changes are implemented here.

### Version-specific response contract before M01

Primary source checked 27 December 2026: Google's [current model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card) describes MedGemma 2; separate cards cover [1.5](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1.5) and [1](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1). The MedGemma 2 Best Practices section distinguishes thinking-mode output from the final answer, and its direct-generation example parses the response before reading final content. This does not specify the behavior of an arbitrary OpenAI-compatible server. No release is newly announced by this worksheet and no compatibility is established.

Proposed M00 preparation: privately retain the exact checkpoint/revision, relevant card URL/access date, serving engine/parser, chat-template revision, effective thinking-mode setting and how the server supplies final content. The application reads a final JSON string from `choices[0].message.content`; it does not parse raw reasoning-channel output, run tool calls or execute generated code. A raw prefix before JSON will fail its JSON parser rather than be extracted automatically. Test the actual server-to-adapter boundary; a successful direct Transformers example or model-name label is insufficient.

Keep reasoning content out of annotation fields, reviewer rationales and the public repository. Record only the sanitized response-shape outcome and a private evidence reference for M00. Do not add automatic prefix stripping or change sampling/template settings merely to match vendor examples: agree a deployment version and reassess it on authorized fictional inputs first. This proposal changes no adapter behavior and M00 remains NOT RUN. Passing it would support interoperability for the examined configuration, not semantic correctness, repeatability or clinical validity.

## Separate public static-demo browser observation — 2026-12-25

Observed public URL: `https://srdjan-ethernal.github.io/pharma-evidence/`; repository baseline `731cf0c16d345c398adb3dd497c6de91c3459cc2`, with its successful Pages deployment. Cloud Chrome was used; the browser version was not captured. The page displayed application version 0.6.0, five explicitly fictional records, browser-only storage and an unconnected MedGemma model. These are live page observations, not a cryptographic attestation of asset bytes or a full browser compatibility test.

| Static-demo case | Observed result | Scope outcome |
| --- | --- | --- |
| D01 — initial page | Five source rows explicitly marked synthetic; model-unconnected and research-use notices visible | OBSERVED AS EXPECTED |
| D02 — report before assessments | Five selected records, zero complete pairs, zero adjudications, all sixteen matrix cells zero; no fabricated agreement percentage | OBSERVED AS EXPECTED |
| D03 — empty cohort | Selecting “Bez demo oznake” produced zero selected records and an empty queue; no agreement score; returning to all records restored five | OBSERVED AS EXPECTED |
| D04 — unsubmitted draft navigation | Typed fictional text in the rationale without submitting; navigating to report opened a confirmation; Cancel returned to the same form with text retained. A second navigation confirmed disposal of only that temporary draft and returned to the report | OBSERVED AS EXPECTED |

No votes, adjudications, imported records, downloads, exports, logins, model requests or user-account changes were performed. No existing stored records were reset. The report was left showing all five synthetic records. No screenshot artifact, screen-reader output, browser storage inspection, reload persistence, keyboard-only audit, visual/responsive audit or end-to-end CSV verification is claimed.

**This does not pass B01–B14 or M01–M04.** D04 supports only the static manual-name demonstration of unsaved-form cancellation; authenticated roles, cookies, expiry and backend behavior were not exercised. The previously denied local browser route was not accessed or bypassed.

The [W3C explanation of WCAG 2.2 status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html), consulted on 2026-12-25, distinguishes status feedback from context-changing dialogs. The browser accessibility observations above do not establish screen-reader behavior or WCAG conformance. Actual assistive-technology testing remains a separate usability activity; no accessibility defect or compliance result is inferred here.

## Separate repeated-citation browser observation — 2026-12-27

Observed the public Pages demo using cloud Chrome against repository baseline `4d90e85fa30dd28be3b4d36bb4ba0c24f5a02238`, with successful CI/Pages. Browser version was not captured. The UI showed 0.6.0, five synthetic records and no connected model. These are direct UI observations, not asset-byte attestation or authenticated acceptance.

In PE-001, selected the word `narrative` from the source by double-click, then linked it to the additional-context field. This is only an intentionally short formatting/control citation, not support for a clinical claim. Entered two fictional control strings into that field and the note without pressing Save or approval. Inspected the following:

| Static-demo case | Directly observed result | Scope outcome |
| --- | --- | --- |
| D05 — repeated occurrence navigation | Initial status 1 of 3 with Previous disabled; Next displayed 2 of 3 then 3 of 3 with Next disabled; Previous returned to 2 of 3 with the corresponding surrounding source text | OBSERVED AS EXPECTED |
| D06 — reset and unique citation | Opening the existing unique drug citation reported one occurrence with no occurrence navigation; reopening the short citation reset to 1 of 3 | OBSERVED AS EXPECTED |
| D07 — form retention during citation navigation | Both fictional field/note strings remained visible after occurrence changes and reset | OBSERVED AS EXPECTED |
| D08 — return to document | After navigating to Literature and reopening PE-001, citation highlighting was reset; draft values remained and document version was 2 | OBSERVED, CONSISTENT WITH AUTOSAVE |

The ordinary review page saves a dirty draft on navigation (`navigate`/`saveDoc`); it differs from the pilot assessment's discard-confirmation flow. Do not describe this test as discarding an unsaved draft or as proving navigation never saves. Cleanup cleared the control note and used the selected record's **Prikaži demo podatke** confirmation to restore its authored reference fields/category. Final UI showed original field values/citations, empty note, unchanged review status and version 4. Local timestamps/history changed; no workspace reset or record deletion was used. Five records and zero approvals remained.

No source text, repository assets or remote backend were changed. No account login, pilot vote/adjudication, import, export/download or model request occurred. Missing/overlapping citations, reload persistence, storage inspection, screen-reader behavior, other browsers and B01–B14/M00–M04 were not tested. Screenshots were viewed during interaction but no screenshot artifact or browser-version evidence is retained by this worksheet.

Primary context newly examined 27 December 2026: [W3C Web Annotation Data Model, 4.2.4–4.2.5](https://www.w3.org/TR/annotation-model/#text-quote-selector) describes prefix/suffix disambiguation and position selectors, including sensitivity to source changes. This is technical context for a possible future anchored-annotation design, not evidence that the app implements that standard or that an occurrence proves semantic support. The current quote-only schema and temporary display navigation are unchanged; no anchor migration is proposed by these observations.

Next browser priority remains B01–B14 in an authorized local account-mode setup; this static check cannot pass those cases. Independently agreed source/reference calibration and a selected-model service are still required for scientific evaluation.

## Prototype limitations

The authorization-check rationale follows [OWASP's Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), especially per-request checks and integration testing. This prototype still lacks institutional SSO, public-network TLS deployment and clinical validation. Local HTTP cookies intentionally lack `Secure`; do not expose this loopback research server as a public service. The automated checks create no actual model outputs and evaluate no MedGemma capability.
