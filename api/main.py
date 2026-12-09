"""
Snake API (read-only). Built with FastAPI; all database work is in queries.py.

Live: https://indian-snakes-api.vercel.app (docs at /docs). Website: https://indian-snakes.vercel.app

Run on your computer (from the repository root):
    pip3 install -r api/requirements.txt
    uvicorn api.main:app --reload
Then open http://127.0.0.1:8000/app to browse the data, or http://127.0.0.1:8000/docs to try every endpoint.

The database file defaults to snakes.db next to the api folder; set SNAKEDB_PATH to use another file.
"""
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import queries

DB_PATH = os.environ.get("SNAKEDB_PATH", str(Path(__file__).resolve().parent.parent / "snakes.db"))
con = queries.connect(DB_PATH)

ATTRIBUTION = ("Data: Indian Snake Database by Shashwat (https://github.com/Shashwat-06/indian-snake-database), "
               "CC BY-SA 4.0. Sources: see /credits.")

app = FastAPI(
    title="Indian Snake Database API",
    version="0.2",
    description=(
        "Facts about the world's snakes, with a focus on India: venom and first aid, identification, "
        "where they live, and names in Indian languages. Website: https://indian-snakes.vercel.app\n\n"
        "**Safety:** venom information is not yet checked by an expert. Anything 'Unknown' or "
        "'Probably harmless' must be treated as venomous if you are not sure which snake it was. "
        "Not medical advice.\n\n"
        "**Credit required (CC BY-SA 4.0):** if you use this data, credit *Indian Snake Database by Shashwat* "
        "with a link to https://github.com/Shashwat-06/indian-snake-database, and show the source credits "
        "from `/credits`."
    ),
    contact={"name": "Shashwat", "email": "work.shashwatojha@gmail.com",
             "url": "https://github.com/Shashwat-06/indian-snake-database"},
    license_info={"name": "Data: CC BY-SA 4.0 · Code: MIT", "url": "https://creativecommons.org/licenses/by-sa/4.0/"},
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["*"],
                   expose_headers=["X-Data-License", "X-Attribution"])


@app.middleware("http")
async def credit_headers(request, call_next):
    """Every response says how the data is licensed and who to credit."""
    response = await call_next(request)
    response.headers["X-Data-License"] = "CC-BY-SA-4.0"
    response.headers["X-Attribution"] = "Indian Snake Database by Shashwat; see /credits"
    return response

VENOM_VALUES = list(queries.VENOM_LABELS)


@app.get("/", tags=["info"])
def home():
    return {"name": "Indian Snake Database API", "version": "0.2", "docs": "/docs", "viewer": "/app",
            "credits": "/credits", "website": "https://indian-snakes.vercel.app",
            "licence": "Data CC BY-SA 4.0, code MIT", "attribution": ATTRIBUTION,
            "warning": "Not medical advice. Venom information is not yet checked by an expert.",
            **queries.stats(con)}


@app.get("/app", include_in_schema=False)
def viewer():
    """A simple web page that shows the data from this API (api/web/index.html)."""
    return FileResponse(Path(__file__).resolve().parent / "web" / "index.html")


@app.get("/snakes", tags=["snakes"])
def snakes(
    q: Optional[str] = Query(None, description="Any name: scientific, old scientific, English or an Indian language"),
    state: Optional[str] = Query(None, description="Indian state code, e.g. KL, MH, AS (see /states)"),
    venom: Optional[str] = Query(None, description="One of: " + ", ".join(VENOM_VALUES)),
    family: Optional[str] = Query(None, description="e.g. Elapidae, Viperidae, Colubridae"),
    india_only: bool = Query(True, description="Only snakes found in India"),
    lang: Optional[str] = Query(None, description="Also return names in this language, e.g. hi, ta, bn (see /languages)"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List or search snakes. Dangerous snakes are listed first."""
    if venom and venom not in VENOM_VALUES:
        raise HTTPException(400, f"venom must be one of: {', '.join(VENOM_VALUES)}")
    return queries.list_snakes(con, q=q, state=state, venom=venom, family=family, india_only=india_only,
                               lang=lang, limit=limit, offset=offset)


@app.get("/snakes/{key}", tags=["snakes"])
def snake(key: str):
    """Everything about one snake. `key` can be a slug (naja-naja), a scientific name (Naja naja)
    or an old scientific name."""
    data = queries.get_snake(con, key)
    if data is None:
        raise HTTPException(404, f"No snake found for '{key}'. Try /snakes?q={key}")
    return data


@app.get("/states", tags=["places"])
def states():
    """Indian states and union territories, with how many snakes are recorded in each."""
    return queries.list_states(con)


@app.get("/languages", tags=["names"])
def languages():
    """Languages that have snake names, and how many snakes have a name in each."""
    return queries.list_languages(con)


@app.get("/myths", tags=["awareness"])
def myths():
    """Common myths about snakes, with the facts."""
    return queries.general_myths(con)


@app.get("/credits", tags=["info"])
def credits():
    """Data sources and the credit each one requires. Show these in any app that uses this API."""
    return queries.credits(con)
