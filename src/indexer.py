#!/usr/bin/env python3
"""
Repository indexer for RepoChat-CLI.
Scans code repositories, extracts structure, and builds semantic index.
Zero external dependencies.
"""

import os
import json
import re
import math
import time
from collections import defaultdict

from languages import (
    detect_language, is_binary, is_code_file,
    get_structure_patterns, get_all_supported_languages
)
from tokenizer import FileTokenizer
from utils import console, format_size, progress_bar, timer


# Default exclude patterns
DEFAULT_EXCLUDES = {
    "node_modules", ".git", ".svn", ".hg", "__pycache__", ".tox",
    "venv", ".venv", "env", ".env", "virtualenv", ".mypy_cache",
    ".pytest_cache", ".coverage", "htmlcov", ".nyc_output",
    "dist", "build", ".gradle", ".idea", ".vscode", ".vs",
    "target", "out", ".next", ".nuxt", ".output", ".cache",
    "vendor", "Pods", ".bundle", "coverage", ".terraform",
    ".serverless", ".dynamodb", "vendor", "bower_components",
    ".turbo", ".nx", "derivedData", "*.egg-info", ".eggs",
    "*.min.js", "*.min.css", "*.bundle.js", "*.map",
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "go.sum", "Cargo.lock", "composer.lock",
    "*.pyc", "*.pyo", "*.class", "*.o", "*.so", "*.dylib",
    "*.dll", "*.exe", "*.bin", "*.dat",
    "*.png", "*.jpg", "*.jpeg", "*.gif", "*.svg", "*.ico",
    "*.mp3", "*.mp4", "*.avi", "*.mov", "*.zip", "*.tar.gz",
    "*.pdf", "*.doc", "*.docx", "*.xls", "*.xlsx",
}

# Default include extensions (code files worth indexing)
DEFAULT_INCLUDE_EXTS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".kts", ".scala", ".groovy",
    ".c", ".h", ".cpp", ".cc", ".cxx", ".hpp", ".hxx", ".m", ".mm",
    ".cs", ".rb", ".erb", ".php", ".swift", ".dart",
    ".sh", ".bash", ".zsh", ".fish", ".ps1",
    ".lua", ".pl", ".pm", ".r", ".R", ".jl",
    ".sql", ".graphql", ".gql",
    ".zig", ".nim", ".ex", ".exs", ".hs", ".clj", ".cljs",
    ".vue", ".svelte",
    ".html", ".htm", ".css", ".scss", ".sass", ".less",
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf",
    ".md", ".mdx", ".rst", ".txt",
    ".proto", ".dockerfile",
    ".asm", ".s",
    ".makefile",
}


class CodeStructure:
    """Extract and represent code structure (functions, classes, etc.)."""

    def __init__(self, language):
        self.language = language
        self.patterns = get_structure_patterns(language)
        self.structures = []

    def extract(self, content, file_path):
        """Extract code structures from file content."""
        if not self.patterns:
            return []

        structures = []
        lines = content.split("\n")

        for pattern_type, pattern in self.patterns.items():
            for i, line in enumerate(lines, 1):
                match = re.search(pattern, line)
                if match:
                    # Try to get the first capturing group
                    try:
                        name = match.group(1)
                    except IndexError:
                        try:
                            name = match.group(0)
                        except IndexError:
                            name = "unknown"
                    if name is None:
                        name = "unknown"
                    # Clean up the name
                    name = re.sub(r'[^\w]', '', str(name))
                    if name and not name.startswith("_"):
                        structures.append({
                            "type": pattern_type,
                            "name": name,
                            "line": i,
                            "file": file_path,
                            "signature": line.strip()[:120],
                        })

        return structures


