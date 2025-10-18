### kb/app.py
import os
import re
import time
import hashlib
import pathlib
import httpx
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

DOCS_PATH = os.environ.get("DOCS_PATH", "/docs")
MEILI_URL = os.environ.get("MEILI_URL", "http://meilisearch:7700")
MEILI_KEY = os.environ.get("MEILI_MASTER_KEY", "")
WATCH = os.environ.get("WATCH", "true").lower() == "true"
INDEX_NAME = "chunks"

def meili_headers():
    return {"Authorization": f"Bearer {MEILI_KEY}"} if MEILI_KEY else {}

def ensure_index():
    with httpx.Client(timeout=30.0) as client:
        r = client.get(f"{MEILI_URL}/indexes/{INDEX_NAME}", headers=meili_headers())
        if r.status_code == 404:
            client.post(f"{MEILI_URL}/indexes", json={"uid": INDEX_NAME, "primaryKey": "id"}, headers=meili_headers())
            client.patch(f"{MEILI_URL}/indexes/{INDEX_NAME}/settings", json={
                "searchableAttributes": ["text","heading_path","path"],
                "filterableAttributes": ["path"]
            }, headers=meili_headers())

def sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()

def chunk_markdown(text: str):
    lines = text.splitlines()
    chunks = []
    in_code = False
    code_fence = None
    current = {"start":1, "heading_path": [], "buf": []}
    heading_stack = []
    def flush(end_line):
        if not current["buf"]:
            return
        chunks.append((current["start"], end_line, list(current["heading_path"]), "\n".join(current["buf"]).strip()))
    for i, line in enumerate(lines, start=1):
        m_fence = re.match(r"^(```|)(\w+)?", line)
        if m_fence:
            if not in_code:
                in_code = True
                code_fence = m_fence.group(1)
            else:
                if m_fence.group(1) == code_fence:
                    in_code = False
                    code_fence = None
        m_h = re.match(r"^(#{1,6})\s+(.*)", line)
        if m_h and not in_code:
            flush(i-1)
            level = len(m_h.group(1))
            title = m_h.group(2).strip()
            heading_stack = heading_stack[:level-1] + [title]
            current = {"start": i, "heading_path": heading_stack[:3], "buf": [line]}
        else:
            current["buf"].append(line)
    flush(len(lines))
    return chunks

def scan_files(root):
    for p in pathlib.Path(root).rglob("*.md"):
        if p.is_file():
            yield p

def index_file(path: pathlib.Path):
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return []
    rel = str(path.relative_to(DOCS_PATH))
    chunks = chunk_markdown(text)
    docs = []
    for (start, end, heading_path, body) in chunks:
        if not body.strip():
            continue
        doc_id = sha1(f"{rel}:{start}:{end}")
        docs.append({
            "id": doc_id,
            "path": rel,
            "start_line": start,
            "end_line": end,
            "heading_path": heading_path,
            "text": body
        })
    if docs:
        with httpx.Client(timeout=60.0) as client:
            client.post(f"{MEILI_URL}/indexes/{INDEX_NAME}/documents", json=docs, headers=meili_headers())
    return [d["id"] for d in docs]

def delete_by_path(rel_path: str):
    # Meili doesn't support delete by filter in all versions; using documents/delete-batch with IDs would be better.
    # For simplicity, we trigger a filter-based delete if available; otherwise no-op.
    try:
        with httpx.Client(timeout=30.0) as client:
            client.post(f"{MEILI_URL}/indexes/{INDEX_NAME}/documents/delete", json={"filter": f'path = "{rel_path}"'}, headers=meili_headers())
    except Exception:
        pass

class Handler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.is_directory or not event.src_path.endswith(".md"):
            return
        p = pathlib.Path(event.src_path)
        rel = str(p.relative_to(DOCS_PATH))
        delete_by_path(rel)
        index_file(p)
    def on_created(self, event):
        if event.is_directory or not event.src_path.endswith(".md"):
            return
        index_file(pathlib.Path(event.src_path))
    def on_deleted(self, event):
        if event.is_directory or not event.src_path.endswith(".md"):
            return
        p = pathlib.Path(event.src_path)
        rel = str(p.relative_to(DOCS_PATH))
        delete_by_path(rel)

def full_index():
    for p in scan_files(DOCS_PATH):
        index_file(p)

def main():
    ensure_index()
    full_index()
    if WATCH:
        obs = Observer()
        obs.schedule(Handler(), DOCS_PATH, recursive=True)
        obs.start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            obs.stop()
        obs.join()

if __name__ == "__main__":
    print(f"Indexing from {DOCS_PATH} into {MEILI_URL} (index='{INDEX_NAME}')")
    main()