# Contributing to Kibby

Thanks for your interest in contributing to Kibby! 🎉

## Ways to Help

### 🐛 Bug Reports
- File issues with clear reproduction steps
- Include your OS, Docker version, and logs (`docker compose logs`)
- Use the validation script: `./validate.sh`

### 🚀 Feature Requests
- **Vector Search**: Qdrant integration for semantic search
- **Hybrid Search**: Combine BM25 + vectors with reranking
- **MCP Integration**: Claude Desktop server support
- **File Format Support**: PDF, HTML, etc.
- **Performance**: Chunking improvements, faster indexing

### 📚 Documentation
- Platform-specific setup guides
- Advanced configuration examples
- Troubleshooting scenarios

## Development Setup

1. **Clone and setup**:
   ```bash
git clone https://github.com/maudlin/kibby.git
   cd kibby
   ./quick-start.sh
   ```

2. **Development workflow**:
   ```bash
   # Make changes to code
   docker compose down
   docker compose up -d --build
   
   # Test your changes
   ./validate.sh
   kibby search "test query"
   ```

3. **Useful commands**:
   ```bash
   # View logs
   docker compose logs -f kb-ingestor kb-api
   
   # Reset everything
   docker compose down -v
   rm -rf data/
   ```

## Architecture

- **kb/** - Document ingestor (watches files, chunks Markdown, indexes)
- **kb-api/** - FastAPI service (search & retrieval endpoints)
- **cli/** - Python CLI tool (human & agent interfaces)
- **Docker Compose** - Orchestrates Meilisearch, Qdrant, and services

## Code Style

- **Keep it simple**: Avoid heavy dependencies, prefer readability
- **Environment-driven**: Use explicit env vars, no magic defaults
- **Error handling**: Fail clearly with actionable messages
- **Testing**: Use `./validate.sh` to ensure everything works

## Pull Request Process

1. **Fork** the repository
2. **Create feature branch**: `git checkout -b feature/your-feature`
3. **Test thoroughly**: Run `./validate.sh` and manual testing
4. **Update docs**: Add to README if needed
5. **Submit PR** with clear description

## Security Considerations

- **Local-only**: Services assume local development use
- **No public exposure**: Don't expose ports 7700/8765 publicly
- **API keys**: Use strong random keys (setup.sh generates these)
- **Path validation**: All file access uses safe path resolution

## License

By contributing, you agree your contributions are licensed under MIT.
