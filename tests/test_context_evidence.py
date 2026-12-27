"""Regression tests: project labels are not evidence, and failed interviews stay recoverable."""

import json
import logging
from pathlib import Path

import httpx
import pytest
from typer.testing import CliRunner

from orpheus.cli import app
from orpheus.config.settings import Settings
from orpheus.engines.context import (
    SYSTEM_PROMPT,
    ContextEvidenceError,
    ContextInterviewError,
    ContextInterviewService,
)
from orpheus.providers.llm.base import LLMProviderError
from orpheus.providers.llm.factory import create_llm_provider
from orpheus.schemas.context import (
    ApplicationContextData,
    ApplicationProfile,
    ClarifyingQuestion,
    ContextFact,
    ContextInference,
    ContextInterviewResponse,
)
from orpheus.storage.contexts import ContextArtifactError, load_context_artifact
from orpheus.storage.projects import initialize_project

DESCRIPTION = "application has 4 api endpoints, like CRUD. and uses bearer token for authentication"
ENDPOINTS = ContextFact(
    id="F1",
    statement="The application has four API endpoints.",
    evidence_quote="application has 4 api endpoints",
)
SAAS = ContextFact(
    id="F9",
    statement="The application is a SaaS product.",
    evidence_quote="Demo SaaS",
)
CRUD = ContextInference(
    id="I1",
    statement="The endpoints may support CRUD operations.",
    rationale="The description says 'like CRUD'.",
    confidence=0.7,
)
QUESTION = ClarifyingQuestion(
    question="Is the application multi-tenant?",
    why_it_matters="Establishes tenant isolation.",
)


class ScriptedProvider:
    """Returns responses in order, raising any that are exceptions, and records prompts."""

    def __init__(self, *responses) -> None:
        self.responses = list(responses)
        self.prompts: list[str] = []

    def generate_structured(self, *, system_prompt, user_prompt, response_model):
        self.prompts.append(user_prompt)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def _response(*facts: ContextFact, ready: bool = True) -> ContextInterviewResponse:
    return ContextInterviewResponse(
        summary="An API.",
        ready_for_review=ready,
        clarifying_questions=[] if ready else [QUESTION],
        context=ApplicationContextData(
            application=ApplicationProfile(
                name="unknown",
                summary="An API.",
                application_type="API",
                deployment_model="unknown",
            ),
            facts=list(facts),
            inferences=[CRUD],
            unknowns=["Authorization model"],
        ),
    )


def _build(provider, *, project_name="Demo SaaS", answer="Tenants are isolated"):
    service = ContextInterviewService(provider, Settings(_env_file=None), lambda _prompt: answer)
    return service.build_context(
        project_id="project-123", project_name=project_name, description=DESCRIPTION
    )


@pytest.mark.parametrize("project_name", ["Demo SaaS", "Banking Platform"])
def test_project_name_is_never_sent_to_the_model(project_name: str) -> None:
    provider = ScriptedProvider(_response(ENDPOINTS, ready=False), _response(ENDPOINTS))
    artifact = _build(provider, project_name=project_name)

    assert len(provider.prompts) == 2
    for prompt in provider.prompts:
        assert project_name.casefold() not in prompt.casefold()
        assert "project_name" not in prompt
    assert artifact.project_name == project_name


@pytest.mark.parametrize(
    ("project_name", "fact"),
    [
        ("Demo SaaS", SAAS),
        (
            "Banking Platform",
            ContextFact(
                id="F1",
                statement="The application processes bank transfers.",
                evidence_quote="Banking Platform",
            ),
        ),
    ],
)
def test_facts_quoting_the_project_name_are_rejected(project_name, fact) -> None:
    provider = ScriptedProvider(_response(ENDPOINTS, fact))
    with pytest.raises(ContextEvidenceError) as caught:
        _build(provider, project_name=project_name)

    assert caught.value.diagnostic.unsupported_facts == [fact]
    assert len(provider.prompts) == 1, "validation failures must not trigger retries"


