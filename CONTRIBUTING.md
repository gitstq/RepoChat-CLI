# Contributing to RepoChat-CLI

First off, thank you for considering contributing to RepoChat-CLI! 🎉

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/gitstq/RepoChat-CLI.git
   cd RepoChat-CLI
   ```

2. No external dependencies required! The project uses only Python standard library.

3. Run tests:
   ```bash
   python -m pytest tests/
   ```

## How to Contribute

### Reporting Bugs
- Open a GitHub Issue with a clear description of the bug
- Include steps to reproduce, expected behavior, and actual behavior
- Include your Python version and OS

### Suggesting Features
- Open a GitHub Issue with the `[Feature]` label
- Describe the feature and its use case clearly

### Submitting Code
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Write your code with clear comments
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest tests/`
6. Commit with conventional commits: `git commit -m "feat: add new feature"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Open a Pull Request

### Commit Convention
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/updates
- `chore:` Maintenance tasks

## Code Style
- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all public functions and classes
- Keep functions focused and small
- Zero external dependencies for core functionality

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
