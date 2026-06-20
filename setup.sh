#!/usr/bin/env bash
set -euo pipefail
echo "=== Kibby: Local Markdown Search Setup ==="

# Check for Docker
if ! command -v docker >/dev/null 2>&1; then
  echo "❌ Docker not found!"
  echo ""
  if grep -qi microsoft /proc/version 2>/dev/null; then
    echo "WSL detected. Please:"
    echo "1. Install Docker Desktop for Windows from https://www.docker.com/products/docker-desktop/"
    echo "2. Enable WSL integration in Docker Desktop settings:"
    echo "   - Open Docker Desktop"
    echo "   - Go to Settings > Resources > WSL Integration"
    echo "   - Enable integration with your WSL distro ($(lsb_release -si 2>/dev/null || echo 'Ubuntu'))"
    echo "3. Restart this terminal and run setup again"
  else
    echo "Please install Docker first:"
    echo "- Linux: curl -fsSL https://get.docker.com | sh"
    echo "- macOS: Install Docker Desktop from https://docker.com"
  fi
  echo ""
  exit 1
fi

# Test Docker
if ! docker info >/dev/null 2>&1; then
  echo "❌ Docker is installed but not running or accessible"
  if grep -qi microsoft /proc/version 2>/dev/null; then
    echo "WSL detected. Please ensure:"
    echo "1. Docker Desktop is running on Windows"
    echo "2. WSL integration is enabled for this distro"
    echo "3. You may need to restart this terminal"
  else
    echo "Please start Docker and ensure your user has permission to use it"
    echo "Linux users: sudo usermod -aG docker $USER && newgrp docker"
  fi
  exit 1
fi

echo "✅ Docker is ready"
default_docs="${HOME}/docs"
read -rp "Path to your Markdown docs [${default_docs}]: " DOCS_PATH
DOCS_PATH="${DOCS_PATH:-$default_docs}"
if [ ! -d "$DOCS_PATH" ]; then
  echo "Directory not found: $DOCS_PATH"
  exit 1
fi
mkdir -p data/meili data/qdrant
if ! command -v openssl >/dev/null 2>&1; then
  echo "OpenSSL not found; using fallback key"
  MEILI_KEY="dev-key-please-change"
else
  MEILI_KEY="$(openssl rand -hex 16)"
fi
# Derive .env from the committed template so the two never drift, then fill in
# the per-user values (docs path + generated key).
TEMPLATE=".env.example"
if [ ! -f "$TEMPLATE" ]; then
  echo "❌ $TEMPLATE not found — run this from the kibby checkout root"
  exit 1
fi
cp "$TEMPLATE" .env
sed -i "s|^DOCS_PATH=.*|DOCS_PATH=${DOCS_PATH}|" .env
sed -i "s|^MEILI_MASTER_KEY=.*|MEILI_MASTER_KEY=${MEILI_KEY}|" .env
echo "Wrote .env:"
cat .env
echo "Run: docker compose up -d"
echo ""
echo "=== Optional: Install Kibby CLI ==="
echo "To install the kibby CLI tool for easier interaction:"
echo "  cd cli && pipx install ."
echo "Then you can use: kibby search '<query>' --json"

read -rp "Install kibby CLI now? [y/N]: " install_cli
if [[ "$install_cli" =~ ^[Yy]$ ]]; then
  echo "Installing kibby CLI..."
  
  # Try pipx first (preferred)
  if command -v pipx >/dev/null 2>&1; then
    cd cli && pipx install . && cd ..
    pipx ensurepath  # Ensure PATH is updated
    echo "✅ Kibby CLI installed via pipx"
    echo "   Note: You may need to restart your terminal for 'kibby' command to work in new shells"
  else
    # Fall back to pip + venv
    echo "pipx not found, using pip + virtual environment..."
    cd cli
    python3 -m venv ~/.kibby-venv
    source ~/.kibby-venv/bin/activate
    pip install -e .
    
    # Create wrapper script
    mkdir -p ~/.local/bin
    cat > ~/.local/bin/kibby << 'EOF'
#!/bin/bash
source ~/.kibby-venv/bin/activate
exec python -m kibby.cli "$@"
EOF
    chmod +x ~/.local/bin/kibby
    cd ..
    
    echo "✅ Kibby CLI installed to ~/.local/bin/kibby"
    echo "   Add ~/.local/bin to your PATH if not already there"
  fi
  
  # Test CLI installation
  if command -v kibby >/dev/null 2>&1; then
    echo "✅ CLI test: $(kibby health 2>/dev/null | grep -o '"status":"ok"' || echo 'Ready to test after services start')"
  fi
else
  echo "Skipping CLI installation. You can install it later with:"
  echo "  cd cli && pipx install .  # (preferred)"
  echo "  # or manually with pip in a virtual environment"
fi

echo ""
echo "=== Next Steps ==="
echo "1. Start services: docker compose up -d"
echo "2. Wait 10-15 seconds for indexing to complete"
echo "3. Test: curl http://localhost:8765/health"
if [[ "$install_cli" =~ ^[Yy]$ ]]; then
  echo "4. Search: kibby search 'your query'  (or restart terminal if command not found)"
  echo "   Alternative: ~/.local/bin/kibby search 'your query'"
fi
echo "5. View logs: docker compose logs -f"
echo ""
echo "🎯 Kibby setup complete! Your docs: $DOCS_PATH"
