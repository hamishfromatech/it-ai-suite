# 📚 Knowledge Base RAG Chatbot

A local Retrieval-Augmented Generation (RAG) system that indexes your internal documentation and lets technicians query it using natural language. Perfect for MSPs who need quick access to client-specific knowledge.

## Features

- 📄 **Index Multiple Documents** - Support for PDF, TXT, MD, DOCX files
- 🔍 **Semantic Search** - Uses sentence embeddings to find relevant context
- 💬 **Natural Language Q&A** - Ask questions in plain English
- 🏢 **Multi-Client Support** - Separate knowledge bases per client
- 💻 **100% Local** - All data stays on-premise

## Quick Start with UV (Recommended)

### Install UV
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Setup
```bash
# Install Ollama and embedding model
ollama pull gemma3
ollama pull nomic-embed-text

# Clone repository
git clone https://github.com/it-companies/ai-suite
cd ai-suite/03-kb-rag-chatbot

# Create docs directory and add files
mkdir docs
cp your_documents/* docs/

# Index and run with UV
uv run kb_chatbot.py --index --docs-dir ./docs
```

### Install as Package
```bash
uv pip install -e .

# Run via entry point
kb-chatbot --index --docs-dir ./docs
# or shortcut
kb --chat
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull an LLM: `ollama pull gemma3` (or similar)
3. Install embeddings model: `ollama pull nomic-embed-text`

## Usage

### With UV (Recommended)

```bash
# Index documents
uv run kb_chatbot.py --index --docs-dir ./docs

# Interactive chat
uv run kb_chatbot.py --chat

# Single query
uv run kb_chatbot.py --query "How do I reset the VPN gateway?"
```

### Traditional Installation

```bash
pip install -r requirements.txt
```

### Index Documents

```bash
# Index a directory
python kb_chatbot.py --index --docs-dir ./knowledge_docs

# Or specific files
python kb_chatbot.py --index --files "doc1.pdf,doc2.txt,runbook.md"
```

### Query the Knowledge Base

```bash
# Interactive mode
python kb_chatbot.py --chat

# Single query
python kb_chatbot.py --query "How do I reset the VPN gateway?"

# From file
python kb_chatbot.py --query-file question.txt
```

## How It Works

1. **Document Loading** - Reads PDF, TXT, MD, DOCX files
2. **Text Chunking** - Splits documents into manageable chunks (~500 tokens)
3. **Embedding** - Converts chunks to vector embeddings using local model
4. **Storage** - Stores embeddings in local vector store (FAISS)
5. **Retrieval** - For queries, finds semantically similar chunks
6. **Generation** - LLM generates answer using retrieved context

## Architecture

```
Documents → Load → Chunk → Embed → Store (FAISS)
                                          ↓
Query → Embed → Search → Retrieve Context → LLM → Answer
```

## Configuration

Edit `config.yaml`:

```yaml
# Vector store settings
vector_store:
  path: "./vector_store"
  
# Chunking settings
chunking:
  size: 500
  overlap: 100
  
# Retrieval settings
retrieval:
  top_k: 5  # Number of chunks to retrieve
  
# LLM settings
llm:
  model: "gemma3"
  temperature: 0.3
  
# Embedding settings
embeddings:
  model: "nomic-embed-text"  # Via Ollama
```

## Supported Document Types

- `.txt` - Plain text
- `.md` - Markdown
- `.pdf` - PDF documents (requires PyPDF2)
- `.docx` - Word documents (requires python-docx)
- `.json` - Structured data

## Example Queries

- "How do I troubleshoot VPN login issues?"
- "What are the steps for a password reset?"
- "Server requirements for Exchange migration?"
- "Explain the firewall configuration process"
- "Show me the procedure for onboarding a new user"

## Sample Output

```
❓ Query: How do I reset a forgotten password?

📄 Relevant Documents Found: 3
   - Onboarding_Guide.docx
   - Password_Policy.pdf
   - FAQ.txt

💡 Answer:
To reset a forgotten password:

1. User visits password reset portal: https://reset.company.com
2. Enter username and click "Forgot Password"
3. Verify identity via email or SMS code
4. Create new password meeting complexity requirements:
   - Minimum 12 characters
   - Mix of uppercase, lowercase, numbers, symbols
   - No reuse of last 5 passwords
5. Password expires in 90 days

⏱️ Typically resolved in 5-10 minutes.

⚠️ If MFA is enabled, user must also re-register authenticator app.
```

## MSP Use Cases

- **Client Documentation** - Maintain separate knowledge bases per client
- **Runbook Access** - Quick access to troubleshooting guides
- **New Hire Training** - Self-service knowledge discovery
- **Knowledge Transfer** - Preserve institutional knowledge
- **Compliance** - Searchable audit trails and procedures

## Storage Structure

```
vector_store/
├── client_acme/
│   ├── index.pkl              # Vector index
│   ├── metadata.json          # Document metadata
│   └── chunks.json            # Original text chunks
├── client_globex/
│   └── ...
└── default/
    └── ...
```

## Performance Notes

- **Embedding Time**: ~100-500ms per document page
- **Query Time**: ~200-1000ms depending on index size
- **Storage**: ~1GB per 1M pages of text
- **Index Size**: Grows linearly with document count

## Advanced Usage

### Multiple Knowledge Bases

```python
from kb_chatbot import KnowledgeBase

# Create knowledge base for specific client
kb = KnowledgeBase(namespace="client_acme")

# Index documents
kb.index_documents("./clients/acme/docs/")

# Query
answer = kb.query("Exchange server requirements?")
```

### Rebuilding Index

```bash
# Clear and rebuild
uv run kb_chatbot.py --rebuild --index --docs-dir ./docs
```

## Troubleshooting

**Issue**: "Embedding model not found"
- Run: `ollama pull nomic-embed-text`

**Issue**: "PDF files not loading"
- Check: `PyPDF2` must be installed (included with UV install)

**Issue**: Poor quality answers
- Check: Document chunk size (too large = less specific)
- Verify: Index contains relevant documents
- Try: Different embedding model
