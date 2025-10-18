#!/usr/bin/env bash
set -euo pipefail

echo "🔍 Kibby System Validation"
echo "=========================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

fail_count=0

check() {
    local name="$1"
    local cmd="$2"
    
    printf "%-40s " "$name..."
    if eval "$cmd" >/dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC}"
        ((fail_count++))
    fi
}

check_with_output() {
    local name="$1"
    local cmd="$2"
    local expected="$3"
    
    printf "%-40s " "$name..."
    output=$(eval "$cmd" 2>/dev/null || echo "FAILED")
    if [[ "$output" == *"$expected"* ]]; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC} ($output)"
        ((fail_count++))
    fi
}

echo "🐳 Docker Status"
echo "---------------"
check "Docker command available" "command -v docker"
check "Docker daemon responsive" "docker info"
check "Docker Compose available" "docker compose version"

echo ""
echo "📦 Services Status" 
echo "------------------"
check "Meilisearch container running" "docker compose ps meilisearch | grep -q Up"
check "KB-API container running" "docker compose ps kb-api | grep -q Up"
check "KB-Ingestor container running" "docker compose ps kb-ingestor | grep -q Up"

echo ""
echo "🌐 Network Connectivity"
echo "-----------------------"
check_with_output "Meilisearch health" "curl -s http://localhost:7700/health" '"status":"available"'
check_with_output "KB-API health" "curl -s http://localhost:8765/health" '"status":"ok"'

echo ""
echo "📚 Indexing Status"
echo "------------------"
# Wait a moment for indexing
sleep 2
check_with_output "Meilisearch has chunks index" "curl -s -H 'Authorization: Bearer $(grep MEILI_MASTER_KEY .env | cut -d= -f2)' http://localhost:7700/indexes" '"uid":"chunks"'

# Test search functionality
search_result=$(curl -s "http://localhost:8765/search?q=test&k=1" || echo "FAILED")
if [[ "$search_result" == "["* ]]; then
    echo -e "Search functionality                     ${GREEN}✓${NC}"
else
    echo -e "Search functionality                     ${RED}✗${NC} ($search_result)"
    ((fail_count++))
fi

echo ""
echo "🛠️ CLI Status"
echo "-------------"
if command -v kibby >/dev/null 2>&1; then
    check_with_output "CLI executable available" "command -v kibby" "kibby"
    check_with_output "CLI health check" "kibby health" '"status":"ok"'
    
    # Test CLI search
    cli_search=$(kibby search "test" --json 2>/dev/null | head -c 10 || echo "FAILED")
    if [[ "$cli_search" == "[" ]]; then
        echo -e "CLI search functionality                 ${GREEN}✓${NC}"
    else
        echo -e "CLI search functionality                 ${RED}✗${NC}"
        ((fail_count++))
    fi
else
    echo -e "CLI not installed                        ${YELLOW}⚠${NC}  (optional)"
fi

echo ""
echo "📁 Documentation"
echo "----------------"
docs_path=$(grep DOCS_PATH .env | cut -d= -f2)
check "Docs directory exists" "[ -d \"$docs_path\" ]"
check "Docs contain .md files" "find \"$docs_path\" -name '*.md' | head -1"

md_count=$(find "$docs_path" -name '*.md' 2>/dev/null | wc -l || echo 0)
echo -e "Markdown files found                     ${GREEN}$md_count${NC}"

echo ""
echo "🎯 Summary"
echo "=========="
if [ $fail_count -eq 0 ]; then
    echo -e "${GREEN}✅ All systems operational!${NC}"
    echo ""
    echo "🚀 Quick Start Commands:"
    echo "  kibby search \"your query\""
    echo "  kibby search \"your query\" --json | jq"
    echo "  kibby cat filename.md --start 1 --end 10"
    echo ""
    echo "📖 Documentation indexed from: $docs_path"
    echo "🔗 API available at: http://localhost:8765"
    echo "🔗 Meilisearch at: http://localhost:7700"
    exit 0
else
    echo -e "${RED}❌ $fail_count issues found${NC}"
    echo ""
    echo "🔧 Troubleshooting:"
    echo "  docker compose logs        # View all logs"
    echo "  docker compose restart     # Restart services"
    echo "  docker compose down && docker compose up -d  # Full restart"
    echo ""
    echo "📚 Check README.md for detailed troubleshooting"
    exit 1
fi