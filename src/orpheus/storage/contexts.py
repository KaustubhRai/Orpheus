"""JSON persistence and content-integrity checks for context artifacts."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, ValidationError

from orpheus.schemas.context import (
    ApplicationContextArtifact,
    ContextApproval,
    ContextInterviewDiagnostic,
)


class ContextArtifactError(RuntimeError):
    """Raised when a context artifact is missing, invalid, or inconsistent."""


def context_content_hash(artifact: ApplicationContextArtifact) -> str:
    payload = artifact.model_dump(
        mode="json",
        exclude={"approval", "review_status", "updated_at"},
    )
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def save_context_artifact(path: Path, artifact: ApplicationContextArtifact) -> None:
    _write_json_atomically(path, artifact)


def save_interview_diagnostic(path: Path, diagnostic: ContextInterviewDiagnostic) -> None:
    """Save a failed interview for inspection, separately from any context artifact."""
    _write_json_atomically(path, diagnostic)


def _write_json_atomically(path: Path, model: BaseModel) -> None:
    path = path.expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    content = (
        json.dumps(
            model.model_dump(mode="json"),
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def load_context_artifact(path: Path) -> ApplicationContextArtifact:
    path = path.expanduser().resolve()
    if not path.is_file():
        raise ContextArtifactError(f"Application context not found: {path}")
    try:
        content = path.read_text(encoding="utf-8")
        data = json.loads(content)
        if isinstance(data, dict) and data.get("schema_version") == "1.0":
            raise ContextArtifactError(
                f"{path} uses the older 1.0 format, which has no sources for structured claims. "
                "Rebuild it with 'orpheus context create <project> --force'."
            )
        return ApplicationContextArtifact.model_validate_json(content)
    except (OSError, ValidationError, ValueError) as exc:
        raise ContextArtifactError(f"Application context is unreadable or invalid: {exc}") from exc


def approve_context_artifact(
    path: Path,
    artifact: ApplicationContextArtifact,
) -> ApplicationContextArtifact:
    now = datetime.now(UTC)
    digest = context_content_hash(artifact)
    approved = artifact.model_copy(
        update={
            "updated_at": now,
            "review_status": "approved",
            "approval": ContextApproval(
                approved_at=now,
                content_sha256=digest,
            ),
        }
    )
    save_context_artifact(path, approved)
    return approved


def verify_context_approval(artifact: ApplicationContextArtifact) -> bool:
    if artifact.review_status != "approved" or artifact.approval is None:
        return False
    return context_content_hash(artifact) == artifact.approval.content_sha256