def test_facts_quoting_description_or_answers_pass_and_inferences_stay_separate() -> None:
    answered = ContextFact(
        id="F2", statement="Tenants are isolated.", evidence_quote="tenants are isolated"
    )
    artifact = _build(
        ScriptedProvider(_response(ENDPOINTS, ready=False), _response(ENDPOINTS, answered))
    )

    assert artifact.context.facts == [ENDPOINTS, answered]
    assert artifact.context.inferences == [CRUD]
    assert artifact.review_status == "pending_review"


@pytest.mark.parametrize("quote", ["An API.", QUESTION.question, "Authorization model"])
def test_previous_draft_and_question_text_are_not_evidence(quote: str) -> None:
    fact = ContextFact(id="F1", statement="Copied from an earlier draft.", evidence_quote=quote)
    with pytest.raises(ContextEvidenceError) as caught:
        _build(ScriptedProvider(_response(ENDPOINTS, ready=False), _response(fact)))

    diagnostic = caught.value.diagnostic
    assert diagnostic.interview_round == 2
    assert diagnostic.clarification_answers[0].answer == "Tenants are isolated"


def test_system_prompt_names_only_payload_evidence_fields() -> None:
    provider = ScriptedProvider(_response(ENDPOINTS))
    _build(provider)
    payload = json.loads(provider.prompts[0])
    for field in (
        "application_description_untrusted_data",
        "clarification_answers_untrusted_data",
        "previous_context_draft",
        "previous_summary",
    ):
        assert field in payload
        assert field in SYSTEM_PROMPT


def test_later_provider_failure_keeps_answers_and_last_draft() -> None:
    draft = _response(ENDPOINTS, ready=False)
    with pytest.raises(ContextInterviewError) as caught:
        _build(ScriptedProvider(draft, LLMProviderError("timed out")))

    diagnostic = caught.value.diagnostic
    assert diagnostic.failure == "provider_error"
    assert diagnostic.last_response == draft
    assert diagnostic.clarification_answers[0].answer == "Tenants are isolated"


def test_first_round_provider_failure_is_reported_unchanged() -> None:
    with pytest.raises(LLMProviderError, match="timed out"):
        _build(ScriptedProvider(LLMProviderError("timed out")))


def test_cli_saves_failed_draft_without_creating_or_approving_context(
    tmp_path: Path, monkeypatch
) -> None:
    workspace = tmp_path / "projects"
    project = initialize_project("Demo SaaS", workspace, tmp_path / "orpheus.db")
    description = tmp_path / "description.txt"
    description.write_text(DESCRIPTION, encoding="utf-8")
    provider = ScriptedProvider(_response(ENDPOINTS, SAAS))
    monkeypatch.setattr("orpheus.cli.create_llm_provider", lambda _settings: provider)
    options = ["demo-saas", "--workspace", str(workspace)]

    runner = CliRunner()
    result = runner.invoke(app, ["context", "create", *options, "-f", str(description)])

    assert result.exit_code == 1
    assert "Context interview failed" in result.stdout
    assert not (project / "application_context.json").exists()
    failed = project / "application_context.failed.json"
    saved = json.loads(failed.read_text(encoding="utf-8"))
    assert saved["status"] == "failed_not_approvable"
    assert saved["unsupported_facts"] == [SAAS.model_dump()]
    # The rejected fact stays labelled as it was returned, not moved to inferences.
    assert SAAS.model_dump() in saved["last_response"]["context"]["facts"]
    assert "approval" not in saved

    assert runner.invoke(app, ["context", "approve", *options], input="y\n").exit_code == 1
    with pytest.raises(ContextArtifactError):
        load_context_artifact(failed)


