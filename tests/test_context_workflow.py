"""Tests for context discovery, persistence, and approval integrity."""

from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel

from orpheus.config.settings import Settings
from orpheus.engines.context import ContextInterviewService
from orpheus.schemas.context import (
    ApplicationContextArtifact,
    ApplicationContextData,
    ApplicationProfile,
    ClarifyingQuestion,
    ContextClaim,
    ContextFact,
    ContextInterviewResponse,
)
from orpheus.storage.contexts import (
    approve_context_artifact,
    load_context_artifact,
    save_context_artifact,
    verify_context_approval,
)


class FakeProvider:
    def __init__(self, responses: list[BaseModel]) -> None:
        self.responses = responses
        self.calls = 0

    def generate_structured(self, *, system_prompt, user_prompt, response_model):
        response = self.responses[self.calls]
        self.calls += 1
        return response_model.model_validate(response.model_dump(mode="json"))


def _response(*, ready: bool, questions: list[ClarifyingQuestion] | None = None):
    return ContextInterviewResponse(
        summary="A multi-tenant SaaS application for managing customer projects.",
        ready_for_review=ready,
        clarifying_questions=questions or [],
        context=ApplicationContextData(
            application=ApplicationProfile(
                name="Demo SaaS",
                summary="A SaaS application for customer project management.",
                application_type="web application",
                deployment_model="unknown",
                technologies=["unknown"],
                features=[],
            ),
            facts=[
                ContextFact(
                    id="F1",
                    statement="The application uses OAuth.",
                    evidence_quote="uses OAuth",
                )
            ],
            unknowns=["Hosting model"],
        ),
    )


def test_context_interview_asks_question_then_returns_context() -> None:
    question = ClarifyingQuestion(
        question="Can one customer access another customer's projects?",
        why_it_matters="This helps establish tenant isolation and access boundaries.",
    )
    provider = FakeProvider(
        [
            _response(ready=False, questions=[question]),
            _response(ready=True),
        ]
    )
    settings = Settings(max_clarification_rounds=2, max_questions_per_round=2)
    asked: list[str] = []
    service = ContextInterviewService(
        provider,
        settings,
        ask_user=lambda prompt: asked.append(prompt) or "No, customers are isolated.",
    )
    artifact = service.build_context(
        project_id="project-123",
        project_name="Demo SaaS",
        description="The application is a multi-tenant SaaS that uses OAuth.",
    )

    assert provider.calls == 2
    assert len(asked) == 1
    assert artifact.review_status == "pending_review"
    assert artifact.approval is None
    assert artifact.clarification_answers[0].answer == "No, customers are isolated."
    assert artifact.context.facts[0].evidence_quote == "uses OAuth"


def test_context_interview_rejects_unsupported_fact_evidence() -> None:
    provider = FakeProvider([_response(ready=True)])
    service = ContextInterviewService(
        provider,
        Settings(),
        ask_user=lambda _prompt: "not used",
    )
    try:
        service.build_context(
            project_id="project-123",
            project_name="Demo SaaS",
            description="The application is a SaaS platform.",
        )
    except RuntimeError as exc:
        assert "without an exact supporting quote" in str(exc)
    else:
        raise AssertionError("Unsupported model-generated fact should be rejected")


def _artifact() -> ApplicationContextArtifact:
    now = datetime.now(UTC)
    return ApplicationContextArtifact(
        project_id="project-123",
        project_name="Demo SaaS",
        created_at=now,
        updated_at=now,
        original_description="A SaaS application that uses OAuth.",
        context=ApplicationContextData(
            application=ApplicationProfile(
                name="Demo SaaS",
                summary="A SaaS application.",
                application_type="web application",
                deployment_model="unknown",
            ),
            facts=[
                ContextFact(
                    id="F1",
                    statement="The application uses OAuth.",
                    evidence_quote="uses OAuth",
                )
            ],
        ),
    )


def test_context_artifact_round_trip_and_approval(tmp_path: Path) -> None:
    path = tmp_path / "application_context.json"
    save_context_artifact(path, _artifact())
    loaded = load_context_artifact(path)
    assert loaded.review_status == "pending_review"
    assert not verify_context_approval(loaded)

    approved = approve_context_artifact(path, loaded)
    assert approved.review_status == "approved"
    assert verify_context_approval(load_context_artifact(path))


def test_context_approval_invalidated_when_content_changes(tmp_path: Path) -> None:
    path = tmp_path / "application_context.json"
    approved = approve_context_artifact(path, _artifact())
    modified_context = approved.context.model_copy(
        update={"business_logic": [ContextClaim(text="Users can invite other users.")]}
    )
    modified = approved.model_copy(update={"context": modified_context})
    save_context_artifact(path, modified)

    assert not verify_context_approval(load_context_artifact(path))
