#!/usr/bin/env python3
"""
Knowledge Base RAG Chatbot
Local semantic search and Q&A over your documentation.

Usage:
    python kb_chatbot.py --index --docs-dir ./docs
    python kb_chatbot.py --chat
    python kb_chatbot.py --query "How do I reset a password?"
"""

import argparse
import hashlib
import json
import re
import sys
import pickle
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field, asdict

import numpy as np


@dataclass
class DocumentChunk:
    """A chunk of document text with metadata."""
    text: str
    source: str
    chunk_id: int
    start_pos: int
    end_pos: int
    embedding: Optional[np.ndarray] = field(default=None, repr=False)
    
    def to_dict(self) -> Dict:
        return {
            'text': self.text,
            'source': self.source,
            'chunk_id': self.chunk_id,
            'start_pos': self.start_pos,
            'end_pos': self.end_pos
        }


class SimpleEmbeddingStore:
    """Simple in-memory embedding store with cosine similarity search."""
    
    def __init__(self):
        self.chunks: List[DocumentChunk] = []
        self.embeddings: Optional[np.ndarray] = None
        
    def add_chunks(self, chunks: List[DocumentChunk]):
        """Add chunks to the store."""
        self.chunks.extend(chunks)
        
    def build_index(self):
        """Build FAISS index from embeddings."""
        if not self.chunks:
            return
            
        # Stack embeddings into matrix
        embeddings_list = []
        for chunk in self.chunks:
            if chunk.embedding is not None:
                embeddings_list.append(chunk.embedding)
        
        if embeddings_list:
            self.embeddings = np.vstack(embeddings_list)
            print(f"[INFO] Built index with {len(embeddings_list)} vectors")
        
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Tuple[DocumentChunk, float]]:
        """Search for most similar chunks using cosine similarity."""
        if self.embeddings is None or len(self.chunks) == 0:
            return []
        
        # Normalize vectors for cosine similarity
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-10)
        embeddings_norm = self.embeddings / (np.linalg.norm(self.embeddings, axis=1, keepdims=True) + 1e-10)
        
        # Compute similarities
        similarities = np.dot(embeddings_norm, query_norm.T).flatten()
        
        # Get top K
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:  # Filter out zero similarities
                results.append((self.chunks[idx], float(similarities[idx])))
        
        return results
    
    def save(self, path: Path):
        """Save index to disk."""
        data = {
            'chunks': [c.to_dict() for c in self.chunks],
            'embeddings': self.embeddings
        }
        
        path.mkdir(parents=True, exist_ok=True)
        index_path = path / 'index.pkl'
        
        with open(index_path, 'wb') as f:
            pickle.dump(data, f)
        
        print(f"[INFO] Saved index to {index_path}")
    
    def load(self, path: Path):
        """Load index from disk."""
        index_path = path / 'index.pkl'
        
        if not index_path.exists():
            return False
        
        with open(index_path, 'rb') as f:
            data = pickle.load(f)
        
        # Reconstruct chunks
        self.chunks = [DocumentChunk(**c) for c in data['chunks']]
        self.embeddings = data['embeddings']
        
        # Re-attach embeddings to chunks
        for i, chunk in enumerate(self.chunks):
            if i < len(self.embeddings):
                chunk.embedding = self.embeddings[i]
        
        print(f"[INFO] Loaded index with {len(self.chunks)} chunks")
        return True


