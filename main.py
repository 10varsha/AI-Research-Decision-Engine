from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from agents import orchestrate_analysis
from openai_client import OpenAIConfigError, get_ai_provider, get_openai_client
from schemas import AnalysisRequest, AnalysisResponse, RecentRun
from storage import get_recent_runs, init_db, save_run

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Research to Decision Engine")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
templates.env.cache_size = 0
templates.env.cache.clear()


@app.on_event("startup")
async def startup_event() -> None:
    init_db()
    logger.info("Application started")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request},
    )


@app.get("/api/runs/recent", response_model=list[RecentRun])
async def recent_runs() -> list[RecentRun]:
    return get_recent_runs()


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    try:
        provider = get_ai_provider()
        client = get_openai_client() if provider == "openai" else None
        response = await orchestrate_analysis(client, request, provider)
        save_run(response)
        return response
    except OpenAIConfigError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Unexpected analysis failure")
        raise HTTPException(status_code=500, detail="Unexpected server error.") from exc
