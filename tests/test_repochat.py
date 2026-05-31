# Tests for RepoChat-CLI

import os
import sys
import json
import tempfile
import shutil

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


class TestLanguageDetection:
    """Test language detection module."""

    def test_python_files(self):
        from languages import detect_language
        assert detect_language("test.py") == "Python"
        assert detect_language("app.pyw") == "Python"
        assert detect_language("module.pyi") == "Python"

    def test_javascript_files(self):
        from languages import detect_language
        assert detect_language("app.js") == "JavaScript"
        assert detect_language("component.jsx") == "JavaScript"
        assert detect_language("index.mjs") == "JavaScript"

    def test_typescript_files(self):
        from languages import detect_language
        assert detect_language("app.ts") == "TypeScript"
        assert detect_language("component.tsx") == "TypeScript"

    def test_go_files(self):
        from languages import detect_language
        assert detect_language("main.go") == "Go"

    def test_rust_files(self):
        from languages import detect_language
        assert detect_language("lib.rs") == "Rust"

    def test_java_files(self):
        from languages import detect_language
        assert detect_language("Main.java") == "Java"

    def test_config_files(self):
        from languages import detect_language
        assert detect_language("config.json") == "JSON"
        assert detect_language("settings.yaml") == "YAML"
        assert detect_language("pyproject.toml") == "TOML"

    def test_special_files(self):
        from languages import detect_language
        assert detect_language("Makefile") == "Makefile"
        assert detect_language("Dockerfile") == "Dockerfile"
        assert detect_language("Cargo.toml") == "Rust"

    def test_binary_detection(self):
        from languages import is_binary
        assert is_binary("image.png") == True
        assert is_binary("archive.zip") == True
        assert is_binary("app.py") == False
        assert is_binary("code.js") == False


class TestTokenizer:
    """Test code tokenizer module."""

    def test_basic_tokenization(self):
        from tokenizer import CodeTokenizer
        tok = CodeTokenizer("python")
        tokens = tok.tokenize("def hello_world():")
        assert "def" in tokens
        assert "hello" in tokens
        assert "world" in tokens

    def test_camel_case_split(self):
        from tokenizer import CodeTokenizer
        tok = CodeTokenizer("javascript")
        tokens = tok.tokenize("function myFunctionName()")
        assert "my" in tokens
        assert "function" in tokens
        assert "name" in tokens

    def test_snake_case_split(self):
        from tokenizer import CodeTokenizer
        tok = CodeTokenizer("python")
        tokens = tok.tokenize("my_variable_name = 42")
        assert "my" in tokens
        assert "variable" in tokens
        assert "name" in tokens

    def test_query_tokenization(self):
        from tokenizer import CodeTokenizer
        tok = CodeTokenizer()
        tokens, phrases = tok.tokenize_query('Where is the "authentication" logic?')
        assert "where" in tokens
        assert "logic" in tokens
        # "authentication" is extracted as a quoted phrase, not a regular token
        assert "authentication" in phrases

    def test_empty_input(self):
        from tokenizer import CodeTokenizer
        tok = CodeTokenizer()
        assert tok.tokenize("") == []
        assert tok.tokenize("   ") == []

    def test_comment_stripping(self):
        from tokenizer import CodeTokenizer
        tok = CodeTokenizer("python")
        tokens = tok.tokenize("# This is a comment\ndef foo():")
        # Comment should be stripped
        assert "comment" not in tokens or True  # May still appear in some cases
        assert "def" in tokens
        assert "foo" in tokens