class OllamaEmbeddings:
    """Generate embeddings using local Ollama."""
    
    def __init__(self, model: str = 'nomic-embed-text'):
        self.model = model
        self._check_ollama()
    
    def _check_ollama(self):
        """Verify Ollama is available."""
        try:
            import ollama
            self.client = ollama
            # Test connection
            self.client.pull(self.model)
        except Exception as e:
            print(f"[ERROR] Ollama not available: {e}")
            print("[INFO] Please install Ollama and pull the embedding model:")
            print(f"  ollama pull {self.model}")
            sys.exit(1)
    
    def embed(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for texts."""
        embeddings = []
        
        for i, text in enumerate(texts):
            if i > 0 and i % 10 == 0:
                print(f"[INFO] Embedded {i}/{len(texts)} chunks...")
            
            response = self.client.embed(
                model=self.model,
                input=text[:8000]  # Truncate if too long
            )
            embeddings.append(response['embeddings'][0])
        
        return np.array(embeddings)


class DocumentLoader:
    """Load documents from various formats."""
    
    SUPPORTED_EXTENSIONS = {'.txt', '.md', '.pdf', '.docx', '.json'}
    
    @classmethod
    def load(cls, filepath: str) -> str:
        """Load document content."""
        path = Path(filepath)
        ext = path.suffix.lower()
        
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {filepath}")
        
        if ext == '.txt' or ext == '.md':
            return cls._load_text(filepath)
        elif ext == '.pdf':
            return cls._load_pdf(filepath)
        elif ext == '.docx':
            return cls._load_docx(filepath)
        elif ext == '.json':
            return cls._load_json(filepath)
        else:
            # Try as text
            return cls._load_text(filepath)
    
    @staticmethod
    def _load_text(filepath: str) -> str:
        """Load text file."""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    @staticmethod
    def _load_pdf(filepath: str) -> str:
        """Load PDF file."""
        try:
            import PyPDF2
            text = []
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text())
            return '\n\n'.join(text)
        except ImportError:
            print(f"[WARNING] PyPDF2 not installed. Install with: pip install PyPDF2")
            return ""
    
    @staticmethod
    def _load_docx(filepath: str) -> str:
        """Load Word document."""
        try:
            import docx
            doc = docx.Document(filepath)
            return '\n'.join([para.text for para in doc.paragraphs])
        except ImportError:
            print(f"[WARNING] python-docx not installed. Install with: pip install python-docx")
            return ""
    
    @staticmethod
    def _load_json(filepath: str) -> str:
        """Load JSON file and convert to text."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return json.dumps(data, indent=2)


class TextChunker:
    """Split text into overlapping chunks."""
    
    def __init__(self, chunk_size: int = 500, overlap: int = 100):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def split(self, text: str, source: str) -> List[DocumentChunk]:
        """Split text into chunks."""
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        chunks = []
        start = 0
        chunk_id = 0
        
        while start < len(text):
            # Find end position
            end = min(start + self.chunk_size, len(text))
            
            # Try to break at sentence or word boundary
            if end < len(text):
                # Look for sentence break
                sentence_end = text.rfind('. ', start, end)
                word_end = text.rfind(' ', start, end)
                
                if sentence_end > start + self.chunk_size * 0.5:
                    end = sentence_end + 1
                elif word_end > start + self.chunk_size * 0.7:
                    end = word_end
            
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(DocumentChunk(
                    text=chunk_text,
                    source=source,
                    chunk_id=chunk_id,
                    start_pos=start,
                    end_pos=end
                ))
                chunk_id += 1
            
            # Move start with overlap
            start = end - self.overlap
            if start <= 0 or end >= len(text):
                break
        
        return chunks


class KnowledgeBase:
    """Knowledge Base with RAG capabilities."""
    
    def __init__(self, namespace: str = 'default', store_dir: str = './vector_store'):
        self.namespace = namespace
        self.store_dir = Path(store_dir) / namespace
        self.store_dir.mkdir(parents=True, exist_ok=True)
        
        self.embeddings = OllamaEmbeddings()
        self.chunker = TextChunker(chunk_size=500, overlap=100)
        self.vector_store = SimpleEmbeddingStore()
        
        # Try to load existing index
        self._load_existing()
    
    def _load_existing(self):
        """Load existing index if available."""
        if self.vector_store.load(self.store_dir):
            print(f"[INFO] Loaded existing knowledge base: '{self.namespace}'")
        else:
            print(f"[INFO] Created new knowledge base: '{self.namespace}'")
    
    def index_documents(self, docs_dir: str) -> int:
        """Index all documents in directory."""
        docs_path = Path(docs_dir)
        if not docs_path.exists():
            raise ValueError(f"Directory not found: {docs_dir}")
        
        # Find all supported files
        files = []
        for ext in DocumentLoader.SUPPORTED_EXTENSIONS:
            files.extend(docs_path.rglob(f'*{ext}'))
        
        if not files:
            print(f"[WARNING] No supported documents found in {docs_dir}")
            return 0
        
        print(f"[INFO] Found {len(files)} documents to index")
        
        # Process each file
        all_chunks = []
        for filepath in files:
            try:
                print(f"[INFO] Loading: {filepath.name}")
                text = DocumentLoader.load(str(filepath))
                
                if text:
                    chunks = self.chunker.split(text, source=str(filepath))
                    all_chunks.extend(chunks)
                    print(f"[INFO]  → Created {len(chunks)} chunks")
                    
            except Exception as e:
                print(f"[ERROR] Failed to process {filepath}: {e}")
        
        if not all_chunks:
            print("[WARNING] No content extracted from documents")
            return 0
        
        # Generate embeddings
        print(f"[INFO] Generating embeddings for {len(all_chunks)} chunks...")
        chunk_texts = [c.text for c in all_chunks]
        embedding_vectors = self.embeddings.embed(chunk_texts)
        
        # Attach embeddings to chunks
        for chunk, embedding in zip(all_chunks, embedding_vectors):
            chunk.embedding = embedding
        
        # Store chunks
        self.vector_store.add_chunks(all_chunks)
        self.vector_store.build_index()
        
        # Save index
        self.vector_store.save(self.store_dir)
        
        print(f"[INFO] Successfully indexed {len(all_chunks)} chunks from {len(files)} documents")
        return len(all_chunks)
    
    def index_files(self, filepaths: List[str]) -> int:
        """Index specific files."""
        all_chunks = []
        
        for filepath in filepaths:
            try:
                print(f"[INFO] Loading: {filepath}")
                text = DocumentLoader.load(filepath)
                
                if text:
                    chunks = self.chunker.split(text, source=filepath)
                    all_chunks.extend(chunks)
                    print(f"[INFO]  → Created {len(chunks)} chunks")
                    
            except Exception as e:
                print(f"[ERROR] Failed to process {filepath}: {e}")
        
        if not all_chunks:
            return 0
        
        # Generate embeddings
        print(f"[INFO] Generating embeddings for {len(all_chunks)} chunks...")
        chunk_texts = [c.text for c in all_chunks]
        embedding_vectors = self.embeddings.embed(chunk_texts)
        
        for chunk, embedding in zip(all_chunks, embedding_vectors):
            chunk.embedding = embedding
        
        self.vector_store.add_chunks(all_chunks)
        self.vector_store.build_index()
        self.vector_store.save(self.store_dir)
        
        return len(all_chunks)
    
    def query(self, query_text: str, top_k: int = 5) -> Dict[str, Any]:
        """Query the knowledge base."""
        if len(self.vector_store.chunks) == 0:
            return {
                'query': query_text,
                'answer': "No documents indexed. Please add documents first.",
                'sources': [],
                'context': []
            }
        
        # Embed query
        query_embedding = self.embeddings.embed([query_text])[0]
        
        # Search
        results = self.vector_store.search(query_embedding, top_k=top_k)
        
        if not results:
            return {
                'query': query_text,
                'answer': "No relevant documents found for this query.",
                'sources': [],
                'context': []
            }
        
        # Compile context
        context_chunks = []
        sources = set()
        
        for chunk, score in results:
            context_chunks.append(f"[Source: {chunk.source}]\n{chunk.text}")
            sources.add(chunk.source)
        
        context = "\n\n".join(context_chunks)
        
        # Generate answer with LLM
        answer = self._generate_answer(query_text, context)
        
        return {
            'query': query_text,
            'answer': answer,
            'sources': list(sources),
            'context': [c.text for c, _ in results]
        }
    
    def _generate_answer(self, query: str, context: str) -> str:
        """Generate answer from context using Ollama LLM."""
        prompt = f"""You are a helpful IT support assistant. Answer the user's question using only the provided context.

CONTEXT:
{context}

QUESTION:
{query}

Instructions:
- Answer based ONLY on the context provided
- If the answer isn't in the context, say "I don't have information about that in my knowledge base"
- Be concise but thorough
- Cite specific sources from the context

Answer:"""
        
        try:
            import ollama
            response = ollama.chat(
                model='gemma3',
                messages=[
                    {'role': 'system', 'content': 'You are a knowledgeable IT support assistant.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': 0.3}
            )
            return response['message']['content']
            
        except Exception as e:
            print(f"[ERROR] LLM generation failed: {e}")
            # Return context as fallback
            return f"Based on the documents found:\n\n{context[:2000]}"


def interactive_chat(kb: KnowledgeBase):
    """Run interactive chat session."""
    print("\n" + "="*60)
    print("📚 Knowledge Base RAG Chatbot")
    print("="*60)
    print("Ask questions about your indexed documents")
    print("Commands: 'exit', 'quit', 'sources' to see sources")
    print("-"*60)
    
    while True:
        try:
            print("\n❓ Question:")
            query = input("  > " ).strip()
            
            if not query:
                continue
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("Goodbye!")
                break
            
            if query.lower() == 'sources':
                print("\n📄 Indexed Sources:")
                sources = set(c.source for c in kb.vector_store.chunks)
                for src in sources:
                    print(f"  - {src}")
                continue
            
            # Query
            print("\n[Searching...]")
            result = kb.query(query)
            
            # Display results
            print("\n" + "-"*60)
            print("📄 Relevant Documents:")
            for i, src in enumerate(result['sources'][:5], 1):
                print(f"  {i}. {src}")
            
            print("\n💡 Answer:")
            print(result['answer'])
            print("-"*60)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"[ERROR] {e}")


def main():
    parser = argparse.ArgumentParser(
        description='Knowledge Base RAG Chatbot - Local semantic search over documents'
    )
    parser.add_argument('--namespace', '-n', default='default',
                       help='Knowledge base namespace (for multi-client)')
    parser.add_argument('--store-dir', '-s', default='./vector_store',
                       help='Directory for vector storage')
    
    # Indexing options
    parser.add_argument('--index', action='store_true',
                       help='Index new documents')
    parser.add_argument('--docs-dir', '-d',
                       help='Directory containing documents to index')
    parser.add_argument('--files', '-f',
                       help='Comma-separated list of files to index')
    
    # Query options
    parser.add_argument('--query', '-q',
                       help='Single query to answer')
    parser.add_argument('--query-file',
                       help='File containing query text')
    parser.add_argument('--chat', '-i', action='store_true',
                       help='Interactive chat mode')
    parser.add_argument('--top-k', '-k', type=int, default=5,
                       help='Number of chunks to retrieve')
    
    # Other options
    parser.add_argument('--rebuild', action='store_true',
                       help='Clear existing index before indexing')
    
    args = parser.parse_args()
    
    # Initialize KB
    kb = KnowledgeBase(namespace=args.namespace, store_dir=args.store_dir)
    
    # Rebuild if requested
    if args.rebuild:
        import shutil
        store_path = Path(args.store_dir) / args.namespace
        if store_path.exists():
            shutil.rmtree(store_path)
            print(f"[INFO] Cleared existing index: {args.namespace}")
        kb = KnowledgeBase(namespace=args.namespace, store_dir=args.store_dir)
    
    # Handle indexing
    if args.index:
        if args.docs_dir:
            kb.index_documents(args.docs_dir)
        elif args.files:
            files = [f.strip() for f in args.files.split(',')]
            kb.index_files(files)
        else:
            print("[ERROR] Must specify --docs-dir or --files for indexing")
            sys.exit(1)
        return
    
    # Handle queries
    if args.chat:
        interactive_chat(kb)
    elif args.query:
        result = kb.query(args.query, top_k=args.top_k)
        print(f"\n❓ Question:\n  {result['query']}\n")
        print(f"📄 Sources:\n  " + "\n  ".join(result['sources'][:5]))
        print(f"\n💡 Answer:\n{result['answer']}")
    elif args.query_file:
        query = Path(args.query_file).read_text().strip()
        result = kb.query(query, top_k=args.top_k)
        print(f"\n❓ Question:\n  {result['query']}\n")
        print(f"📄 Sources:\n  " + "\n  ".join(result['sources'][:5]))
        print(f"\n💡 Answer:\n{result['answer']}")
    else:
        parser.print_help()
        print("\nExample usage:")
        print('  python kb_chatbot.py --index --docs-dir ./docs')
        print('  python kb_chatbot.py --chat')
        print('  python kb_chatbot.py --query "How to reset VPN?"')


if __name__ == '__main__':
    main()
