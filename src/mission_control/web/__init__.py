"""
Web interface for Mission Control System.
"""

from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import routes

app = FastAPI(title="Mission Control Dashboard")
BASE_DIR = Path(__file__).parent.parent.parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR.mkdir(exist_ok=True, parents=True)
TEMPLATES_DIR.mkdir(exist_ok=True, parents=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


def datetimeformat(value, format="%Y-%m-%d %H:%M:%S"):
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return value.strftime(format)


templates.env.filters["datetimeformat"] = datetimeformat
app.include_router(routes.router)
__all__ = ["app"]
