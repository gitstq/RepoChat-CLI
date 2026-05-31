#!/usr/bin/env python3
"""
Language detection module for RepoChat-CLI.
Detects programming language from file extensions and content patterns.
Zero external dependencies.
"""

import os


# Language definitions: extension -> language name
LANGUAGE_MAP = {
    # Python
    ".py": "Python",
    ".pyw": "Python",
    ".pyx": "Python",
    ".pyi": "Python",
    # JavaScript / TypeScript
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    # Web
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SCSS",
    ".less": "LESS",
    ".vue": "Vue",
    ".svelte": "Svelte",
    # Go
    ".go": "Go",
    # Rust
    ".rs": "Rust",
    # Java / JVM
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".scala": "Scala",
    ".groovy": "Groovy",
    ".gradle": "Groovy",
    # C / C++ / Obj-C
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".hxx": "C++",
    ".m": "Objective-C",
    ".mm": "Objective-C++",
    # C#
    ".cs": "C#",
    # Ruby
    ".rb": "Ruby",
    ".erb": "Ruby",
    ".gemspec": "Ruby",
    ".rake": "Ruby",
    # PHP
    ".php": "PHP",
    ".phtml": "PHP",
    # Swift
    ".swift": "Swift",
    # Dart
    ".dart": "Dart",
    # Shell
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".fish": "Shell",
    # Lua
    ".lua": "Lua",
    # Perl
    ".pl": "Perl",
    ".pm": "Perl",
    # R
    ".r": "R",
    ".R": "R",
    # MATLAB
    ".m": "MATLAB",
    # SQL
    ".sql": "SQL",
    # Config / Data
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".ini": "INI",
    ".cfg": "INI",
    ".conf": "Config",
    ".env": "Environment",
    # Markup
    ".md": "Markdown",
    ".mdx": "Markdown",
    ".rst": "reStructuredText",
    ".tex": "LaTeX",
    ".txt": "Text",
    # Docker
    ".dockerfile": "Dockerfile",
    # Makefile
    ".makefile": "Makefile",
    # Protobuf
    ".proto": "Protocol Buffers",
    # GraphQL
    ".graphql": "GraphQL",
    ".gql": "GraphQL",
    # Zig
    ".zig": "Zig",
    # Nim
    ".nim": "Nim",
    # Elixir
    ".ex": "Elixir",
    ".exs": "Elixir",
    # Haskell
    ".hs": "Haskell",
    # Clojure
    ".clj": "Clojure",
    ".cljs": "ClojureScript",
    # Julia
    ".jl": "Julia",
    # Assembly
    ".asm": "Assembly",
    ".s": "Assembly",
}

# Files that should be detected by name
SPECIAL_FILES = {
    "Makefile": "Makefile",
    "Dockerfile": "Dockerfile",
    "CMakeLists.txt": "CMake",
    ".gitignore": "Git Config",
    ".dockerignore": "Docker Config",
    "Vagrantfile": "Ruby",
    "Gemfile": "Ruby",
    "Rakefile": "Ruby",
    "Cargo.toml": "Rust",
    "go.mod": "Go",
    "go.sum": "Go",
    "package.json": "JSON",
    "tsconfig.json": "JSON",
    "pyproject.toml": "TOML",
    "setup.py": "Python",
    "setup.cfg": "INI",
    "requirements.txt": "Text",
    "Pipfile": "TOML",
    "composer.json": "JSON",
    "pom.xml": "XML",
    "build.gradle": "Groovy",
}

# Binary extensions to always skip
BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".webp",
    ".mp3", ".mp4", ".avi", ".mov", ".wmv", ".flv", ".wav", ".ogg",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".a", ".lib", ".o", ".obj",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".pyc", ".pyo", ".class", ".jar", ".war", ".ear",
    ".db", ".sqlite", ".sqlite3", ".mdb",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".bin", ".dat", ".pak", ".bundle",
}

# Comment patterns for extracting code (stripping comments)
COMMENT_PATTERNS = {
    "Python": {"single": "#", "multi_start": '"""', "multi_end": '"""'},
    "JavaScript": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "TypeScript": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Java": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "C": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "C++": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "C#": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Go": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Rust": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Ruby": {"single": "#", "multi_start": "=begin", "multi_end": "=end"},
    "PHP": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Shell": {"single": "#"},
    "Swift": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Kotlin": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Scala": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Dart": {"single": "//", "multi_start": "/*", "multi_end": "*/"},
    "Lua": {"single": "--", "multi_start": "--[[", "multi_end": "]]"},
    "SQL": {"single": "--", "multi_start": "/*", "multi_end": "*/"},
    "HTML": {"multi_start": "<!--", "multi_end": "-->"},
    "CSS": {"multi_start": "/*", "multi_end": "*/"},
    "YAML": {"single": "#"},
    "TOML": {"single": "#"},
    "INI": {"single": "#"},
    "JSON": {},
    "XML": {"multi_start": "<!--", "multi_end": "-->"},
    "Markdown": {"single": "<!--", "multi_start": "<!--", "multi_end": "-->"},
}