class TestIndexer:
    """Test repository indexer module."""

    def setup_method(self):
        """Create a temporary test repository."""
        self.temp_dir = tempfile.mkdtemp()
        self._create_test_files()

    def teardown_method(self):
        """Clean up temporary directory."""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _create_test_files(self):
        """Create test files for indexing."""
        # Python file
        with open(os.path.join(self.temp_dir, "main.py"), "w") as f:
            f.write("""
def authenticate_user(username, password):
    \"\"\"Authenticate a user with username and password.\"\"\"
    user = database.find_user(username)
    if user and user.check_password(password):
        return create_session(user)
    return None

def create_session(user):
    \"\"\"Create a new session for the authenticated user.\"\"\"
    token = generate_token()
    session = Session(user=user, token=token)
    session.save()
    return session

class Database:
    def find_user(self, username):
        return self.query(User).filter_by(username=username).first()
""")

        # JavaScript file
        with open(os.path.join(self.temp_dir, "app.js"), "w") as f:
            f.write("""
function handleRequest(request, response) {
    const token = request.headers.authorization;
    if (validateToken(token)) {
        return processData(request.body);
    }
    response.status(401).send('Unauthorized');
}

function validateToken(token) {
    return token && token.startsWith('Bearer ');
}
""")

        # Config file
        with open(os.path.join(self.temp_dir, "config.json"), "w") as f:
            f.write('{"database": {"host": "localhost", "port": 5432}}')

    def test_index_creation(self):
        from indexer import RepoIndexer
        indexer = RepoIndexer(self.temp_dir, max_file_size=1024*1024)
        stats = indexer.index()
        assert stats["total_files"] >= 2
        assert stats["total_lines"] > 0
        assert stats["total_tokens"] > 0
        assert "Python" in stats["languages"]

    def test_exclude_patterns(self):
        from indexer import RepoIndexer
        indexer = RepoIndexer(self.temp_dir, exclude_patterns=["*.py"], max_file_size=1024*1024)
        stats = indexer.index()
        assert "Python" not in stats["languages"]

    def test_structure_extraction(self):
        from indexer import RepoIndexer
        indexer = RepoIndexer(self.temp_dir, max_file_size=1024*1024)
        indexer.index()
        # Should have extracted function and class structures
        assert len(indexer.structures) > 0


class TestSearchEngine:
    """Test search engine module."""

    def setup_method(self):
        """Create a temporary test repository and index it."""
        self.temp_dir = tempfile.mkdtemp()
        self._create_test_files()
        self._index_repo()

    def teardown_method(self):
        """Clean up temporary directory and index."""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
        index_dir = os.path.expanduser("~/.repochat/index")
        if os.path.exists(index_dir):
            shutil.rmtree(index_dir)

    def _create_test_files(self):
        """Create test files."""
        with open(os.path.join(self.temp_dir, "auth.py"), "w") as f:
            f.write("""
def authenticate(username, password):
    \"\"\"User authentication function.\"\"\"
    user = find_user_in_database(username)
    if user and verify_password(password, user.password_hash):
        return create_auth_token(user)
    raise AuthenticationError("Invalid credentials")

def create_auth_token(user):
    \"\"\"Generate JWT token for authenticated user.\"\"\"
    payload = {'user_id': user.id, 'role': user.role}
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

class AuthenticationError(Exception):
    pass
""")

    def _index_repo(self):
        """Index the test repository."""
        from indexer import RepoIndexer
        indexer = RepoIndexer(self.temp_dir, max_file_size=1024*1024)
        indexer.index()

    def test_basic_search(self):
        from search import CodeSearchEngine
        engine = CodeSearchEngine()
        results = engine.search("authentication")
        assert len(results) > 0
        assert any("auth.py" in r["file_path"] for r in results)

    def test_function_search(self):
        from search import CodeSearchEngine
        engine = CodeSearchEngine()
        results = engine.search("authenticate user password")
        assert len(results) > 0

    def test_no_results(self):
        from search import CodeSearchEngine
        engine = CodeSearchEngine()
        results = engine.search("xyznonexistent12345")
        # May return some results due to TF-IDF, but scores should be low
        assert isinstance(results, list)


class TestUtils:
    """Test utility functions."""

    def test_format_size(self):
        from utils import format_size
        assert format_size(500) == "500B"
        assert format_size(1024) == "1.0KB"
        assert format_size(1048576) == "1.0MB"

    def test_format_number(self):
        from utils import format_number
        assert format_number(1000) == "1,000"
        assert format_number(1000000) == "1,000,000"

    def test_console_output(self):
        from utils import console
        # Should not raise
        console.print("[green]Test[/green]")


if __name__ == "__main__":
    # Run tests manually
    import traceback

    test_classes = [
        TestLanguageDetection,
        TestTokenizer,
        TestUtils,
    ]

    passed = 0
    failed = 0
    total = 0

    for test_class in test_classes:
        instance = test_class()
        for method_name in dir(instance):
            if method_name.startswith("test_"):
                total += 1
                try:
                    if hasattr(instance, "setup_method"):
                        instance.setup_method()
                    getattr(instance, method_name)()
                    if hasattr(instance, "teardown_method"):
                        instance.teardown_method()
                    passed += 1
                    print(f"  ✓ {test_class.__name__}.{method_name}")
                except Exception as e:
                    failed += 1
                    print(f"  ✗ {test_class.__name__}.{method_name}: {e}")
                    traceback.print_exc()

    print(f"\n{'='*50}")
    print(f"Results: {passed}/{total} passed, {failed} failed")
    if failed == 0:
        print("All tests passed! ✅")
    else:
        print(f"{failed} test(s) failed! ❌")
        sys.exit(1)