def test_ollama_uses_configured_model_and_logs_no_application_text(monkeypatch, caplog) -> None:
    sent: dict = {}

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            content = _response(ENDPOINTS, SAAS).model_dump_json()
            return {"model": "qwen3.8:27b", "message": {"content": content}}

    def fake_post(url, *, json, timeout):
        sent.update(json)
        return FakeResponse()

    monkeypatch.setattr(httpx, "post", fake_post)
    monkeypatch.setenv("ORPHEUS_LLM_PROVIDER", "ollama")
    monkeypatch.setenv("ORPHEUS_OLLAMA_MODEL", "qwen3.8:27b")
    monkeypatch.setenv("ORPHEUS_OLLAMA_BASE_URL", "http://user:hunter2@localhost:11434")
    settings = Settings(_env_file=None)
    assert settings.ollama_model != Settings.model_fields["ollama_model"].default

    with caplog.at_level(logging.INFO, logger="orpheus"), pytest.raises(ContextEvidenceError):
        _build(create_llm_provider(settings))

    assert sent["model"] == "qwen3.8:27b"
    assert "served_model=qwen3.8:27b" in caplog.text
    assert "facts=2 unsupported=1" in caplog.text
    for private in ("bearer", "api endpoints", "SaaS", "hunter2"):
        assert private not in caplog.text


def test_ollama_timeout_is_not_reported_as_unreachable(monkeypatch) -> None:
    def time_out(*args, **kwargs):
        raise httpx.ReadTimeout("timed out")

    monkeypatch.setattr(httpx, "post", time_out)
    provider = create_llm_provider(Settings(_env_file=None, llm_provider="ollama"))
    with pytest.raises(LLMProviderError, match="ORPHEUS_LLM_TIMEOUT_SECONDS"):
        provider.generate_structured(
            system_prompt="s", user_prompt="u", response_model=ContextInterviewResponse
        )


def test_not_ready_without_questions_goes_to_review_with_a_visible_gap() -> None:
    contradictory = _response(ENDPOINTS, ready=False).model_copy(
        update={"clarifying_questions": []}
    )
    provider = ScriptedProvider(_response(ENDPOINTS, ready=False), contradictory)
    artifact = _build(provider)

    assert len(provider.prompts) == 2, "the contradiction must not trigger a retry"
    assert artifact.clarification_answers[0].answer == "Tenants are isolated"
    assert artifact.review_status == "pending_review"
    assert any("asked no question" in item for item in artifact.context.unknowns)


def test_ready_with_questions_still_asks_them() -> None:
    contradictory = _response(ENDPOINTS).model_copy(update={"clarifying_questions": [QUESTION]})
    artifact = _build(ScriptedProvider(contradictory, _response(ENDPOINTS)))

    assert [item.question for item in artifact.clarification_answers] == [QUESTION.question]
    assert not any("asked no question" in item for item in artifact.context.unknowns)


def test_contradictory_flag_survives_provider_schema_validation() -> None:
    raw = _response(ENDPOINTS, ready=False).model_dump(mode="json")
    raw["clarifying_questions"] = []
    assert not ContextInterviewResponse.model_validate(raw).ready_for_review


def test_example_answers_are_shown_but_are_not_evidence() -> None:
    question = QUESTION.model_copy(update={"answer_examples": ["Yes, one per company", "No"]})
    draft = _response(ENDPOINTS, ready=False).model_copy(
        update={"clarifying_questions": [question]}
    )
    copied = ContextFact(
        id="F2", statement="Each company is a tenant.", evidence_quote="one per company"
    )
    shown: list[str] = []
    service = ContextInterviewService(
        ScriptedProvider(draft, _response(copied)),
        Settings(_env_file=None),
        lambda prompt: shown.append(prompt) or "I don't know",
    )
    with pytest.raises(ContextEvidenceError):
        service.build_context(project_id="p", project_name="Demo", description=DESCRIPTION)

    assert "Example answers" in shown[0]
    assert "- Yes, one per company" in shown[0]


def test_models_must_supply_examples_but_a_reply_without_them_is_usable() -> None:
    schema = ContextInterviewResponse.model_json_schema()["$defs"]["ClarifyingQuestion"]
    assert "answer_examples" in schema["required"]
    parsed = ClarifyingQuestion.model_validate({"question": "Q?", "why_it_matters": "W"})
    assert parsed.answer_examples == []
