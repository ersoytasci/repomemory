from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from repomemory import __version__
from repomemory.core.scan_pipeline import run_scan
from repomemory.integrations.git_hook import (
    install_post_commit_hook,
    uninstall_post_commit_hook,
)

app = typer.Typer(
    name="repomemory",
    help="Architectural memory for AI coding assistants.",
    no_args_is_help=True,
)
console = Console(quiet=False)


@app.callback()
def main() -> None:
    """RepoMemory CLI."""


@app.command()
def scan(
    path: Path = typer.Argument(
        Path("."),
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
        help="Repository root to scan",
    ),
    output: Path = typer.Option(
        Path(".memory"),
        "--output",
        "-o",
        help="Directory for generated memory files",
    ),
    cursor: bool = typer.Option(
        True,
        "--cursor/--no-cursor",
        help="Install or refresh Cursor rule pointing at .memory/",
    ),
    git_days: int = typer.Option(
        90,
        "--git-days",
        min=1,
        max=3650,
        help="How many days of git history to analyze",
    ),
    no_git: bool = typer.Option(
        False,
        "--no-git",
        help="Skip git history analysis",
    ),
    llm: bool = typer.Option(
        False,
        "--llm",
        help="Generate AI summary via LiteLLM (requires API key)",
    ),
    model: str | None = typer.Option(
        None,
        "--model",
        help="LiteLLM model id (default: REPOMEMORY_MODEL or gpt-4o-mini)",
    ),
    fix_gitignore: bool = typer.Option(
        False,
        "--fix-gitignore",
        help="Append .memory/ to target repo .gitignore if missing",
    ),
    quiet: bool = typer.Option(
        False,
        "--quiet",
        "-q",
        help="Minimal CLI output (for git hooks)",
    ),
) -> None:
    """Scan a repository and generate architectural memory."""
    root = path.resolve()
    if not quiet:
        console.print(Panel.fit(f"[bold]RepoMemory scan[/bold]\n{root}", border_style="cyan"))

    analysis, project_md, policy_messages = run_scan(
        root,
        output=output,
        cursor=cursor,
        git_days=git_days,
        no_git=no_git,
        llm=llm,
        llm_model=model,
        fix_gitignore=fix_gitignore,
    )
    memory_dir = project_md.parent

    if not quiet:
        for msg in policy_messages:
            console.print(f"[yellow]git policy:[/yellow] {msg}")
        _print_outputs(analysis, memory_dir, llm=llm)
    elif not project_md.exists():
        raise typer.Exit(1)


@app.command("install-hook")
def install_hook(
    path: Path = typer.Argument(
        Path("."),
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
        help="Git repository to install post-commit hook",
    ),
    repomemory_home: Path | None = typer.Option(
        None,
        "--repomemory-home",
        envvar="REPOMEMORY_HOME",
        help="Path to repo_memory project (for Docker scan from hook)",
    ),
    no_docker: bool = typer.Option(
        False,
        "--no-docker",
        help="Use local repomemory binary instead of Docker in hook",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        help="Overwrite existing post-commit hook",
    ),
) -> None:
    """Install git post-commit hook to auto-refresh .memory/ after each commit."""
    hook = install_post_commit_hook(
        path.resolve(),
        repomemory_home=repomemory_home,
        use_docker=not no_docker,
        force=force,
    )
    console.print(f"[green]✓[/green] Installed post-commit hook: [bold]{hook}[/bold]")
    console.print("[dim]Each commit will run: repomemory scan --no-cursor[/dim]")


@app.command("uninstall-hook")
def uninstall_hook(
    path: Path = typer.Argument(
        Path("."),
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
) -> None:
    """Remove RepoMemory block from post-commit hook."""
    if uninstall_post_commit_hook(path.resolve()):
        console.print("[green]✓[/green] RepoMemory hook removed")
    else:
        console.print("[dim]No RepoMemory hook found[/dim]")


@app.command()
def version() -> None:
    """Show version."""
    console.print(f"repomemory {__version__}")


def _print_outputs(analysis, memory_dir: Path, *, llm: bool) -> None:
    _print_summary(analysis)
    console.print(f"\n[green]✓[/green] Memory written to [bold]{memory_dir / 'project.md'}[/bold]")
    if analysis.git and analysis.git.available:
        console.print(f"[green]✓[/green] Git history: [bold]{memory_dir / 'history.md'}[/bold]")
    if analysis.domain_map and analysis.domain_map.available:
        console.print(f"[green]✓[/green] Domains: [bold]{memory_dir / 'domains.md'}[/bold]")
    if analysis.codebase and analysis.codebase.available:
        console.print(
            f"[green]✓[/green] Codebase ({analysis.codebase.stack}): "
            f"[bold]{memory_dir / 'codebase.md'}[/bold]"
        )
    if analysis.laravel and analysis.laravel.available:
        console.print(f"[green]✓[/green] Laravel detail: [bold]{memory_dir / 'laravel.md'}[/bold]")
    if analysis.contradictions:
        console.print(
            f"[yellow]![/yellow] {len(analysis.contradictions)} contradiction(s): "
            f"[bold]{memory_dir / 'contradictions.md'}[/bold]"
        )
    if llm and analysis.llm:
        if analysis.llm.available:
            console.print(f"[green]✓[/green] LLM insights: [bold]{memory_dir / 'insights.md'}[/bold]")
        elif analysis.llm.error:
            console.print(f"[yellow]LLM skipped:[/yellow] {analysis.llm.error}")
    console.print(f"[green]✓[/green] Timeline: [bold]{memory_dir / 'timeline.jsonl'}[/bold]")


def _print_summary(analysis) -> None:
    table = Table(title="Detection summary", show_header=True, header_style="bold magenta")
    table.add_column("Category", style="dim")
    table.add_column("Findings")

    table.add_row("Frameworks", "\n".join(analysis.frameworks) or "—")
    table.add_row("Patterns", "\n".join(analysis.patterns[:12]) or "—")
    if len(analysis.patterns) > 12:
        table.add_row("", f"[dim]+{len(analysis.patterns) - 12} more[/dim]")
    table.add_row("Files", f"{analysis.scan.total_files:,}")
    if analysis.contradictions:
        table.add_row("Contradictions", str(len(analysis.contradictions)))
    if analysis.domain_map and analysis.domain_map.available:
        table.add_row("Domains", str(len(analysis.domain_map.domains)))

    console.print(table)


if __name__ == "__main__":
    app()
