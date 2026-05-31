#!/usr/bin/env python3
"""
CLI argument parser for RepoChat-CLI.
Zero-dependency argument parsing using only Python standard library.
"""

import sys


def parse_args():
    """Parse command-line arguments without external dependencies."""
    args = {
        "command": None,
        "repo_path": ".",
        "exclude": None,
        "max_size": 512,
        "question": "",
        "top": 5,
        "format": "terminal",
        "llm": None,
    }

    argv = sys.argv[1:]

    if not argv:
        return args

    # Parse command
    cmd = argv[0].lower()
    if cmd in ("index", "ask", "interactive", "stats", "clear", "version", "--help", "-h"):
        if cmd in ("--help", "-h"):
            print_help()
            sys.exit(0)
        args["command"] = cmd
    else:
        print(f"Unknown command: {cmd}")
        print("Run 'repochat --help' for usage information.")
        sys.exit(1)

    # Parse options
    i = 1
    while i < len(argv):
        arg = argv[i]

        if arg == "--exclude" and i + 1 < len(argv):
            args["exclude"] = argv[i + 1]
            i += 2
        elif arg == "--max-size" and i + 1 < len(argv):
            try:
                args["max_size"] = int(argv[i + 1])
            except ValueError:
                print(f"Invalid max-size value: {argv[i + 1]}")
                sys.exit(1)
            i += 2
        elif arg == "--top" and i + 1 < len(argv):
            try:
                args["top"] = int(argv[i + 1])
            except ValueError:
                print(f"Invalid top value: {argv[i + 1]}")
                sys.exit(1)
            i += 2
        elif arg == "--format" and i + 1 < len(argv):
            fmt = argv[i + 1].lower()
            if fmt in ("terminal", "json", "markdown"):
                args["format"] = fmt
            else:
                print(f"Invalid format: {fmt}. Use: terminal, json, markdown")
                sys.exit(1)
            i += 2
        elif arg == "--llm" and i + 1 < len(argv):
            args["llm"] = argv[i + 1]
            i += 2
        elif arg == "--repo" and i + 1 < len(argv):
            args["repo_path"] = argv[i + 1]
            i += 2
        elif arg.startswith("--"):
            print(f"Unknown option: {arg}")
            sys.exit(1)
        elif args["command"] == "index" and args["repo_path"] == ".":
            args["repo_path"] = arg
            i += 1
        elif args["command"] == "ask" and not args["question"]:
            args["question"] = arg
            i += 1
        else:
            i += 1

    return args


def print_help():
    """Print help information."""
    help_text = """
[bold cyan]RepoChat-CLI[/bold cyan] - Lightweight Terminal AI Code Repository Intelligent Q&A Engine
轻量级终端AI代码仓库智能问答引擎

[bold]Usage:[/bold]
  repochat index <repo_path> [options]     Index a code repository
  repochat ask <question> [options]        Ask a question about indexed code
  repochat interactive [options]           Start interactive Q&A session
  repochat stats [options]                  Show indexed repository statistics
  repochat clear                            Clear all cached indexes
  repochat version                          Show version info

[bold]Commands:[/bold]
  [cyan]index[/cyan] <path>       Build a semantic index of the code repository
  [cyan]ask[/cyan] <question>     Search indexed code and optionally get AI answers
  [cyan]interactive[/cyan]         Start an interactive TUI Q&A session
  [cyan]stats[/cyan]              Display statistics of indexed repositories
  [cyan]clear[/cyan]              Remove all cached index data
  [cyan]version[/cyan]           Display version information

[bold]Options:[/bold]
  [cyan]--exclude[/cyan] <patterns>     Comma-separated glob patterns to exclude (e.g., "test_*,*.min.js")
  [cyan]--max-size[/cyan] <kb>          Maximum file size to index in KB (default: 512)
  [cyan]--top[/cyan] <n>                Number of top results to return (default: 5)
  [cyan]--format[/cyan] <fmt>           Output format: terminal, json, markdown (default: terminal)
  [cyan]--llm[/cyan] <url>             LLM API endpoint for AI-powered answers (e.g., http://localhost:11434)
  [cyan]--repo[/cyan] <path>            Repository path (for interactive/stats)

[bold]Examples:[/bold]
  repochat index ./my-project
  repochat index ./my-project --exclude "node_modules,dist,*.min.js" --max-size 256
  repochat ask "Where is the authentication logic?"
  repochat ask "How does the database connection work?" --top 10 --format json
  repochat ask "Explain the error handling" --llm http://localhost:11434
  repochat interactive
  repochat stats

[bold]Supported Languages:[/bold]
  Python, JavaScript, TypeScript, Go, Rust, Java, C, C++, Ruby, PHP, Swift,
  Kotlin, Shell, YAML, JSON, TOML, Markdown, HTML, CSS, SQL, and 30+ more

[bold]License:[/bold] MIT
"""
    try:
        from utils import console
        console.print(help_text)
    except ImportError:
        print(help_text)
