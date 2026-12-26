# Supporting notes: local lexicon UI and read-only tool API

Current installation and startup instructions are in the [main README](../../README.md#open-the-read-only-interface). This guide is retained for endpoint details.

The local interface can be used before every model run and human assessment is finished. It reads saved artifacts, makes no model calls, requires no API key and does not write evaluation answers or scores.

## Start

From the project root:

```bash
python3 -m pip install -r requirements.txt
python3 scripts/run_ui.py
```

The script starts at port 8000, automatically tries the next port if occupied, and opens the default browser once the service is ready. The terminal prints the actual page and API documentation URLs. Keep that terminal open; press Ctrl+C to stop the service. Ollama need not be running for artifact browsing. To choose another starting port:

```bash
python3 scripts/run_ui.py --port 8001
```

Use `--no-browser` to start the service without opening a browser. Re-running the script starts another local service on the next available port; it does not stop or replace a service already running.

The service binds to localhost only. This is a local demonstration, not a public internet deployment.

## What the page does

1. Choose the current `main_30_chars` experiment or `pilot_2_chars` (道 and 信). The Main Experiment and Pilot Experiment are displayed separately.
2. Select a character, or enter its simplified/traditional equivalent. Out-of-scope words are reported as not included; there is no automatic new generation.
3. Switch between E1 GPT-5 direct, E2 Qwen direct, E3 Qwen fixed retrieval and E4 Qwen Agent with at most one revision. Unsaved conditions show a pending/partial state. The method cards count characters with saved entries, while the run dropdown shows that individual run's saved/planned count.
4. By default, the page chooses the latest saved run containing the character for that experiment/method. The actual run ID is shown and can be changed explicitly. Selection never uses scores.
5. Inspect the saved Chinese/English definitions and original review status. Neither the UI nor a valid citation marks an unreviewed definition correct.
6. Recorded citations/retrieval context and independent corpus browsing are separate views. Direct generation is not assigned evidence it never used. Fixed-retrieval chapters are not presented as per-sense alignments.
7. Agent traces show actual saved calls, viewed/new chapter IDs, step-wise drafts where available, token counts, recorded times and stopping reasons. Maximum revisions are not reported as actual revisions. The root page defaults to English. Select **中文** for a Chinese interface (`/?lang=zh`); **English** switches back. Chinese mode initially folds English definitions and translations into expandable sections. Language switching preserves the selected experiment, character and run; saved content remains verbatim and is not translated by a model.
8. Use **Refresh runs** after a batch writes more results. Reloading does not alter any output or human CSV. JSON export downloads the displayed original entry to the browser.

The pilot experiment also has a separate **Historical pilot record** section for the saved two-revision setting. This record is excluded from the four main method tabs. Its artifacts and scores are preserved; no rerun is required. GPT-5 remains pending until an actual saved run exists.

The assets are local HTML/CSS/JavaScript with no external frontend dependency. The API reads discovery chapters, target lists and saved run artifacts; it does not read dev/test texts or human reference meanings. Human annotation/scoring remains in the existing CSV workflow.

## Tool API

Interactive endpoint documentation is at `http://127.0.0.1:8000/docs`; the machine-readable schema is `/openapi.json`.

| Endpoint | Function |
|---|---|
| `GET /api/health` | Check the local read-only service |
| `GET /api/catalog` | Target lists, methods and available saved runs |
| `GET /api/entry?word=問&experiment=main_30_chars&method=qwen_direct` | Saved entry and its recorded context; optional `run_id` selects a catalogued run |
| `GET /api/trace?word=道&experiment=pilot_2_chars&method=qwen_agent_1rev` | Saved Agent steps and drafts |
| `GET /api/tools/search_corpus?word=問&limit=8` | Exact-character discovery search, ordered by chapter ID, returning IDs and previews |
| `POST /api/tools/get_passages` with `{"ids":["LY01.01"]}` | Up to eight complete discovery pairs; unknown or dev/test IDs are rejected |

Example:

```bash
curl 'http://127.0.0.1:8000/api/tools/search_corpus?word=%E5%95%8F&limit=8'
curl -X POST http://127.0.0.1:8000/api/tools/get_passages \
  -H 'Content-Type: application/json' -d '{"ids":["LY01.01"]}'
```

These are deployed local HTTP resource tools. The existing batch Agent still uses its original in-process Python tool harness; its prompts, budgets and behavior were not silently changed to HTTP calls. No claim is made that this read-only UI performs live Agent construction. Tool requests appear in the server access log; the original experiment traces remain the source of model-call observability.

Implementation reference: [FastAPI static files](https://fastapi.tiangolo.com/tutorial/static-files/).

## Homepage wording

The homepage welcomes users to the Analects Lexicon Agent and labels the resource a **Classical Chinese–English Lexicon**. The introduction explicitly limits the current project to *The Analects*. The phrase “compiled more than 2,000 years ago” is a broad historical description, not a claim that the text was written at one exact date or by Confucius himself. [Columbia University’s introduction](https://afe.easia.columbia.edu/main_pop/ps/ps_china-confucius-analects.htm) describes accounts of his teaching being gathered by later generations. This historical reference is not an additional corpus source; the English corpus translation remains James Legge’s.
