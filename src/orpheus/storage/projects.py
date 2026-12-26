"""Project initialization and project manifest persistence."""

from __future__ import annotations

import json
import re
import shutil
import uuid
from datetime import UTC, datetime
from pathlib import Path

from orpheus.storage.database import connect_database


class ProjectAlreadyExistsError(Exception):
    """Raised when a project name or destination already exists."""


def slugify_project_name(name: str) -> str:
    """Convert a user-facing project name to a safe, filesystem-friendly slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    if not slug:
        raise ValueError("Project name must contain at least one letter or number.")
    return slug


def initialize_project(name: str, workspace: Path, database_path: Path) -> Path:
    """Create a project directory, JSON manifest, and SQLite metadata record.

    If initialization fails after the directory is created, the new project
    directory is removed so a partial project is not left behind.
    """
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Project name cannot be empty.")

    slug = slugify_project_name(clean_name)
    workspace_path = workspace.expanduser().resolve()
    project_path = workspace_path / slug
    project_id = str(uuid.uuid4())
    created_at = datetime.now(UTC).isoformat(timespec="seconds")

    if project_path.exists():
        raise ProjectAlreadyExistsError(
            f"A directory already exists at {project_path}. Choose another name or inspect it first."
        )

    workspace_path.mkdir(parents=True, exist_ok=True)
    connection = connect_database(database_path)
    directory_created = False

    try:
        existing = connection.execute(
            "SELECT id FROM projects WHERE slug = ?", (slug,)
        ).fetchone()
        if existing:
            raise ProjectAlreadyExistsError(
                f"A project named '{clean_name}' is already registered (slug: {slug})."
            )

        project_path.mkdir(parents=False, exist_ok=False)
        directory_created = True

        manifest = {
            "schema_version": "1.0",
            "id": project_id,
            "name": clean_name,
            "slug": slug,
            "created_at": created_at,
            "status": "initialized",
            "current_stage": "application_context",
        }

        manifest_path = project_path / "project.json"
        temporary_path = project_path / ".project.json.tmp"
        temporary_path.write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(manifest_path)

        connection.execute(
            """
            INSERT INTO projects (id, name, slug, project_path, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (project_id, clean_name, slug, str(project_path), "initialized", created_at),
        )
        connection.commit()
        return project_path
    except Exception:
        connection.rollback()
        if directory_created:
            shutil.rmtree(project_path, ignore_errors=True)
        raise
    finally:
        connection.close()
