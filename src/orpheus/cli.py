"""Command-line interface for Orpheus."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

from pydantic import ValidationError
from rich.console import Console
from rich.json import JSON
from rich.panel import Panel
import typer

from orpheus import __version__
from orpheus.config.settings import get_settings
from orpheus.engines.context import ContextEvidenceError, ContextInterviewService
from orpheus.providers.llm.base import LLMProviderError
from orpheus.providers.llm.factory import create_llm_provider
from orpheus.storage.contexts import (
    ContextArtifactError,
    approve_context_artifact,
    load_context_artifact,
    save_context_artifact,
    verify_context_approval,
)
from orpheus.storage.projects import (
    ProjectAlreadyExistsError,
    initialize_project,
    slugify_project_name,
)

app = typer.Typer(
    name="orpheus",
    help="Application-aware security research and test planning.",
    no_args_is_help=True,
    invoke_without_command=True,
    add_completion=True,
)
context_app = typer.Typer(
    name="context",
    help="Build, inspect, and approve application context.",
    no_args_is_help=True,
)
app.add_typer(context_app, name="context")
console = Console()


def _project_directory(project: str, workspace: Path) -> Path:
    slug = slugify_project_name(project)
    workspace_path = workspace.expanduser().resolve()
    project_path = (workspace_path / slug).resolve()
    if workspace_path not in project_path.parents:
        raise ValueError("Project path resolves outside the configured workspace.")
    manifest_path = project_path / "project.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(
            f"Project '{project}' was not found at {project_path}. "
            "Create it first with 'orpheus init'."
        )
    return project_path


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            help="Show the Orpheus version and exit.",
            is_eager=True,
        ),
    ] = False,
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


@context_app.command("create")
def context_create(
    project: Annotated[str, typer.Argument(help="Existing project name or slug.")],
    description_file: Annotated[
        Path | None,
        typer.Option(
            "--description-file",
            "-f",
            help="Markdown or text file containing the application's description.",
            exists=True,
            dir_okay=False,
            readable=True,
        ),
    ] = None,
    workspace: Annotated[
        Path,
        typer.Option(
            "--workspace",
            "-w",
            help="Project workspace directory (same value used with 'orpheus init').",
            file_okay=False,
        ),
    ] = Path("projects"),
    force: Annotated[
        bool,
        typer.Option("--force", help="Replace an existing context artifact."),
    ] = False,
) -> None:
    """Interview the user and create application_context.json."""
    try:
        project_path = _project_directory(project, workspace)
        context_path = project_path / "application_context.json"
        if context_path.exists():
            if not force:
                raise FileExistsError(
                    f"{context_path} already exists. Use --force to replace it and reset approval."
                )
            if not typer.confirm(
                "Replace the existing context? Any previous review or approval will be reset.",
                default=False,
            ):
                console.print("Context replacement cancelled.")
                raise typer.Exit(code=1)

        manifest = json.loads((project_path / "project.json").read_text(encoding="utf-8"))
        if description_file is not None:
            description = description_file.read_text(encoding="utf-8").strip()
        else:
            console.print(
                "Describe what the application does, its main users, important workflows, "
                "and any known technologies. For longer descriptions, use --description-file."
            )
            description = typer.prompt("Application description")

        settings = get_settings()
        provider = create_llm_provider(settings)
        console.print(
            f"Using [bold]{settings.llm_provider}[/bold] provider for "
            "application discovery."
        )

        def ask_user(prompt: str) -> str:
            console.print(Panel(prompt, title="Clarifying question", border_style="cyan"))
            return typer.prompt("Your answer (enter 'I don't know' when unsure)")

        interview = ContextInterviewService(provider, settings, ask_user)
        artifact = interview.build_context(
            project_id=manifest["id"],
            project_name=manifest["name"],
            description=description,
        )
        save_context_artifact(context_path, artifact)

        console.print(Panel.fit(
            f"Application: [bold]{artifact.context.application.name}[/bold]\n"
            f"Features identified: {len(artifact.context.application.features)}\n"
            f"Facts with evidence: {len(artifact.context.facts)}\n"
            f"Inferences: {len(artifact.context.inferences)}\n"
            f"Unknowns: {len(artifact.context.unknowns)}\n"
            f"Unresolved questions: {len(artifact.unresolved_questions)}\n"
            "Status: [yellow]pending review[/yellow]",
            title="Application context created",
        ))
        console.print(f"Artifact: {context_path}")
        console.print(f"Next: uv run orpheus context show {project}")
    except (FileNotFoundError, FileExistsError, OSError, ValueError, json.JSONDecodeError) as exc:
        console.print(f"[bold red]Context creation failed:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc
    except (LLMProviderError, ContextEvidenceError, ValidationError) as exc:
        console.print(f"[bold red]Context interview failed:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc


@context_app.command("show")
def context_show(
    project: Annotated[str, typer.Argument(help="Existing project name or slug.")],
    workspace: Annotated[
        Path,
        typer.Option("--workspace", "-w", help="Project workspace directory."),
    ] = Path("projects"),
) -> None:
    """Display the saved application context for review."""
    try:
        project_path = _project_directory(project, workspace)
        artifact = load_context_artifact(project_path / "application_context.json")
    except (FileNotFoundError, ValueError, ContextArtifactError) as exc:
        console.print(f"[bold red]Unable to load context:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc

    approval_valid = verify_context_approval(artifact)
    status = "approved" if approval_valid else "pending review or approval invalid"
    console.print(Panel.fit(
        f"Project: [bold]{artifact.project_name}[/bold]\n"
        f"Application: [bold]{artifact.context.application.name}[/bold]\n"
        f"Summary: {artifact.context.application.summary}\n"
        f"Type: {artifact.context.application.application_type}\n"
        f"Technologies: {', '.join(artifact.context.application.technologies) or 'Unknown'}\n"
        f"Features: {len(artifact.context.application.features)}\n"
        f"Facts: {len(artifact.context.facts)} | Inferences: {len(artifact.context.inferences)}\n"
        f"Unknowns: {len(artifact.context.unknowns)}\n"
        f"Approval: [{'green' if approval_valid else 'yellow'}]{status}[/]",
        title="Application context review",
    ))
    console.print(JSON.from_data(artifact.model_dump(mode="json")))


@context_app.command("approve")
def context_approve(
    project: Annotated[str, typer.Argument(help="Existing project name or slug.")],
    workspace: Annotated[
        Path,
        typer.Option("--workspace", "-w", help="Project workspace directory."),
    ] = Path("projects"),
) -> None:
    """Approve the current application context after displaying its contents."""
    try:
        project_path = _project_directory(project, workspace)
        context_path = project_path / "application_context.json"
        artifact = load_context_artifact(context_path)
    except (FileNotFoundError, ValueError, ContextArtifactError) as exc:
        console.print(f"[bold red]Unable to approve context:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc

    if verify_context_approval(artifact):
        console.print("[green]This exact context version is already approved.[/green]")
        raise typer.Exit()

    console.print(JSON.from_data(artifact.model_dump(mode="json")))
    console.print(Panel.fit(
        f"Project: [bold]{artifact.project_name}[/bold]\n"
        f"Application: [bold]{artifact.context.application.name}[/bold]\n"
        f"Features: {len(artifact.context.application.features)}\n"
        f"Facts: {len(artifact.context.facts)}\n"
        f"Inferences: {len(artifact.context.inferences)}\n"
        f"Unknowns: {len(artifact.context.unknowns)}\n"
        f"Unresolved questions: {len(artifact.unresolved_questions)}",
        title="Approval confirmation",
    ))
    if not typer.confirm(
        "Have you reviewed this context and approve this version?",
        default=False,
    ):
        console.print("Approval cancelled. The context remains pending review.")
        raise typer.Exit(code=1)

    approved = approve_context_artifact(context_path, artifact)
    console.print("[bold green]Application context approved.[/bold green]")
    console.print(f"Content SHA-256: {approved.approval.content_sha256}")
    console.print("Next milestone: vulnerability-scope planning (M1.3).")


if __name__ == "__main__":
    app()
