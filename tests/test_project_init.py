"""Tests for project initialization and the CLI."""

import json
import sqlite3
from pathlib import Path

from typer.testing import CliRunner

from orpheus.cli import app
from orpheus.storage.projects import (
    ProjectAlreadyExistsError,
    initialize_project,
    slugify_project_name,
)


runner = CliRunner()


def test_slugify_project_name() -> None:
    assert slugify_project_name("Example SaaS / Admin") == "example-saas-admin"


def test_slugify_rejects_names_without_letters_or_numbers() -> None:
    try:
        slugify_project_name("--- !!! ---")
    except ValueError as exc:
        assert "at least one letter or number" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_initialize_project_creates_manifest_and_sqlite_record(tmp_path: Path) -> None:
    workspace = tmp_path / "projects"
    database = tmp_path / ".orpheus" / "orpheus.db"

    project_path = initialize_project("Example SaaS", workspace, database)

    manifest = json.loads((project_path / "project.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "Example SaaS"
    assert manifest["slug"] == "example-saas"
    assert manifest["status"] == "initialized"
    assert manifest["current_stage"] == "application_context"

    with sqlite3.connect(database) as connection:
        row = connection.execute(
            "SELECT name, slug, status FROM projects WHERE id = ?", (manifest["id"],)
        ).fetchone()

    assert row == ("Example SaaS", "example-saas", "initialized")


def test_initialize_project_refuses_existing_project(tmp_path: Path) -> None:
    workspace = tmp_path / "projects"
    database = tmp_path / ".orpheus" / "orpheus.db"
    initialize_project("Example SaaS", workspace, database)

    try:
        initialize_project("Example SaaS", workspace, database)
    except ProjectAlreadyExistsError:
        pass
    else:
        raise AssertionError("Expected ProjectAlreadyExistsError")


def test_cli_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "init" in result.stdout


def test_cli_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "Orpheus 0.1.0" in result.stdout


def test_cli_init_creates_project(tmp_path: Path) -> None:
    workspace = tmp_path / "projects"
    database = tmp_path / ".orpheus" / "orpheus.db"

    result = runner.invoke(
        app,
        [
            "init",
            "Demo App",
            "--workspace",
            str(workspace),
            "--database",
            str(database),
        ],
    )

    assert result.exit_code == 0, result.stdout
    assert (workspace / "demo-app" / "project.json").exists()
