"""
Universal Analytics AI - RAG Engine
Retrieval Augmented Generation using FAISS + sentence-transformers.
Chunks documents, embeds them, and retrieves relevant context for chat.
"""

import numpy as np

# Lazy imports to avoid startup delay
_model = None
_faiss = None


def _get_embedding_model():
    """Lazy-load the sentence-transformers model."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def _get_faiss():
    """Lazy-load FAISS."""
    global _faiss
    if _faiss is None:
        import faiss as faiss_lib
        _faiss = faiss_lib
    return _faiss


class RAGEngine:
    """Retrieval Augmented Generation engine using FAISS vector search."""

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.chunks: list[dict] = []  # {"text": ..., "source": ...}
        self.index = None
        self.dimension = 384  # all-MiniLM-L6-v2 output dimension
        self._initialized = False

    def add_documents(self, texts: list[str], filenames: list[str] | None = None):
        """
        Add documents to the RAG index.

        Args:
            texts: List of document texts to chunk and index
            filenames: Optional list of source filenames for each text
        """
        if filenames is None:
            filenames = [f"doc_{i}" for i in range(len(texts))]

        # Chunk all documents
        all_chunks = []
        for text, filename in zip(texts, filenames):
            chunks = self._chunk_text(text, filename)
            all_chunks.extend(chunks)

        if not all_chunks:
            return

        self.chunks = all_chunks

        # Embed all chunks
        model = _get_embedding_model()
        chunk_texts = [c["text"] for c in all_chunks]
        embeddings = model.encode(chunk_texts, show_progress_bar=False, normalize_embeddings=True)
        embeddings = np.array(embeddings, dtype=np.float32)

        # Build FAISS index
        faiss = _get_faiss()
        self.dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product = cosine similarity (normalized)
        self.index.add(embeddings)
        self._initialized = True

    def query(self, question: str, top_k: int = 5) -> list[dict]:
        """
        Query the RAG index for relevant document chunks.

        Args:
            question: The query text
            top_k: Number of top results to return

        Returns:
            List of dicts with 'text', 'source', and 'score'
        """
        if not self._initialized or self.index is None:
            return []

        model = _get_embedding_model()
        query_embedding = model.encode([question], normalize_embeddings=True)
        query_embedding = np.array(query_embedding, dtype=np.float32)

        # Search
        scores, indices = self.index.search(query_embedding, min(top_k, len(self.chunks)))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunks):
                continue
            results.append({
                "text": self.chunks[idx]["text"],
                "source": self.chunks[idx]["source"],
                "score": float(score),
            })

        return results

    def get_context_for_query(self, question: str, top_k: int = 5) -> str:
        """
        Get a formatted context string for injecting into LLM prompts.

        Args:
            question: The question to find relevant context for
            top_k: Number of chunks to retrieve

        Returns:
            Formatted context string
        """
        results = self.query(question, top_k)
        if not results:
            return ""

        context_parts = ["=== RELEVANT DOCUMENT CONTEXT (RAG) ==="]
        for i, r in enumerate(results, 1):
            context_parts.append(
                f"\n[Source: {r['source']} | Relevance: {r['score']:.2f}]\n{r['text']}"
            )

        return "\n".join(context_parts)

    def _chunk_text(self, text: str, source: str) -> list[dict]:
        """Split text into overlapping chunks."""
        if not text or len(text.strip()) == 0:
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + self.chunk_size

            # Try to break at sentence boundary
            if end < text_len:
                # Look for sentence-ending punctuation near the end
                for sep in [". ", ".\n", "! ", "? ", "\n\n"]:
                    last_sep = text.rfind(sep, start + self.chunk_size // 2, end + 50)
                    if last_sep != -1:
                        end = last_sep + len(sep)
                        break

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({"text": chunk_text, "source": source})

            start = end - self.chunk_overlap

        return chunks

    @property
    def is_ready(self) -> bool:
        """Check if the RAG engine has indexed documents."""
        return self._initialized and len(self.chunks) > 0

    @property
    def stats(self) -> dict:
        """Get stats about the indexed documents."""
        return {
            "total_chunks": len(self.chunks),
            "sources": list(set(c["source"] for c in self.chunks)),
            "is_ready": self.is_ready,
        }