# Code structure patterns for extraction
STRUCTURE_PATTERNS = {
    "Python": {
        "function": r"def\s+(\w+)\s*\(",
        "class": r"class\s+(\w+)",
        "method": r"def\s+(\w+)\s*\(",
        "variable": r"^(\w+)\s*=\s*",
        "import": r"^(?:import|from)\s+",
        "decorator": r"@\w+",
    },
    "JavaScript": {
        "function": r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))",
        "class": r"class\s+(\w+)",
        "method": r"(?:async\s+)?(\w+)\s*\(",
        "variable": r"(?:const|let|var)\s+(\w+)\s*=",
        "import": r"^(?:import|export|require)\s+",
    },
    "TypeScript": {
        "function": r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))",
        "class": r"(?:interface|type|class|enum)\s+(\w+)",
        "method": r"(?:async\s+)?(\w+)\s*\(",
        "variable": r"(?:const|let|var)\s+(\w+)\s*[=:]",
        "import": r"^(?:import|export)\s+",
    },
    "Go": {
        "function": r"func\s+(?:\(\w+\s+\*?\w+\)\s+)?(\w+)",
        "struct": r"type\s+(\w+)\s+struct",
        "interface": r"type\s+(\w+)\s+interface",
        "variable": r"(?:var|const)\s+(\w+)",
        "import": r"^import\s+",
    },
    "Rust": {
        "function": r"fn\s+(\w+)",
        "struct": r"struct\s+(\w+)",
        "enum": r"enum\s+(\w+)",
        "trait": r"trait\s+(\w+)",
        "impl": r"impl\s+(\w+)",
        "variable": r"let\s+(?:mut\s+)?(\w+)",
        "import": r"^use\s+",
    },
    "Java": {
        "function": r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+(\w+)\s*\(",
        "class": r"(?:public|private|protected)?\s*(?:abstract\s+)?(?:class|interface|enum)\s+(\w+)",
        "variable": r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+(\w+)\s*[=;]",
        "import": r"^import\s+",
    },
    "C": {
        "function": r"[\w\*]+\s+(\w+)\s*\([^)]*\)\s*\{",
        "struct": r"struct\s+(\w+)",
        "variable": r"(?:int|float|double|char|void|long|short|unsigned)\s+\*?(\w+)",
        "import": r"^#include\s+",
    },
    "C++": {
        "function": r"(?:[\w:]+::)?[\w<>\*& ]+\s+(\w+)\s*\([^)]*\)",
        "class": r"class\s+(\w+)",
        "struct": r"struct\s+(\w+)",
        "namespace": r"namespace\s+(\w+)",
        "variable": r"(?:auto|int|float|double|char|void|long|short|unsigned|string|std::\w+)\s+(\w+)",
        "import": r"^#include\s+",
    },
    "Ruby": {
        "function": r"def\s+(\w+)",
        "class": r"class\s+(\w+)",
        "module": r"module\s+(\w+)",
        "variable": r"(@{1,2}|\$)?(\w+)\s*=",
        "import": r"^(?:require|include|extend)\s+",
    },
    "PHP": {
        "function": r"function\s+(\w+)",
        "class": r"(?:abstract\s+)?class\s+(\w+)",
        "variable": r"\$(\w+)\s*=",
        "import": r"^(?:use|require|include)\s+",
    },
    "Swift": {
        "function": r"func\s+(\w+)",
        "class": r"class\s+(\w+)",
        "struct": r"struct\s+(\w+)",
        "protocol": r"protocol\s+(\w+)",
        "variable": r"(?:var|let)\s+(\w+)",
        "import": r"^import\s+",
    },
    "Kotlin": {
        "function": r"fun\s+(\w+)",
        "class": r"(?:data\s+)?class\s+(\w+)",
        "object": r"object\s+(\w+)",
        "variable": r"(?:var|val)\s+(\w+)",
        "import": r"^import\s+",
    },
}


def detect_language(file_path):
    """Detect programming language from file path."""
    filename = os.path.basename(file_path)

    # Check special files first
    if filename in SPECIAL_FILES:
        return SPECIAL_FILES[filename]

    # Check extension
    _, ext = os.path.splitext(file_path)
    if ext.lower() in LANGUAGE_MAP:
        return LANGUAGE_MAP[ext.lower()]

    # Check double extensions (e.g., .tar.gz, .spec.ts)
    parts = filename.split(".")
    if len(parts) > 2:
        ext2 = "." + parts[-2] + "." + parts[-1]
        if ext2.lower() in LANGUAGE_MAP:
            return LANGUAGE_MAP[ext2.lower()]

    return "Unknown"


def is_binary(file_path):
    """Check if file is binary based on extension."""
    _, ext = os.path.splitext(file_path)
    return ext.lower() in BINARY_EXTENSIONS


def is_code_file(file_path):
    """Check if file is a code file worth indexing."""
    lang = detect_language(file_path)
    if lang in ("Unknown", "Binary", "Image", "Audio", "Video", "Archive"):
        return False
    if is_binary(file_path):
        return False
    return True


def get_comment_pattern(language):
    """Get comment pattern for a language."""
    return COMMENT_PATTERNS.get(language, {"single": "#"})


def get_structure_patterns(language):
    """Get code structure patterns for a language."""
    return STRUCTURE_PATTERNS.get(language, {})


def get_all_supported_languages():
    """Return list of all supported languages."""
    return sorted(set(LANGUAGE_MAP.values()) | set(SPECIAL_FILES.values()))
