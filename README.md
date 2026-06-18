# Kibby

**Local, AI-friendly search for your Markdown documentation**

Kibby makes large Markdown-based documentation sets intelligently searchable for developers and AI agents — without requiring cloud infrastructure or heavyweight tooling.

## ✨ Why Kibby?

- **Reduce AI token costs**: Only relevant snippets are retrieved, not entire documents
- **Fast semantic search**: Find what you need even when you can't recall exact phrasing  
- **Privacy-first**: Everything runs locally on your machine
- **Trivially installable**: One-line setup, automatic configuration
- **Agent-ready**: Clean JSON output with exit codes for automation

## 🚀 What You Get

- **BM25 search** with Meilisearch (typo-tolerant, instant results)
- **Heading-aware chunking** that preserves code fences and returns precise line ranges
- **Simple CLI**: `kibby search "query" --json` for humans and agents
- **HTTP API** (`/search`, `/get`) for custom integrations
- **File watching** keeps your index automatically up-to-date
- **Future-ready**: Architecture supports vector search, reranking, MCP integration

## 📋 Prerequisites

### All Platforms
- **Docker** (required for running Meilisearch and services)
- **Python 3.9+** (for the CLI tool)
- **Your docs in Markdown format**

### Platform-Specific Setup

**🪟 Windows 11 + WSL2 (Recommended)**
1. Install [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)
2. Enable WSL integration:
   - Open Docker Desktop → Settings → Resources → WSL Integration
   - Enable integration with your WSL distro (Ubuntu recommended)
   - Click **Apply & Restart**
3. **⚠️ Important**: Store your docs in WSL filesystem for optimal performance:
   - ✅ **Good**: `~/docs/`, `/home/username/projects/docs/`
   - ❌ **Slow**: `/mnt/c/Users/username/Documents/docs/`
   - This ensures fast file watching and indexing

**🐧 Linux**
- Install Docker: `curl -fsSL https://get.docker.com | sh`
- Add user to docker group: `sudo usermod -aG docker $USER && newgrp docker`

**🍎 macOS**
- Install [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop/)

## 📍 Where to run Kibby

Kibby is a **standalone local service, not a per-project dependency**. Run one
instance, point it at one docs corpus, and reach it from anywhere.

- **Clone Kibby into its own directory**, separate from your project repos —
  e.g. `~/tools/kibby`. Don't vendor it inside a project.
- **One instance indexes one corpus.** Set `DOCS_PATH` in `.env` to the single
  Markdown tree you want searchable — a repo's `docs/`, or a central knowledge base.
- **Agents and CLIs reach it over HTTP** at `http://localhost:${KB_API_PORT}`
  (default `8765`). Any number of project repos can share the one running
  instance — Kibby doesn't need to live in, or know about, the repo you're
  working in.
- **To use the CLI from another repo**, set `KIBBY_API_URL` (defaults to
  `http://localhost:8765`):
  ```bash
  export KIBBY_API_URL=http://localhost:8765
  kibby search "your query"
  ```

## ⚡ Quick Start

### Option A: One-Command Setup (Recommended)

```bash
# Clone the repository
git clone https://github.com/maudlin/kibby.git
cd kibby

# Complete setup in one command  
./quick-start.sh
```

This will:
- ✅ Detect and validate your environment
- 📁 Ask for your documentation path  
- 🔑 Configure authentication
- 🛠️ Optionally install the CLI
- 🚀 Start all services
- ⏳ Wait for indexing to complete
- 🔍 Validate everything is working

### Option B: Step-by-Step Setup

```bash
# Interactive configuration
./setup.sh

# Start services
docker compose up -d

# Validate setup
./validate.sh
```

The setup script will:
- ✅ Check Docker installation and WSL integration
- 📁 Ask for your documentation path
- 🔑 Generate secure API keys
- ⚙️ Create configuration files
- 🛠️ Optionally install the CLI tool

### 2. Start Services

```bash
# Start all services in the background
docker compose up -d

# Check everything is running
docker compose ps
```

### 3. Verify Installation

```bash
# Check API health
curl http://localhost:8765/health

# If you installed the CLI:
kibby health
```

### 4. Search Your Docs

```bash
# Using the CLI (recommended)
kibby search "authentication setup"
kibby search "webauthn recovery" --json | jq

# Or using curl directly
curl -s "http://localhost:8765/search?q=webauthn&k=8" | jq
```

### 5. Get Exact File Content

```bash
# Get specific lines from a file
kibby cat guides/auth/webauthn.md --start 120 --end 168

# With JSON output for agents
kibby cat api-reference.md --start 1 --end 50 --json
```

## 🏢 Architecture

Kibby uses a clean, modular architecture:

