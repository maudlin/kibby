# Kibby CLI

A tiny CLI that talks to the local kb-api:

- `kibby search "<query>" --k 8 --json` → JSON array of ranked hits
- `kibby cat <path> --start N --end M [--json]` → exact lines from file
- `kibby files [--glob PATTERN] --json` → (optional; if kb-api exposes it)
- `kibby health` → checks kb-api and returns status

## Installation

From the repo root:

```bash
cd cli
pipx install .

# or for development
pipx install -e .
```

## Usage

### Search for content
```bash
# Human-readable output
kibby search "webauthn recovery"

# JSON for agents/scripts
kibby search "webauthn recovery" --json | jq
kibby search "authentication" --k 5 --pretty
```

### Get exact file content
```bash
# Plain text output
kibby cat guides/auth/webauthn.md --start 120 --end 168

# JSON output with metadata
kibby cat guides/auth/webauthn.md --start 120 --end 168 --json
```

### Health check
```bash
kibby health
```

### Future: List files (requires /files endpoint)
```bash
kibby files --json
kibby files --glob "guides/**/*.md" --pretty
```

## Configuration

Flags:
- `--api URL` override API endpoint (default env KIBBY_API_URL or http://localhost:8765)
- `--json` machine-readable output
- `--pretty` pretty-print JSON for humans
- `--k` number of results (default 8, max 50)

Environment variables:
- `KIBBY_API_URL` - Override default API endpoint

## Exit codes

- `0` - Success
- `1` - Error (network, API, invalid arguments, etc.)

Perfect for use in scripts and by AI agents!