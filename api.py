"""Optional local read-only API for the sample dashboard."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from dashboard import build, history, render, current_runs


@asynccontextmanager
async def lifespan(app):
    build()
    yield


app = FastAPI(title="PATCHWISE demo", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "runs": len(history())}


@app.get("/api/runs")
def runs():
    return history()


@app.get("/", response_class=HTMLResponse)
def index():
    return render(current_runs())