class RepoIndexer:
    """Index a code repository for semantic search."""

    def __init__(self, repo_path, exclude_patterns=None, max_file_size=524288):
        """
        Initialize repository indexer.

        Args:
            repo_path: Absolute path to the repository root
            exclude_patterns: List of glob patterns to exclude
            max_file_size: Maximum file size in bytes to index
        """
        self.repo_path = repo_path
        self.max_file_size = max_file_size
        self.exclude_patterns = set(DEFAULT_EXCLUDES)
        if exclude_patterns:
            for p in exclude_patterns:
                self.exclude_patterns.add(p.strip())

        # Index data
        self.files = []           # List of indexed files
        self.documents = []        # List of document entries for search
        self.vocabulary = {}       # term -> term_id
        self.idf = {}              # term_id -> idf value
        self.term_freq = {}        # doc_id -> {term_id: freq}
        self.doc_lengths = {}      # doc_id -> doc_length
        self.avg_doc_length = 0    # average document length
        self.languages = set()     # languages found
        self.total_files = 0
        self.total_lines = 0
        self.total_tokens = 0
        self.structures = []      # extracted code structures

    def index(self):
        """Build index of the repository. Returns stats dict."""
        start_time = time.time()

        console.print("  [dim]Scanning files...[/dim]")

        # Phase 1: Collect files
        code_files = self._collect_files()
        self.total_files = len(code_files)

        if not code_files:
            return {
                "total_files": 0,
                "total_lines": 0,
                "total_tokens": 0,
                "languages": [],
                "elapsed": time.time() - start_time,
            }

        # Phase 2: Index each file
        console.print(f"  [dim]Indexing {self.total_files} files...[/dim]\n")

        for idx, file_path in enumerate(code_files):
            self._index_file(file_path, idx)
            progress_bar(idx + 1, self.total_files, label="  Indexing")

        console.print("\n")  # New line after progress bar

        # Phase 3: Build TF-IDF index
        self._build_tfidf_index()

        # Phase 4: Extract code structures
        self._extract_structures()

        # Phase 5: Save index
        self._save_index()

        elapsed = time.time() - start_time

        return {
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "total_tokens": self.total_tokens,
            "languages": sorted(self.languages),
            "elapsed": elapsed,
        }

    def _collect_files(self):
        """Collect all code files in the repository."""
        code_files = []

        for root, dirs, files in os.walk(self.repo_path):
            # Filter excluded directories
            dirs[:] = [d for d in dirs if d not in self.exclude_patterns
                       and not d.startswith(".") and d not in ("__MACOSX",)]

            for filename in files:
                file_path = os.path.join(root, filename)

                # Skip excluded files
                if filename in self.exclude_patterns:
                    continue
                if any(fnmatch_simple(filename, pat) for pat in self.exclude_patterns):
                    continue

                # Skip binary files
                if is_binary(file_path):
                    continue

                # Check file size
                try:
                    size = os.path.getsize(file_path)
                    if size > self.max_file_size:
                        continue
                    if size == 0:
                        continue
                except OSError:
                    continue

                # Check if it's a code file
                if is_code_file(file_path):
                    code_files.append(file_path)

        return sorted(code_files)

    def _index_file(self, file_path, doc_id):
        """Index a single file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except (IOError, OSError):
            return

        language = detect_language(file_path)
        self.languages.add(language)

        # Tokenize
        tokenizer = FileTokenizer(language)
        result = tokenizer.tokenize_file(content, file_path)

        if not result["tokens"]:
            return

        # Store file info
        rel_path = os.path.relpath(file_path, self.repo_path)
        file_info = {
            "id": doc_id,
            "path": rel_path,
            "abs_path": file_path,
            "language": language,
            "lines": result["total_lines"],
            "tokens": result["total_tokens"],
            "size": os.path.getsize(file_path),
        }
        self.files.append(file_info)

        # Store document for search
        # Create chunks: each significant line becomes a searchable document
        for line_num, line_tokens in result["lines"]:
            chunk_id = len(self.documents)
            chunk_text = self._get_line_content(content, line_num)

            self.documents.append({
                "id": chunk_id,
                "file_id": doc_id,
                "file_path": rel_path,
                "abs_path": file_path,
                "line_number": line_num,
                "language": language,
                "tokens": line_tokens,
                "text": chunk_text,
                "token_count": len(line_tokens),
            })

            # Build term frequency for this chunk
            tf = defaultdict(int)
            for token in line_tokens:
                if token not in self.vocabulary:
                    self.vocabulary[token] = len(self.vocabulary)
                term_id = self.vocabulary[token]
                tf[term_id] += 1

            self.term_freq[chunk_id] = dict(tf)
            self.doc_lengths[chunk_id] = len(line_tokens)

        self.total_lines += result["total_lines"]
        self.total_tokens += result["total_tokens"]

    def _get_line_content(self, content, line_num, context_lines=3):
        """Get line content with surrounding context."""
        lines = content.split("\n")
        start = max(0, line_num - context_lines - 1)
        end = min(len(lines), line_num + context_lines)
        return "\n".join(lines[start:end])

    def _build_tfidf_index(self):
        """Build TF-IDF index from term frequencies."""
        if not self.documents:
            return

        num_docs = len(self.documents)

        # Calculate document frequency for each term
        doc_freq = defaultdict(int)
        for tf in self.term_freq.values():
            for term_id in tf:
                doc_freq[term_id] += 1

        # Calculate IDF
        for term_id, df in doc_freq.items():
            self.idf[term_id] = math.log((num_docs - df + 0.5) / (df + 0.5) + 1)

        # Calculate average document length
        total_length = sum(self.doc_lengths.values())
        self.avg_doc_length = total_length / num_docs if num_docs > 0 else 0

    def _extract_structures(self):
        """Extract code structures from all indexed files."""
        for file_info in self.files:
            try:
                with open(file_info["abs_path"], "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except (IOError, OSError):
                continue

            extractor = CodeStructure(file_info["language"])
            structures = extractor.extract(content, file_info["path"])
            self.structures.extend(structures)

    def _save_index(self):
        """Save index to disk."""
        index_dir = os.path.expanduser("~/.repochat/index")
        repo_name = os.path.basename(self.repo_path)
        save_dir = os.path.join(index_dir, repo_name)
        os.makedirs(save_dir, exist_ok=True)

        # Save vocabulary
        vocab_data = {term: tid for term, tid in self.vocabulary.items()}
        with open(os.path.join(save_dir, "vocabulary.json"), "w", encoding="utf-8") as f:
            json.dump(vocab_data, f, ensure_ascii=False)

        # Save IDF
        idf_data = {str(tid): val for tid, val in self.idf.items()}
        with open(os.path.join(save_dir, "idf.json"), "w", encoding="utf-8") as f:
            json.dump(idf_data, f)

        # Save documents (without full text to save space)
        docs_data = []
        for doc in self.documents:
            docs_data.append({
                "id": doc["id"],
                "file_id": doc["file_id"],
                "file_path": doc["file_path"],
                "line_number": doc["line_number"],
                "language": doc["language"],
                "token_count": doc["token_count"],
                "tokens": doc["tokens"][:50],  # Store first 50 tokens for context
            })
        with open(os.path.join(save_dir, "documents.json"), "w", encoding="utf-8") as f:
            json.dump(docs_data, f, ensure_ascii=False)

        # Save term frequencies
        tf_data = {str(k): v for k, v in self.term_freq.items()}
        with open(os.path.join(save_dir, "term_freq.json"), "w", encoding="utf-8") as f:
            json.dump(tf_data, f)

        # Save doc lengths
        dl_data = {str(k): v for k, v in self.doc_lengths.items()}
        with open(os.path.join(save_dir, "doc_lengths.json"), "w", encoding="utf-8") as f:
            json.dump(dl_data, f)

        # Save average doc length
        with open(os.path.join(save_dir, "avg_doc_length.json"), "w") as f:
            json.dump(self.avg_doc_length, f)

        # Save files info
        with open(os.path.join(save_dir, "files.json"), "w", encoding="utf-8") as f:
            json.dump(self.files, f, ensure_ascii=False)

        # Save structures
        with open(os.path.join(save_dir, "structures.json"), "w", encoding="utf-8") as f:
            json.dump(self.structures, f, ensure_ascii=False)

        # Save metadata
        import datetime
        meta = {
            "repo_path": self.repo_path,
            "repo_name": repo_name,
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "total_tokens": self.total_tokens,
            "total_documents": len(self.documents),
            "total_structures": len(self.structures),
            "languages": sorted(self.languages),
            "indexed_at": datetime.datetime.now().isoformat(),
            "version": "1.0.0",
        }
        with open(os.path.join(save_dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)


def fnmatch_simple(filename, pattern):
    """Simple glob pattern matching without external dependencies."""
    # Convert glob pattern to regex
    regex = pattern.replace(".", r"\.").replace("*", ".*").replace("?", ".")
    return re.match(f"^{regex}$", filename) is not None
