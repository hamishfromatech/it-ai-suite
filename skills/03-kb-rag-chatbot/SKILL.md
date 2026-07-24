---
name: KB RAG Chatbot
description: This skill should be used when the user asks to "query the knowledge base", "search documentation", "ask the KB chatbot", "index documents", "run kb chatbot", or mentions RAG, knowledge base, document search, semantic search, or internal documentation Q&A.
version: 1.0.0
---

# KB RAG Chatbot

Query internal documentation using natural language with a local RAG pipeline.

## Capabilities

- Index PDF, TXT, MD, and DOCX files
- Semantic search with local embeddings
- Multi-client knowledge bases
- 100% local - no external APIs

## Process

1. Add documents to a `docs/` directory.
2. Index the documents.
3. Ask questions in natural language.

## Quick Start

```bash
# Index
uv run 03-kb-rag-chatbot/kb_chatbot.py --index --docs-dir ./docs

# Query
uv run 03-kb-rag-chatbot/kb_chatbot.py --query "How do I reset the VPN gateway?"
```

## Dependencies

- Ollama with `gemma3` and `nomic-embed-text`
- `ollama`, `PyPDF2`, `python-docx`
