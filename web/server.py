"""Local UI plus read-only resource tools exposed through FastAPI."""

import hashlib
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .store import ProjectStore
from scripts.experiment_paths import canonical_experiment


ROOT = Path(__file__).resolve().parents[1]
STATIC = Path(__file__).resolve().parent / "static"
logger = logging.getLogger("analects.ui")


class PassageRequest(BaseModel):
    ids: list[str]


def create_app(root=ROOT):
    store = ProjectStore(root)
    corpus_sha256 = hashlib.sha256((Path(root) / "data/splits/discovery.jsonl").read_bytes()).hexdigest()
    app = FastAPI(title="Analects Lexicon Agent: Data and Tool API", version="1.1.0",
                  description="Browse saved bilingual entries and Agent traces. Search and retrieve construction-set passages. Read-only; no model calls or evaluation writes.")
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    def checked(function, *args):
        try:
            return function(*args)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/health", summary="Check service status")
    def health():
        return {"status": "ok", "read_only": True, "model_calls_enabled": False,
                "construction_corpus_sha256": corpus_sha256}

    @app.get("/api/catalog", summary="List experiments, methods and saved runs")
    def catalog():
        return store.catalog()

    @app.get("/api/evaluation", summary="Read the main experiment's human scores")
    def evaluation():
        return store.evaluation()

    @app.get("/api/entry", summary="Read a saved lexical entry")
    def entry(word: str, experiment: str = "main_30_chars", method: str = "qwen_direct", run_id: str | None = None):
        logger.info("lookup experiment=%s method=%s word=%s", experiment, method, word)
        return checked(store.entry, word, canonical_experiment(experiment), method, run_id)

    @app.get("/api/trace", summary="Read an Agent retrieval and revision trace")
    def trace(word: str, experiment: str = "main_30_chars", method: str = "qwen_agent_1rev", run_id: str | None = None):
        return checked(store.trace, word, canonical_experiment(experiment), method, run_id)

    @app.get("/api/tools/search_corpus", tags=["Construction corpus tools"], summary="Search construction-set passages")
    def search_corpus(word: str, limit: int = Query(default=8, ge=1, le=349)):
        """Keyword search over discovery Chinese; returns previews and IDs, not semantic judgments."""
        logger.info("search_corpus word=%s limit=%s", word, limit)
        return checked(store.search, word, limit)

    @app.post("/api/tools/get_passages", tags=["Construction corpus tools"], summary="Retrieve complete bilingual passages")
    def get_passages(request: PassageRequest):
        """Read up to eight bilingual discovery chapters. Dev/test IDs are rejected."""
        logger.info("get_passages count=%s", len(request.ids))
        return {"source_split": "discovery", "passages": checked(store.passages, request.ids)}

    return app