```
┌─────────────┐    ┌────────────────┐    ┌──────────────┐
│ kibby CLI   │    │ kb-api (FastAPI) │    │ Meilisearch  │
│             │───>│ /search, /get    │───>│ BM25 Index   │
│ Human/Agent │    │ Port 8765        │    │ Port 7700    │
│ Interface   │    │                  │    │              │
└─────────────┘    └────────────────┘    └──────────────┘
                                                      ^
                     ┌─────────────────────────────────┘
                     │ kb-ingestor (Python)           │
                     │ Watches docs, chunks Markdown, │
                     │ updates index automatically    │
                     └─────────────────────────────────┘
                                       ^
                                       │
                              Your Markdown Docs
```

**How it works:**
1. **kb-ingestor** watches your docs, splits Markdown on headings (`#`/`##`/`###`), preserves code fences, and indexes chunks into Meilisearch
2. **kb-api** exposes HTTP endpoints for search and file retrieval
3. **kibby CLI** provides a friendly interface for humans and clean JSON for agents
4. All communication stays local — nothing leaves your machine

## 🔌 API Reference

### HTTP Endpoints

- `GET /health` → `{"status":"ok"}`
- `GET /search?q=query&k=8` → Array of ranked search results
- `GET /get?path=file.md&start=10&end=20` → Exact text slice

### CLI Commands

```bash
# Search (human-readable output)
kibby search "your query"

# Search (JSON for agents)
kibby search "your query" --json

# Get file content
kibby cat path/to/file.md --start 10 --end 20

# Health check
kibby health

# Get version
kibby --version
```

## 🔒 Security

- **Local-only**: All data stays on your machine
- **Development-focused**: Uses Meilisearch master key from `.env`
- **No external dependencies**: No cloud services or API calls
- **Safe file access**: Path traversal protection built-in

⚠️ **Warning**: Do not expose ports (7700, 8765) publicly in production.

## 📝 Best Practices

### Documentation Organization
- Use clear heading hierarchies (`#`, `##`, `###`)
- Keep related content in the same file when possible
- Use descriptive filenames and folder structures
- Include code examples in fenced blocks

### For WSL Users
- ✅ Store docs in WSL filesystem (`~/docs/`)
- ❌ Avoid Windows filesystem paths (`/mnt/c/docs/`)
- This ensures fast file watching and indexing

### For AI Agents
- Use `--json` flag for machine-readable output
- Check exit codes: `0` = success, `1` = error
- Combine with `jq` for JSON processing
- Use `kibby cat` for precise content retrieval

## 🔮 Troubleshooting

### Docker Issues
```bash
# Check if Docker is running
docker info

# For WSL: ensure integration is enabled
# Docker Desktop → Settings → WSL Integration

# Restart services if needed
docker compose down && docker compose up -d
```

### CLI Issues

**"kibby: command not found" after installation**
1. The CLI was installed but your current shell doesn't see it
2. **Quick fix**: Use full path: `~/.local/bin/kibby search "query"`
3. **Permanent fix**: Restart your terminal or run `exec bash`
4. **Check installation**: `ls ~/.local/bin/kibby`

### WSL-Specific Issues

**"Docker command not found"**
1. Ensure Docker Desktop is running on Windows
2. Enable WSL integration for your distro
3. Restart terminal completely (close and reopen)
4. Test: `docker --version`

**Slow indexing or file watching not working**
- Check your docs location: `pwd` should show `/home/username/...`
- If docs are in `/mnt/c/...`, move them to WSL filesystem:
  ```bash
  # Move docs to WSL for better performance
  cp -r /mnt/c/Users/username/docs ~/docs
  # Then update DOCS_PATH in .env file
  ```

**File permissions issues**
```bash
# Fix ownership if needed
sudo chown -R $USER:$USER ~/docs
chmod -R 755 ~/docs
```

### Search Not Working
```bash
# Check service health
kibby health
curl http://localhost:8765/health

# Check if docs are being indexed
docker compose logs kb-ingestor
```

### Performance Tips

**File Location Matters (WSL Users)**
- 🚀 **WSL filesystem** (`~/docs/`): Fast file watching, instant indexing updates
- 🐌 **Windows filesystem** (`/mnt/c/docs/`): Slower file watching, delayed indexing
- **Why**: WSL2 uses native Linux file watching (`inotify`) vs cross-filesystem polling

**General Performance**
- Index will be faster with fewer, larger files vs many small files
- First-time indexing may take a few seconds for large doc sets  
- Search is typically <100ms after initial indexing
- File changes are detected and re-indexed within 1-2 seconds

## 🕰️ Roadmap

- [ ] **Vector search** integration with Qdrant
- [ ] **Hybrid search** (BM25 + semantic)
- [ ] **MCP server** for Claude Desktop integration
- [ ] **Reranking** for better result quality
- [ ] **Web UI** for browsing and search
- [ ] **Multiple doc formats** (PDF, HTML, etc.)

## 📄 License

MIT License. See [LICENSE](LICENSE) for details.

---

**Built with ❤️ for developers who want fast, private, AI-ready documentation search.**

---

### LICENSE (MIT)
MIT License

Copyright (c) 2025 Mark Ridley and contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.