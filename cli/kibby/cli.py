import typer
from typing import Optional
from . import __version__
from .api import api_base, get_health, search as api_search, get_slice, list_files
from .util import echo_json, die, clamp

app = typer.Typer(add_completion=False, help="Kibby CLI — local Markdown search via kb-api")

def _resolve_api(api: Optional[str]) -> str:
    base = api_base(api)
    if base.endswith("/"):
        base = base[:-1]
    return base

@app.callback()
def version_callback(
    version: Optional[bool] = typer.Option(None, "--version", "-V", is_flag=True, help="Show version and exit")
):
    if version:
        typer.echo(__version__)
        raise typer.Exit(0)

@app.command(help="Check kb-api health")
def health(api: Optional[str] = typer.Option(None, "--api", help="kb-api base URL")):
    base = _resolve_api(api)
    try:
        data = get_health(base)
        echo_json({"api": base, "health": data}, pretty=True)
    except Exception as e:
        die(f"Health check failed: {e}", code=1)

@app.command(help="Search docs for a query; returns ranked hits")
def search(
    query: str = typer.Argument(..., metavar='"<query>"'),
    k: int = typer.Option(8, "--k", "-k", help="Number of results (1-50)"),
    api: Optional[str] = typer.Option(None, "--api", help="kb-api base URL"),
    json_out: bool = typer.Option(False, "--json", help="Emit compact JSON"),
    pretty: bool = typer.Option(False, "--pretty", help="Pretty-print JSON"),
):
    base = _resolve_api(api)
    k = clamp(k, 1, 50)
    try:
        hits = api_search(base, query, k)
        if json_out or pretty:
            echo_json(hits, pretty=pretty)
        else:
            # human view
            if not hits:
                typer.echo("No results")
                raise typer.Exit(0)
            for i, h in enumerate(hits, start=1):
                path = h.get("path")
                s = h.get("start_line")
                e = h.get("end_line")
                head = " > ".join(h.get("heading_path", []))
                snippet = h.get("snippet", "").replace("\n", " ").strip()
                score = h.get("score", "")
                typer.echo(f"{i:2d}. {path}:{s}-{e}  [{head}]  score={score}")
                typer.echo(f"    {snippet[:200]}{'…' if len(snippet) > 200 else ''}")
    except Exception as e:
        die(f"Search failed: {e}", code=1)

@app.command(help="Print exact lines from a file (for quoting or context)")
def cat(
    path: str = typer.Argument(..., metavar="<path>"),
    start: int = typer.Option(..., "--start", "-s", help="Start line (1-based)"),
    end:   int = typer.Option(..., "--end", "-e", help="End line (1-based)"),
    api: Optional[str] = typer.Option(None, "--api", help="kb-api base URL"),
    json_out: bool = typer.Option(False, "--json", help="Emit JSON {path,start_line,end_line,text}"),
):
    base = _resolve_api(api)
    try:
        data = get_slice(base, path, start, end)
        if json_out:
            echo_json(data)
        else:
            typer.echo(data["text"])
    except Exception as e:
        die(f"Cat failed: {e}", code=1)

@app.command(help="List files known to kb-api (optional endpoint)")
def files(
    glob: Optional[str] = typer.Option(None, "--glob", help='Glob pattern, e.g. "guides/**/auth*.md"'),
    api: Optional[str] = typer.Option(None, "--api", help="kb-api base URL"),
    json_out: bool = typer.Option(True, "--json/--no-json", help="Emit JSON (default: true)"),
    pretty: bool = typer.Option(False, "--pretty", help="Pretty-print JSON"),
):
    base = _resolve_api(api)
    try:
        data = list_files(base, glob)  # requires /files on kb-api
        if json_out or pretty:
            echo_json(data, pretty=pretty)
        else:
            for f in data:
                typer.echo(f.get("path", ""))
    except Exception as e:
        die(f"Files failed: {e}", code=1)