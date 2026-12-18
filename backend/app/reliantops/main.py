"""Minimal API entry point for ReliantOps."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

UI_DIR = Path(__file__).resolve().parents[3] / "ui"

app = FastAPI(title="ReliantOps", version="0.1.0")


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return a lightweight health status."""
    return {"status": "ok"}


if UI_DIR.is_dir():
    app.mount("/ui", StaticFiles(directory=UI_DIR, html=True), name="ui")

    @app.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        """Send visitors of the root URL to the UI."""
        return RedirectResponse("/ui/")