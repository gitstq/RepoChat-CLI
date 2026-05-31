#!/usr/bin/env python3
"""
Code tokenizer for RepoChat-CLI.
Handles tokenization of code with awareness of programming language syntax.
Zero external dependencies.
"""

import re
import unicodedata


class CodeTokenizer:
    """Tokenizer optimized for code content."""

    # Common programming keywords to preserve
    KEYWORDS = {
        "python": {"def", "class", "if", "else", "elif", "for", "while", "return",
                    "import", "from", "as", "try", "except", "finally", "with",
                    "async", "await", "yield", "lambda", "pass", "break", "continue",
                    "raise", "assert", "in", "not", "and", "or", "is", "global",
                    "nonlocal", "del", "print", "True", "False", "None", "self"},
        "javascript": {"function", "class", "const", "let", "var", "if", "else",
                       "for", "while", "return", "import", "export", "from", "as",
                       "try", "catch", "finally", "throw", "new", "this", "async",
                       "await", "yield", "switch", "case", "break", "continue",
                       "default", "typeof", "instanceof", "void", "delete",
                       "true", "false", "null", "undefined"},
        "go": {"func", "type", "struct", "interface", "package", "import", "if",
               "else", "for", "range", "return", "switch", "case", "default",
               "go", "chan", "select", "defer", "fallthrough", "break",
               "continue", "goto", "map", "var", "const", "nil", "true", "false"},
        "rust": {"fn", "struct", "enum", "trait", "impl", "pub", "mod", "use",
                 "let", "mut", "if", "else", "for", "while", "loop", "match",
                 "return", "break", "continue", "async", "await", "move",
                 "self", "Self", "super", "crate", "where", "type", "const",
                 "static", "true", "false", "unsafe", "extern"},
        "java": {"public", "private", "protected", "static", "final", "abstract",
                 "class", "interface", "enum", "extends", "implements", "if",
                 "else", "for", "while", "return", "new", "this", "super",
                 "try", "catch", "finally", "throw", "throws", "import",
                 "package", "void", "boolean", "int", "long", "double",
                 "float", "char", "byte", "short", "true", "false", "null"},
    }

    def __init__(self, language="unknown"):
        self.language = language.lower()
        self._keywords = set()
        for lang_keywords in self.KEYWORDS.values():
            self._keywords.update(lang_keywords)

    def tokenize(self, text):
        """
        Tokenize code text into meaningful tokens.

        Returns list of tokens suitable for indexing and search.
        """
        if not text:
            return []

        tokens = []

        # Split on whitespace and punctuation, but preserve camelCase/snake_case
        # First, extract string literals (and mark them for special handling)
        # Then extract identifiers, keywords, numbers, operators

        # Normalize unicode
        text = unicodedata.normalize("NFKC", text)

        # Remove comments (simple approach)
        text = self._strip_comments(text)

        # Split into tokens using regex
        # Match: identifiers (camelCase, snake_case, UPPER_CASE), numbers, operators
        pattern = r"""
            ([A-Z][a-z0-9]*(?:[A-Z][a-z0-9]*)*)  |  # camelCase
            ([a-z][a-z0-9]*(?:_[a-z0-9]+)*)        |  # snake_case
            ([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*)        |  # UPPER_CASE
            ([A-Z][a-zA-Z0-9]*)                     |  # PascalCase
            (\b\d+\.?\d*\b)                         |  # numbers
            ([a-z]+)                                |  # remaining lowercase words
            ([+\-*/%=<>!&|^~]+)                     |  # operators
            ([{}\[\]();:,.<>?])                       # punctuation
        """
        matches = re.finditer(pattern, text, re.VERBOSE)

        for match in matches:
            token = match.group(0).strip()
            if token and len(token) > 0:
                # Split camelCase into sub-tokens
                sub_tokens = self._split_camel_case(token)
                tokens.extend(sub_tokens)

        return [t.lower() for t in tokens if t and len(t) > 1]

    def _split_camel_case(self, token):
        """Split camelCase and PascalCase tokens into sub-tokens."""
        # Handle camelCase: myFunctionName -> [myFunctionName, my, Function, Name]
        # Handle snake_case: my_function_name -> [my_function_name, my, function, name]
        # Handle UPPER_CASE: MY_CONSTANT -> [MY_CONSTANT, MY, CONSTANT]

        result = [token]

        # Split camelCase/PascalCase
        # Insert separator before uppercase letters
        parts = re.sub(r'([a-z0-9])([A-Z])', r'\1 \2', token)
        parts = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1 \2', parts)

        sub_parts = parts.split()
        if len(sub_parts) > 1:
            result.extend(sub_parts)

        # Split snake_case
        if "_" in token:
            snake_parts = token.split("_")
            if len(snake_parts) > 1:
                result.extend(p for p in snake_parts if len(p) > 1)

        return result

    def _strip_comments(self, text):
        """Strip comments from code text (simplified)."""
        lines = text.split("\n")
        cleaned = []

        in_multi_line = False
        multi_start = "/*"
        multi_end = "*/"

        for line in lines:
            stripped = line.strip()

            # Single-line comment detection
            if stripped.startswith("#"):
                # Python/Shell/Ruby/YAML comment
                continue
            if stripped.startswith("//"):
                # C-style single-line comment
                continue
            if stripped.startswith("--") and self.language in ("sql", "lua", "haskell"):
                continue

            # Multi-line comment handling
            if in_multi_line:
                end_idx = line.find(multi_end)
                if end_idx != -1:
                    in_multi_line = False
                    line = line[end_idx + len(multi_end):]
                else:
                    continue

            # Check for multi-line comment start
            start_idx = line.find(multi_start)
            if start_idx != -1:
                end_idx = line.find(multi_end, start_idx + len(multi_start))
                if end_idx != -1:
                    line = line[:start_idx] + line[end_idx + len(multi_end):]
                else:
                    line = line[:start_idx]
                    in_multi_line = True

            cleaned.append(line)

        return "\n".join(cleaned)

    def tokenize_query(self, query):
        """Tokenize a natural language query with special handling."""
        tokens = []

        # Normalize
        query = unicodedata.normalize("NFKC", query)

        # Extract quoted phrases
        phrases = re.findall(r'"([^"]+)"', query)
        query = re.sub(r'"[^"]+"', '', query)

        # Extract words
        words = re.findall(r'\b[\w-]+\b', query)

        # Also split camelCase in query
        expanded = []
        for word in words:
            expanded.extend(self._split_camel_case(word))

        tokens = [t.lower() for t in expanded if len(t) > 1]

        return tokens, phrases


class FileTokenizer:
    """Tokenize entire files with context awareness."""

    def __init__(self, language="unknown"):
        self.tokenizer = CodeTokenizer(language)
        self.language = language

    def tokenize_file(self, content, file_path=""):
        """
        Tokenize file content and return structured tokens.

        Returns dict with:
            - tokens: list of all tokens
            - lines: list of (line_number, tokens_in_line)
            - total_lines: int
            - total_tokens: int
        """
        lines = content.split("\n")
        all_tokens = []
        line_tokens = []

        for i, line in enumerate(lines, 1):
            tokens = self.tokenizer.tokenize(line)
            if tokens:
                line_tokens.append((i, tokens))
                all_tokens.extend(tokens)

        return {
            "tokens": all_tokens,
            "lines": line_tokens,
            "total_lines": len(lines),
            "total_tokens": len(all_tokens),
        }
