"""CLI tests for creating, reviewing, and approving application context."""

from pathlib import Path

from typer.testing import CliRunner

from orpheus.cli import app
from orpheus.schemas.context import (
    ApplicationContextData,
    ApplicationProfile,
    ContextFact,
    ContextInterviewResponse,
)
from orpheus.storage.contexts import load_context_artifact, verify_context_approval
from orpheus.storage.projects import initialize_project


class ReadyProvider:
    def generate_structured(self, *, system_prompt, user_prompt, response_model):
        response = ContextInterviewResponse(
            summary="A project management SaaS application.",
            ready_for_review=True,
            clarifying_questions=[],
            context=ApplicationContextData(
                application=ApplicationProfile(
                    name="Demo SaaS",
                    summary="A project management SaaS application.",
                    application_type="web application",
                    deployment_model="unknown",
                    technologies=["unknown"],
                ),
                facts=[
                    ContextFact(
                        id="F1",
                        statement="The app uses OAuth.",
                        evidence_quote="uses OAuth",
                    )
                ],
                unknowns=["Hosting model"],
            ),
        )
        return response_model.model_validate(response.model_dump(mode="json"))


def test_context_create_show_and_approve_cli(tmp_path: Path, monkeypatch) -> None:
    workspace = tmp_path / "projects"
    database = tmp_path / ".orpheus" / "orpheus.db"
    project_path = initialize_project("Demo SaaS", workspace, database)
    description_file = tmp_path / "description.md"
    description_file.write_text(
        "Demo SaaS is a project management platform and uses OAuth.",
        encoding="utf-8",
    )
    monkeypatch.setattr("orpheus.cli.create_llm_provider", lambda _settings: ReadyProvider())

    runner = CliRunner()
    created = runner.invoke(
        app,
        [
            "context",
            "create",
            "demo-saas",
            "--description-file",
            str(description_file),
            "--workspace",
            str(workspace),
        ],
    )
    assert created.exit_code == 0, created.stdout
    assert (project_path / "application_context.json").is_file()

    shown = runner.invoke(
        app,
        ["context", "show", "demo-saas", "--workspace", str(workspace)],
    )
    assert shown.exit_code == 0, shown.stdout
    assert "Application context review" in shown.stdout

    approved = runner.invoke(
        app,
        ["context", "approve", "demo-saas", "--workspace", str(workspace)],
        input="y\n",
    )
    assert approved.exit_code == 0, approved.stdout
    artifact = load_context_artifact(project_path / "application_context.json")
    assert verify_context_approval(artifact)
