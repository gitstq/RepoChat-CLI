#!/usr/bin/env python3
"""
Search engine for RepoChat-CLI.
Implements TF-IDF + BM25 hybrid search with optional LLM integration.
Zero external dependencies.
"""

import os
import json
import math
import re
from collections import defaultdict

from tokenizer import CodeTokenizer
from utils import console


class CodeSearchEngine:
    """Hybrid TF-IDF + BM25 search engine for code repositories."""

    BM25_K1 = 1.5    # Term frequency saturation parameter
    BM25_B = 0.75     # Length normalization parameter

    def __init__(self):
        """Load the most recent index from disk."""
        self.index_dir = os.path.expanduser("~/.repochat/index")
        self.vocabulary = {}      # term -> term_id
        self.idf = {}             # term_id -> idf value
        self.documents = []       # list of document entries
        self.term_freq = {}       # doc_id -> {term_id: freq}
        self.doc_lengths = {}     # doc_id -> doc_length
        self.avg_doc_length = 0
        self.files = []           # file info
        self.structures = []      # code structures
        self.meta = {}

        self._load_index()

    def has_index(self):
        """Check if any index exists."""
        return os.path.exists(self.index_dir) and self.documents

    def _load_index(self):
        """Load index from disk."""
        if not os.path.exists(self.index_dir):
            return

        # Find the most recently indexed repository
        repos = []
        for d in os.listdir(self.index_dir):
            meta_path = os.path.join(self.index_dir, d, "meta.json")
            if os.path.exists(meta_path):
                try:
                    with open(meta_path, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                    repos.append((meta.get("indexed_at", ""), d, meta))
                except (json.JSONDecodeError, IOError):
                    continue

        if not repos:
            return

        # Use the most recently indexed repo
        repos.sort(key=lambda x: x[0], reverse=True)
        _, repo_name, meta = repos[0]
        self.meta = meta

        save_dir = os.path.join(self.index_dir, repo_name)

        try:
            # Load vocabulary
            with open(os.path.join(save_dir, "vocabulary.json"), "r", encoding="utf-8") as f:
                self.vocabulary = json.load(f)

            # Load IDF
            with open(os.path.join(save_dir, "idf.json"), "r", encoding="utf-8") as f:
                idf_raw = json.load(f)
                self.idf = {int(k): v for k, v in idf_raw.items()}

            # Load documents
            with open(os.path.join(save_dir, "documents.json"), "r", encoding="utf-8") as f:
                self.documents = json.load(f)

            # Load term frequencies (keys are strings from JSON, convert to int)
            with open(os.path.join(save_dir, "term_freq.json"), "r", encoding="utf-8") as f:
                tf_raw = json.load(f)
                self.term_freq = {}
                for k, v in tf_raw.items():
                    self.term_freq[int(k)] = {int(tk): tv for tk, tv in v.items()}

            # Load doc lengths
            with open(os.path.join(save_dir, "doc_lengths.json"), "r", encoding="utf-8") as f:
                dl_raw = json.load(f)
                self.doc_lengths = {int(k): v for k, v in dl_raw.items()}

            # Load average doc length
            with open(os.path.join(save_dir, "avg_doc_length.json"), "r") as f:
                self.avg_doc_length = json.load(f)

            # Load files
            with open(os.path.join(save_dir, "files.json"), "r", encoding="utf-8") as f:
                self.files = json.load(f)

            # Load structures
            with open(os.path.join(save_dir, "structures.json"), "r", encoding="utf-8") as f:
                self.structures = json.load(f)

        except (json.JSONDecodeError, IOError, KeyError) as e:
            console.print(f"[yellow]![/yellow] Warning: Failed to load index: {e}")

    def search(self, query, top_k=5, method="bm25"):
        """
        Search the indexed code for relevant results.

        Args:
            query: Natural language query string
            top_k: Number of top results to return
            method: Search method - "bm25", "tfidf", or "hybrid"

        Returns:
            List of result dicts sorted by relevance score
        """
        if not self.documents:
            return []

        # Tokenize query
        tokenizer = CodeTokenizer()
        query_tokens, phrases = tokenizer.tokenize_query(query)

        if not query_tokens:
            return []

        # Convert query tokens to term IDs
        query_term_ids = []
        for token in query_tokens:
            if token in self.vocabulary:
                query_term_ids.append(self.vocabulary[token])

        if not query_term_ids:
            return []

        # Calculate scores for each document
        scores = {}

        if method == "bm25":
            scores = self._bm25_score(query_term_ids)
        elif method == "tfidf":
            scores = self._tfidf_score(query_term_ids)
        else:  # hybrid
            bm25_scores = self._bm25_score(query_term_ids)
            tfidf_scores = self._tfidf_score(query_term_ids)
            # Normalize and combine
            max_bm25 = max(bm25_scores.values()) if bm25_scores else 1
            max_tfidf = max(tfidf_scores.values()) if tfidf_scores else 1
            for doc_id in bm25_scores:
                scores[doc_id] = (
                    0.7 * (bm25_scores[doc_id] / max_bm25) +
                    0.3 * (tfidf_scores.get(doc_id, 0) / max_tfidf)
                )

        # Boost scores for exact phrase matches
        if phrases:
            for doc_id in scores:
                doc = self.documents[doc_id]
                for phrase in phrases:
                    if phrase.lower() in doc.get("text", "").lower():
                        scores[doc_id] *= 1.5

        # Boost scores for code structure matches
        structure_boost = self._structure_boost(query_tokens)
        for doc_id in scores:
            doc = self.documents[doc_id]
            for struct in self.structures:
                if struct["file"] == doc["file_path"]:
                    # Check if query terms match structure name
                    struct_tokens = set(struct["name"].lower().split("_"))
                    struct_tokens.update(re.findall(r'[a-z]+', struct["name"].lower()))
                    overlap = set(query_tokens) & struct_tokens
                    if overlap:
                        # Boost based on proximity to the structure line
                        line_diff = abs(doc["line_number"] - struct["line"])
                        if line_diff <= 20:
                            boost = 1.0 + (0.3 * len(overlap) / max(len(query_tokens), 1))
                            boost *= max(0, 1 - line_diff / 20)
                            scores[doc_id] += boost * 0.1

        # Sort by score and return top results
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # Deduplicate: keep only one result per file region
        results = []
        seen_files = {}  # file_path -> last_line_number

        for doc_id, score in sorted_results:
            if len(results) >= top_k:
                break

            doc = self.documents[doc_id]
            file_path = doc["file_path"]

            # Deduplicate: skip if same file region already included
            if file_path in seen_files:
                if abs(doc["line_number"] - seen_files[file_path]) <= 5:
                    continue

            seen_files[file_path] = doc["line_number"]

            # Get full context from file
            context = self._get_context(doc)

            results.append({
                "file_path": file_path,
                "line_number": doc["line_number"],
                "score": min(score, 1.0),  # Cap at 1.0
                "context": context,
                "language": doc.get("language", "unknown"),
                "token_count": doc.get("token_count", 0),
            })

        return results

    def _bm25_score(self, query_term_ids):
        """Calculate BM25 scores for all documents."""
        scores = defaultdict(float)

        for term_id in query_term_ids:
            if term_id not in self.idf:
                continue

            idf_val = self.idf[term_id]

            for doc_id, tf in self.term_freq.items():
                if term_id not in tf:
                    continue

                freq = tf[term_id]
                doc_len = self.doc_lengths.get(doc_id, 0)
                avg_len = self.avg_doc_length if self.avg_doc_length > 0 else 1

                # BM25 formula
                numerator = freq * (self.BM25_K1 + 1)
                denominator = freq + self.BM25_K1 * (
                    1 - self.BM25_B + self.BM25_B * (doc_len / avg_len)
                )

                scores[doc_id] += idf_val * (numerator / denominator)

        return dict(scores)

    def _tfidf_score(self, query_term_ids):
        """Calculate TF-IDF cosine similarity scores."""
        scores = defaultdict(float)

        # Build query vector
        query_tf = defaultdict(int)
        for tid in query_term_ids:
            query_tf[tid] += 1

        # Normalize query vector
        query_norm = math.sqrt(sum(
            (tf * self.idf.get(tid, 0)) ** 2
            for tid, tf in query_tf.items()
        )) or 1

        for doc_id, tf in self.term_freq.items():
            dot_product = 0
            doc_norm_sq = 0

            for tid, freq in tf.items():
                if tid in query_tf and tid in self.idf:
                    tfidf_doc = freq * self.idf[tid]
                    tfidf_query = query_tf[tid] * self.idf[tid]
                    dot_product += tfidf_doc * tfidf_query
                doc_norm_sq += (freq * self.idf.get(tid, 0)) ** 2

            doc_norm = math.sqrt(doc_norm_sq) or 1
            scores[doc_id] = dot_product / (query_norm * doc_norm)

        return dict(scores)

    def _structure_boost(self, query_tokens):
        """Calculate structure-based boost scores."""
        boosts = {}
        for struct in self.structures:
            name_tokens = set()
            name_lower = struct["name"].lower()
            # Split camelCase and snake_case
            parts = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', name_lower)
            parts = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', parts)
            for p in parts.split():
                name_tokens.update(p.split("_"))

            overlap = set(query_tokens) & name_tokens
            if overlap:
                boosts[struct["file"]] = len(overlap)

        return boosts

    def _get_context(self, doc, context_lines=5):
        """Get source code context for a document."""
        # Find the file in files list
        file_info = None
        for f in self.files:
            if f["path"] == doc["file_path"]:
                file_info = f
                break

        if not file_info:
            return doc.get("text", "")

        # Read the actual file
        try:
            with open(file_info["abs_path"], "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
        except (IOError, OSError):
            return doc.get("text", "")

        line_num = doc["line_number"]
        start = max(0, line_num - context_lines - 1)
        end = min(len(lines), line_num + context_lines)

        context_lines_list = []
        for i in range(start, end):
            line_content = lines[i].rstrip("\n\r")
            # Add line number prefix
            prefix = f"{i + 1:>4} │ "
            if i + 1 == line_num:
                prefix = f"{i + 1:>4} → "
            context_lines_list.append(prefix + line_content)

        return "\n".join(context_lines_list)

    def ask_llm(self, question, results, llm_url):
        """
        Send question and search results to an LLM for an AI-powered answer.

        Supports OpenAI-compatible API endpoints (Ollama, vLLM, etc.)

        Args:
            question: The user's question
            results: Search results from the search() method
            llm_url: Base URL of the LLM API endpoint

        Returns:
            str: AI-generated answer or None on failure
        """
        try:
            import urllib.request
            import urllib.error
        except ImportError:
            return None

        # Build context from search results
        context_parts = []
        for r in results:
            context_parts.append(
                f"File: {r['file_path']} (Line {r['line_number']})\n"
                f"Language: {r['language']}\n"
                f"Code:\n{r['context']}\n"
            )

        context = "\n---\n".join(context_parts)

        prompt = (
            f"You are a helpful code assistant. Answer the following question about a codebase "
            f"based on the provided code context. Be concise and specific.\n\n"
            f"Question: {question}\n\n"
            f"Relevant code:\n{context}\n\n"
            f"Answer:"
        )

        # Build API request (OpenAI-compatible format)
        api_url = llm_url.rstrip("/")
        if not api_url.endswith("/v1/chat/completions"):
            if api_url.endswith("/v1"):
                api_url += "/chat/completions"
            else:
                api_url += "/v1/chat/completions"

        payload = json.dumps({
            "model": "default",
            "messages": [
                {"role": "system", "content": "You are a helpful code assistant. Be concise."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 1024,
            "temperature": 0.3,
        }).encode("utf-8")

        headers = {
            "Content-Type": "application/json",
        }

        req = urllib.request.Request(api_url, data=payload, headers=headers, method="POST")

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result["choices"][0]["message"]["content"]
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError) as e:
            console.print(f"[dim]LLM request failed: {e}[/dim]")
            return None

    def get_indexed_repo_name(self):
        """Get the name of the currently loaded indexed repository."""
        return self.meta.get("repo_name", "unknown")

    def get_stats(self):
        """Get statistics about the loaded index."""
        return {
            "repo_name": self.meta.get("repo_name", "unknown"),
            "total_files": self.meta.get("total_files", 0),
            "total_lines": self.meta.get("total_lines", 0),
            "total_tokens": self.meta.get("total_tokens", 0),
            "total_documents": self.meta.get("total_documents", 0),
            "total_structures": self.meta.get("total_structures", 0),
            "languages": self.meta.get("languages", []),
            "indexed_at": self.meta.get("indexed_at", "unknown"),
        }
