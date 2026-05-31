#!/usr/bin/env python3
"""
RepoChat-CLI - Lightweight Terminal AI Code Repository Intelligent Q&A Engine
轻量级终端AI代码仓库智能问答引擎

Usage:
    repochat index <repo_path> [--exclude <patterns>] [--max-size <kb>]
    repochat ask <question> [--top <n>] [--format <fmt>] [--llm <url>]
    repochat interactive [--repo <path>]
    repochat stats [--repo <path>]
    repochat clear
    repochat version
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class Args:
    """Simple args wrapper for dict-based parsed arguments."""
    def __init__(self, data):
        self._data = data

    def __getattr__(self, key):
        return self._data.get(key)


def main():
    """Main entry point for RepoChat-CLI."""
    from cli import parse_args
    from indexer import RepoIndexer
    from search import CodeSearchEngine
    from tui import InteractiveSession
    from utils import console, print_banner

    args = Args(parse_args())

    if not args.command:
        print_banner()
        console.print("[bold cyan]RepoChat-CLI[/bold cyan] - AI Code Repository Q&A Engine")
        console.print("Use [bold]repochat --help[/bold] to see available commands.\n")
        sys.exit(0)

    if args.command == "version":
        from __init__ import __version__
        console.print(f"RepoChat-CLI v{__version__}")
        sys.exit(0)

    if args.command == "clear":
        index_dir = os.path.expanduser("~/.repochat/index")
        if os.path.exists(index_dir):
            import shutil
            shutil.rmtree(index_dir)
            console.print("[green]✓[/green] Index cache cleared.")
        else:
            console.print("[yellow]![/yellow] No index cache found.")
        sys.exit(0)

    if args.command == "index":
        print_banner()
        repo_path = os.path.abspath(args.repo_path)
        if not os.path.isdir(repo_path):
            console.print(f"[red]✗[/red] Repository path not found: {repo_path}")
            sys.exit(1)

        exclude = args.exclude.split(",") if args.exclude else []
        max_size = args.max_size * 1024 if args.max_size else 512 * 1024

        console.print(f"[bold cyan]📦 Indexing repository:[/bold cyan] {repo_path}")
        console.print(f"[dim]Exclude patterns: {exclude or 'default'}[/dim]")
        console.print(f"[dim]Max file size: {max_size // 1024}KB[/dim]\n")

        indexer = RepoIndexer(repo_path, exclude_patterns=exclude, max_file_size=max_size)
        stats = indexer.index()

        console.print(f"\n[bold green]✓ Indexing complete![/bold green]")
        console.print(f"  📄 Files indexed: [bold]{stats['total_files']}[/bold]")
        console.print(f"  📝 Total lines:  [bold]{stats['total_lines']}[/bold]")
        console.print(f"  🔤 Total tokens: [bold]{stats['total_tokens']}[/bold]")
        console.print(f"  📂 Languages:    [bold]{', '.join(stats['languages'])}[/bold]")
        console.print(f"  ⏱  Time elapsed: [bold]{stats['elapsed']:.2f}s[/bold]")
        console.print(f"\n[dim]Index saved to: ~/.repochat/index/{os.path.basename(repo_path)}[/dim]")
        sys.exit(0)

    if args.command == "stats":
        index_dir = os.path.expanduser("~/.repochat/index")
        if not os.path.exists(index_dir):
            console.print("[yellow]![/yellow] No index found. Run 'repochat index <path>' first.")
            sys.exit(1)

        import json
        repos = [d for d in os.listdir(index_dir) if os.path.isdir(os.path.join(index_dir, d))]
        if not repos:
            console.print("[yellow]![/yellow] No indexed repositories found.")
            sys.exit(1)

        console.print(f"[bold cyan]📊 Indexed Repositories:[/bold cyan]\n")
        for repo in sorted(repos):
            meta_path = os.path.join(index_dir, repo, "meta.json")
            if os.path.exists(meta_path):
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                console.print(f"  📂 [bold]{repo}[/bold]")
                console.print(f"     Files: {meta.get('total_files', '?')} | "
                              f"Lines: {meta.get('total_lines', '?')} | "
                              f"Languages: {', '.join(meta.get('languages', []))}")
                console.print(f"     [dim]Indexed: {meta.get('indexed_at', '?')}[/dim]\n")
        sys.exit(0)

    if args.command == "ask":
        print_banner()
        question = args.question
        top_k = args.top
        output_format = args.format
        llm_url = args.llm

        engine = CodeSearchEngine()
        if not engine.has_index():
            console.print("[yellow]![/yellow] No index found. Run 'repochat index <path>' first.")
            sys.exit(1)

        console.print(f"[bold cyan]🔍 Searching:[/bold cyan] {question}\n")

        results = engine.search(question, top_k=top_k)

        if not results:
            console.print("[yellow]![/yellow] No relevant results found.")
            sys.exit(0)

        if output_format == "json":
            import json
            output = []
            for r in results:
                output.append({
                    "file": r["file_path"],
                    "line": r["line_number"],
                    "score": round(r["score"], 4),
                    "context": r["context"],
                    "language": r.get("language", "unknown")
                })
            console.print(json.dumps(output, indent=2, ensure_ascii=False))
        elif output_format == "markdown":
            console.print(f"# Search Results for: {question}\n")
            for i, r in enumerate(results, 1):
                console.print(f"## Result {i} (Score: {r['score']:.4f})\n")
                console.print(f"**File:** `{r['file_path']}` (Line {r['line_number']})\n")
                console.print(f"**Language:** {r.get('language', 'unknown')}\n")
                console.print(f"```{r.get('language', '')}")
                console.print(r["context"])
                console.print("```\n")
        else:
            for i, r in enumerate(results, 1):
                score_bar = "█" * int(r["score"] * 20) + "░" * (20 - int(r["score"] * 20))
                console.print(f"[bold cyan]Result {i}[/bold cyan] [{score_bar}] "
                              f"Score: {r['score']:.4f}")
                console.print(f"  📄 [bold]{r['file_path']}[/bold]:{r['line_number']} "
                              f"[dim]({r.get('language', 'unknown')})[/dim]")
                # Show context with syntax-like formatting
                for line in r["context"].split("\n"):
                    console.print(f"  [dim]|[/dim] {line}")
                console.print()

        # LLM-powered answer if URL provided
        if llm_url:
            console.print("[bold cyan]🤖 Generating AI answer...[/bold cyan]\n")
            answer = engine.ask_llm(question, results, llm_url)
            if answer:
                console.print(f"[bold green]💡 AI Answer:[/bold green]\n")
                console.print(answer)
            else:
                console.print("[red]✗[/red] Failed to get AI answer. Check your LLM endpoint.")

        sys.exit(0)

    if args.command == "interactive":
        print_banner()
        engine = CodeSearchEngine()
        if not engine.has_index():
            console.print("[yellow]![/yellow] No index found. Run 'repochat index <path>' first.")
            sys.exit(1)

        session = InteractiveSession(engine)
        session.run()
        sys.exit(0)


if __name__ == "__main__":
    main()
