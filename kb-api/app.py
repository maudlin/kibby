### kb-api/app.py
import os
import pathlib
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
import httpx

MEILI_URL = os.environ.get("MEILI_URL", "http://meilisearch:7700")
MEILI_KEY = os.environ.get("MEILI_MASTER_KEY", "")
DOCS_ROOT = os.environ.get("DOCS_PATH", "/docs")

app = FastAPI(title="kb-local-search API")

def meili_headers():
    return {"Authorization": f"Bearer {MEILI_KEY}"} if MEILI_KEY else {}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/search")
async def search(q: str = Query(..., min_length=1), k: int = Query(8, ge=1, le=50)):
    payload = {
        "q": q,
        "limit": k,
        "attributesToRetrieve": ["path","start_line","end_line","heading_path","text"],
        "attributesToHighlight": ["text"],
        "highlightPreTag": "<mark>",
        "highlightPostTag": "</mark>"
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(f"{MEILI_URL}/indexes/chunks/search", json=payload, headers=meili_headers())
    if r.status_code >= 400:
        raise HTTPException(status_code=500, detail=f"Meili error: {r.text}")
    data = r.json()
    hits = []
    for h in data.get("hits", []):
        snippet = h.get("_formatted", {}).get("text", h.get("text", ""))
        hits.append({
            "path": h.get("path"),
            "start_line": h.get("start_line"),
            "end_line": h.get("end_line"),
            "heading_path": h.get("heading_path", []),
            "snippet": snippet,
            "score": h.get("_matchesPosition", None),
            "source": "bm25"
        })
    return hits

@app.get("/get")
async def get_slice(path: str, start: int = Query(..., ge=1), end: int = Query(..., ge=1)):
    base = pathlib.Path(DOCS_ROOT).resolve()
    target = (base / path).resolve()
    if not str(target).startswith(str(base)):
        raise HTTPException(status_code=400, detail="Path escape detected")
    if not target.exists():
        raise HTTPException(status_code=404, detail="File not found")
    with target.open("r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    n = len(lines)
    s = max(1, min(start, n))
    e = max(1, min(end, n))
    if s > e:
        s, e = e, s
    text = "".join(lines[s-1:e])
    return {"path": path, "start_line": s, "end_line": e, "text": text}