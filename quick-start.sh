#!/usr/bin/env bash
set -euo pipefail

echo "🚀 Kibby Quick Start"
echo "==================="
echo "This script will set up Kibby with your documentation in one go!"
echo ""

# Check if already configured
if [ -f .env ]; then
    echo "⚠️  Kibby appears to be already configured (.env exists)"
    read -rp "Continue anyway? [y/N]: " continue_setup
    if [[ ! "$continue_setup" =~ ^[Yy]$ ]]; then
        echo "Cancelled."
        exit 0
    fi
    echo ""
fi

# Run setup
echo "📋 Step 1: Configuration"
./setup.sh

echo ""
echo "🐳 Step 2: Starting services..."
docker compose up -d

echo ""
echo "⏳ Step 3: Waiting for services to be ready..."
sleep 5

# Wait for health checks
echo -n "Waiting for API to be ready"
for i in {1..30}; do
    if curl -s http://localhost:8765/health >/dev/null 2>&1; then
        echo " ✓"
        break
    fi
    echo -n "."
    sleep 1
    if [ $i -eq 30 ]; then
        echo " ❌"
        echo "API failed to start. Check logs: docker compose logs"
        exit 1
    fi
done

echo -n "Waiting for indexing to complete"
for i in {1..20}; do
    if curl -s "http://localhost:8765/search?q=test&k=1" | grep -q '\[' 2>/dev/null; then
        echo " ✓"
        break
    fi
    echo -n "."
    sleep 1
done
echo ""

echo "🔍 Step 4: Running validation..."
./validate.sh

echo ""
echo "🎉 Kibby Quick Start Complete!"
echo ""
echo "Try these commands:"
if command -v kibby >/dev/null 2>&1; then
    echo "  kibby search \"your search term\""
    echo "  kibby search \"your search term\" --json | jq"
elif [ -f ~/.local/bin/kibby ]; then
    echo "  ~/.local/bin/kibby search \"your search term\"  # (or restart terminal)"
    echo "  ~/.local/bin/kibby search \"your search term\" --json | jq"
else
    echo "  curl -s \"http://localhost:8765/search?q=your+search&k=5\" | jq"
fi
echo ""
docs_path=$(grep DOCS_PATH .env | cut -d= -f2 2>/dev/null || echo "your docs")
echo "📚 Indexing $(find "$docs_path" -name '*.md' 2>/dev/null | wc -l) files from: $docs_path"