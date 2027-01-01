"""Optional local read-only API for the sample dashboard."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from dashboard import DB, build, current_runs, history, render, run_count


def create_app(db=DB):
    """Use one history file for startup, the preview and both JSON routes."""
    @asynccontextmanager
    async def lifespan(app):
        build(db)
        yield

    app = FastAPI(title="PATCHWISE demo", lifespan=lifespan)

    @app.get("/health")
    def health():
        """Count all saved comparisons, excluding the working copy."""
        return {"status": "ok", "runs": run_count(db)}

    @app.get("/api/runs")
    def runs():
        """Return the 20 most recent saved examples, newest first."""
        return history(db)

    @app.get("/", response_class=HTMLResponse)
    def index():
        """Refresh the working copy without writing it to history."""
        return render(current_runs(db))

    return app


app = create_app()
