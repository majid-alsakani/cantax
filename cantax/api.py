"""HTTP API: uvicorn cantax.api:app"""
from fastapi import FastAPI, HTTPException, Query

from . import RATES, __version__, extract_from_total, quote

app = FastAPI(title="cantax", version=__version__,
              description="Canadian GST/HST/PST/QST calculator. Not tax advice.")


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}


@app.get("/rates")
def rates():
    return {p: [{"name": n, "rate": str(r)} for n, r in lines] for p, lines in RATES.items()}


@app.get("/quote")
def get_quote(amount: str = Query(...), province: str = Query(..., min_length=2, max_length=2),
              included: bool = False):
    try:
        q = extract_from_total(amount, province) if included else quote(amount, province)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return q.as_dict()
