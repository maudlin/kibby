import os
from typing import Any, Dict, List, Optional
import httpx

DEFAULT_API = "http://localhost:8765"

def api_base(override: Optional[str] = None) -> str:
    return override or os.environ.get("KIBBY_API_URL", DEFAULT_API)

def get_health(api: str) -> Dict[str, Any]:
    r = httpx.get(f"{api}/health", timeout=10.0)
    r.raise_for_status()
    return r.json()

def search(api: str, q: str, k: int = 8) -> List[Dict[str, Any]]:
    params = {"q": q, "k": k}
    r = httpx.get(f"{api}/search", params=params, timeout=30.0)
    r.raise_for_status()
    return r.json()

def get_slice(api: str, path: str, start: int, end: int) -> Dict[str, Any]:
    params = {"path": path, "start": start, "end": end}
    r = httpx.get(f"{api}/get", params=params, timeout=30.0)
    r.raise_for_status()
    return r.json()

# Optional: if you add /files endpoint on kb-api later
def list_files(api: str, glob: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {}
    if glob:
        params["glob"] = glob
    r = httpx.get(f"{api}/files", params=params, timeout=30.0)
    r.raise_for_status()
    return r.json()