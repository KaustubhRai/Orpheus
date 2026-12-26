"""Command-line interface for Orpheus."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from orpheus import __version__
from orpheus.storage.projects import ProjectAlreadyExistsError, initialize_project

app = typer.Typer(
    name="orpheus",
    help="Application-aware security research and test planning.",
    no_args_is_help=True,
    invoke_without_command=True,
    add_completion=True,
)
console = Console()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        help="Show the Orpheus version and exit.",
        is_eager=True,
    ),
) -> None:
    """Orpheus: know the application, find what to break."""
    if version:
        console.print(f"Orpheus {__version__}")
        raise typer.Exit()


@app.command()
def init(
    name: Annotated[
        str,
        typer.Argument(help="Name of the application or assessment project."),
    ],
    workspace: Annotated[
        Path,
        typer.Option(
            "--workspace",
            "-w",
            help="Directory where the project folder will be created.",
            file_okay=False,
        ),
    ] = Path("projects"),
    database: Annotated[
        Path,
        typer.Option(
            "--database",
            "-d",
            help="Path to the SQLite metadata database.",
            dir_okay=False,
        ),
    ] = Path(".orpheus/orpheus.db"),
) -> None:
    """Initialize a project and register it in the local SQLite database."""
    try:
        project_path = initialize_project(name, workspace, database)
    except ProjectAlreadyExistsError as exc:
        console.print(f"[bold red]Project not created:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc
    except (OSError, ValueError) as exc:
        console.print(f"[bold red]Initialization failed:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc

    console.print("[bold green]Project initialized.[/bold green]")
    console.print(f"Name: [bold]{name.strip()}[/bold]")
    console.print(f"Location: {project_path}")
    console.print(f"Manifest: {project_path / 'project.json'}")
    console.print("Next: describe the application and build its context.")


if __name__ == "__main__":
    app()
