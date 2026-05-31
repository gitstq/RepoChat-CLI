#!/usr/bin/env python3
"""
Interactive TUI session for RepoChat-CLI.
Provides a terminal-based interactive Q&A interface.
Zero external dependencies.
"""

import sys
import os


class InteractiveSession:
    """Interactive terminal Q&A session."""

    def __init__(self, engine):
        """
        Initialize interactive session.

        Args:
            engine: CodeSearchEngine instance with loaded index
        """
        self.engine = engine
        self.running = True
        self.history = []
        self._setup_completions()

    def run(self):
        """Run the interactive session main loop."""
        from utils import console, print_banner

        print_banner()

        stats = self.engine.get_stats()
        repo_name = stats["repo_name"]

        console.print(f"[bold green]🦞 RepoChat Interactive Mode[/bold green]\n")
        console.print(f"  📂 Repository: [bold]{repo_name}[/bold]")
        console.print(f"  📄 Files: {stats['total_files']} | "
                      f"Lines: {stats['total_lines']:,} | "
                      f"Structures: {stats['total_structures']}")
        console.print(f"  📝 Languages: {', '.join(stats['languages'][:8])}")
        console.print(f"\n[dim]Type your question and press Enter. Commands:[/dim]")
        console.print(f"  [cyan]/help[/cyan]    - Show available commands")
        console.print(f"  [cyan]/stats[/cyan]   - Show index statistics")
        console.print(f"  [cyan]/top <n>[/cyan] - Set number of results (default: 5)")
        console.print(f"  [cyan]/format[/cyan]   - Toggle output format")
        console.print(f"  [cyan]/history[/cyan]  - Show search history")
        console.print(f"  [cyan]/quit[/cyan]    - Exit interactive mode")
        console.print(f"  [cyan]Ctrl+C[/cyan]    - Exit\n")

        top_k = 5
        output_format = "terminal"

        while self.running:
            try:
                query = self._read_input(f"[bold cyan]🦞 [{repo_name}]>[/bold cyan] ")
            except (EOFError, KeyboardInterrupt):
                console.print("\n[dim]Goodbye![/dim]")
                break

            if not query.strip():
                continue

            # Handle commands
            if query.startswith("/"):
                self._handle_command(query.strip(), stats)
                continue

            # Search
            self.history.append(query)
            console.print(f"\n[bold]🔍 Searching:[/bold] {query}\n")

            results = self.engine.search(query, top_k=top_k)

            if not results:
                console.print("[yellow]![/yellow] No relevant results found.\n")
                continue

            # Display results
            self._display_results(results, output_format)

            console.print()  # Blank line

    def _handle_command(self, command, stats):
        """Handle slash commands."""
        from utils import console

        cmd = command.lower().split()[0]
        args = command.split()[1:] if len(command.split()) > 1 else []

        if cmd in ("/help", "/h", "/?"):
            console.print("\n[bold]Available Commands:[/bold]")
            console.print("  [cyan]/help[/cyan]     - Show this help message")
            console.print("  [cyan]/stats[/cyan]    - Show index statistics")
            console.print("  [cyan]/top <n>[/cyan]  - Set number of results (1-20)")
            console.print("  [cyan]/format[/cyan]   - Toggle output format (terminal/json/markdown)")
            console.print("  [cyan]/history[/cyan]  - Show search history")
            console.print("  [cyan]/clear[/cyan]    - Clear search history")
            console.print("  [cyan]/quit[/cyan]     - Exit interactive mode")
            console.print("  [cyan]Ctrl+C[/cyan]     - Exit\n")

        elif cmd == "/stats":
            console.print(f"\n[bold cyan]📊 Index Statistics:[/bold cyan]")
            console.print(f"  📂 Repository: [bold]{stats['repo_name']}[/bold]")
            console.print(f"  📄 Files indexed: [bold]{stats['total_files']}[/bold]")
            console.print(f"  📝 Total lines: [bold]{stats['total_lines']:,}[/bold]")
            console.print(f"  🔤 Total tokens: [bold]{stats['total_tokens']:,}[/bold]")
            console.print(f"  📋 Searchable documents: [bold]{stats['total_documents']:,}[/bold]")
            console.print(f"  🏗  Code structures: [bold]{stats['total_structures']:,}[/bold]")
            console.print(f"  🌐 Languages: [bold]{', '.join(stats['languages'])}[/bold]")
            console.print(f"  📅 Indexed at: [dim]{stats['indexed_at']}[/dim]\n")

        elif cmd == "/history":
            if not self.history:
                console.print("[yellow]![/yellow] No search history.\n")
            else:
                console.print(f"\n[bold cyan]📜 Search History:[/bold cyan]\n")
                for i, q in enumerate(self.history, 1):
                    console.print(f"  {i:>3}. {q}")
                console.print()

        elif cmd == "/clear":
            self.history = []
            console.print("[green]✓[/green] History cleared.\n")

        elif cmd == "/quit" or cmd == "/exit" or cmd == "/q":
            self.running = False
            console.print("[dim]Goodbye![/dim]\n")

        else:
            console.print(f"[yellow]![/yellow] Unknown command: {cmd}. Type /help for available commands.\n")

    def _display_results(self, results, output_format="terminal"):
        """Display search results."""
        from utils import console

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
            return

        for i, r in enumerate(results, 1):
            score_pct = r["score"] * 100
            if score_pct >= 70:
                score_color = "green"
            elif score_pct >= 40:
                score_color = "yellow"
            else:
                score_color = "dim"

            console.print(f"[bold cyan]Result {i}[/bold cyan] [{score_color}]Score: {r['score']:.4f}[/{score_color}]")
            console.print(f"  📄 [bold]{r['file_path']}[/bold]:{r['line_number']} "
                          f"[dim]({r.get('language', 'unknown')})[/dim]")

            # Show context with line numbers
            for line in r["context"].split("\n"):
                if "→" in line[:6]:
                    console.print(f"  [bold green]{line}[/bold green]")
                else:
                    console.print(f"  [dim]{line}[/dim]")
            console.print()

    def _read_input(self, prompt):
        """Read user input with prompt. Handles multi-line input."""
        from utils import console

        try:
            line = input(prompt)
            return line
        except EOFError:
            raise
        except KeyboardInterrupt:
            raise

    def _setup_completions(self):
        """Setup tab completion if available (Unix only)."""
        try:
            import readline
            readline.parse_and_bind("tab: complete")
            readline.set_completer(self._completer)
        except ImportError:
            pass

    def _completer(self, text, state):
        """Simple completer for interactive mode."""
        options = ["/help", "/stats", "/top", "/format", "/history", "/clear", "/quit"]
        if text.startswith("/"):
            matches = [o for o in options if o.startswith(text)]
        else:
            # Suggest from history
            matches = [h for h in self.history if h.startswith(text)]

        if state < len(matches):
            return matches[state]
        return None
