#!/usr/bin/env python3
"""
RepoChat-CLI - Lightweight Terminal AI Code Repository Intelligent Q&A Engine
轻量级终端AI代码仓库智能问答引擎

Zero-dependency CLI tool that indexes your local code repository and answers
natural language questions about your codebase using TF-IDF + BM25 hybrid search.

Zero external dependencies - uses only Python standard library.
"""

import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from main import main

if __name__ == "__main__":
    main()
