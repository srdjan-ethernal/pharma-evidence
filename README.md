# Pharma Evidence 0.1

Research prototype for evidence-linked pharmacovigilance literature review. It is not clinically validated or a production pharmacovigilance system. All five bundled examples are fictional, including their descriptions of medicines and events. They are not publications, patient reports, or medical evidence.

## Open the demo immediately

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

## First workflow

1. Open a fictional example from **Literatura**.
2. **Prikaži demo podatke** restores its authored reference annotations; it does not run AI.
3. Click a citation to locate it in the source. Select source text and use **Poveži citat** to attach it to a field.
4. Edit fields, select category P/S/N, enter a reviewer name and check the review confirmation.
5. Save a draft or approve. An approved record must be reopened before edits.
6. Export approved records as CSV, or the workspace as JSON.

Actual papers may be added by pasting text or loading TXT/MD/PDF when the appropriate processing rights exist. Newly uploaded documents are never given fabricated AI annotations. Without a configured model, review and annotation are manual.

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

## Browser-only demo

The `dist/` directory is also a standalone static app. Serve it over HTTP rather than opening `index.html` via `file://`. In this mode, data is saved only in this browser's localStorage, PDF extraction and live model processing are unavailable. There is no shared database, user authentication, or server-side audit trail. Do not treat browser storage as a reliable archive.

The local server uses SQLite for documents, version snapshots and activity history. Neither mode provides verified user identities, production authorization, immutable regulatory records, electronic signatures or validated regulatory submissions. There is no MedDRA integration. CSV contains approved records only, with citations and explicit synthetic-data labels; CSV formula injection is escaped. JSON backup export is included; backup import/restore UI is not yet implemented.

## Tests

```powershell
node --test tests/core.test.mjs
python -m unittest discover -s backend -p test_server.py -v
```

Tests cover source quotes, approval prerequisites, immutable source text, stale writes, reopening and version snapshots, CSV protection, loopback origin restrictions and an adapter contract using a **mock** endpoint. They do not measure actual MedGemma performance.

## Next development stage

- Confirm the academic protocol, source rights and annotated evaluation corpus.
- Run and evaluate an actual MedGemma server on approved material.
- Add verified multiuser identities and roles before collaborative clinical-data use.
- Implement independent annotation, adjudication, frozen test partitions and measured quality metrics.
- Add licensed terminology, monitored source ingestion and qualified downstream integrations only after validation.

The 12-week pilot plan shown in the UI is a proposal. Partnership with the faculty and model performance have not been established.

## GitHub Pages

The `docs/` directory contains the self-contained browser demo. In repository Settings → Pages, select **Deploy from a branch**, then **main** and **/docs**. The static demo keeps data in the visitor's browser. It does not run the Python server or MedGemma. No real patient data, model tokens, local database, or private business documents are included in this repository.
