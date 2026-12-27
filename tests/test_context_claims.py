"""Regression tests: structured fields may not overstate what the user said.

The wording comes from a real artifact that passed fact validation with unsupported claims.
"""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from orpheus.cli import app
from orpheus.config.settings import Settings
from orpheus.engines.context import ContextInterviewService
from orpheus.engines.provenance import check_claims
from orpheus.schemas.context import (
    ApplicationContextArtifact,
    ApplicationContextData,
    ApplicationFeature,
    ApplicationProfile,
    AuthenticationProfile,
    AuthorizationProfile,
    ClarifyingQuestion,
    ContextClaim,
    ContextFact,
    ContextInference,
    ContextInterviewResponse,
)
from orpheus.storage.contexts import (
    ContextArtifactError,
    approve_context_artifact,
    load_context_artifact,
    save_context_artifact,
)
from orpheus.storage.projects import initialize_project

DESCRIPTION = "application has 4 api endpoints, like CRUD. and uses bearer token for authentication"
TOKEN = (
    "they are some static API token, and expiration is like when you log out of your profile, "
    "it stops working then."
)
ROLES = (
    "content manager role can just read, no update or delete, and developer has read and update "
    "access but no delete access and admin has all access."
)
F = {
    "F1": ("The application has four endpoints.", "application has 4 api endpoints, like CRUD"),
    "F2": ("Static API tokens stop working after logout.", TOKEN),
    "F3": ("Developer has read and update but no delete access.", "developer has read and update "
           "access but no delete access"),
    "F4": ("Admin has all access.", "admin has all access."),
    "F5": ("It manages product inventory.", "it manages product inventory"),
    "F6": ("Content manager can just read.", "content manager role can just read"),
}  # fmt: skip
INFERENCE = ContextInference(
    id="I1", statement="Inventory may be sensitive.", rationale="Commercial data.", confidence=0.3
)


def claim(text: str, *sources: str) -> ContextClaim:
    return ContextClaim(text=text, sources=list(sources))


def build(*, facts=None, feature=None, **fields) -> ApplicationContextData:
    """Run the real interview service and return the final context."""
    profile = ApplicationProfile(
        name="unknown",
        summary=claim("unknown"),
        application_type=claim("unknown"),
        deployment_model=claim("unknown"),
        features=[ApplicationFeature(name="Inventory", **feature)] if feature else [],
    )
    chosen = facts or [
        ContextFact(id=key, statement=statement, evidence_quote=quote)
        for key, (statement, quote) in F.items()
    ]
    question = ClarifyingQuestion(question="Tell me more?", why_it_matters="Scope.")
    drafts = [
        ContextInterviewResponse(
            summary="s",
            ready_for_review=False,
            clarifying_questions=[question] * 3,
            context=ApplicationContextData(application=profile),
        ),
        ContextInterviewResponse(
            summary="s",
            ready_for_review=True,
            context=ApplicationContextData(
                application=profile, facts=chosen, inferences=[INFERENCE], **fields
            ),
        ),
    ]
    answers = iter([TOKEN, ROLES, "it manages product inventory"])

    class Provider:
        def generate_structured(self, **_kwargs):
            return drafts.pop(0)

    service = ContextInterviewService(
        Provider(), Settings(_env_file=None), lambda _p: next(answers)
    )
    artifact = service.build_context(
        project_id="p", project_name="Demo SaaS", description=DESCRIPTION
    )
    assert artifact.review_status == "pending_review"
    return artifact.context


def notes(context: ApplicationContextData) -> list[str]:
    return [item for item in context.unknowns if item.startswith("Needs confirmation")]


def test_crud_operations_need_more_than_a_hedged_mention() -> None:
    text = "Provides Create, Read, Update, and Delete operations on product inventory."
    context = build(feature={"description": claim(text, "F1", "F5")})

    description = context.application.features[0].description
    assert description == claim(text), "text is kept for review, but no longer cites a fact"
    [note] = notes(context)
    assert text in note
    assert "create, read, update, delete" in note


@pytest.mark.parametrize("quote", ["CRUD", "like CRUD"])
def test_firm_crud_fact_is_restated_even_if_the_quote_omits_the_hedge(quote) -> None:
    fact = ContextFact(id="F1", statement="Endpoints support CRUD.", evidence_quote=quote)
    context = build(facts=[fact], business_logic=[claim("Endpoints support CRUD.", "F1")])

    assert context.facts[0].statement == quote
    assert context.business_logic[0].sources == []
    assert "replaced with your own words): Endpoints support CRUD." in notes(context)[0]


def test_silence_about_a_role_is_not_a_denied_permission() -> None:
    context = build(
        authorization=AuthorizationProfile(
            privileged_operations=[claim("Create (Admin only)", "F3", "F4", "F6")],
            access_boundaries=[
                claim("Developer: Restricted to Read and Update operations.", "F3"),
                claim("Content manager: read only.", "F6"),
                claim("Developer: read and update, no delete.", "F3"),
            ],
        )
    )

    assert context.authorization.privileged_operations[0].sources == []
    assert [item.sources for item in context.authorization.access_boundaries] == [
        [],
        ["F6"],
        ["F3"],
    ]
    assert "create" in notes(context)[1] and "exclusivity" in notes(context)[1]


def test_only_about_one_role_does_not_limit_another_in_the_same_quote() -> None:
    fact = ContextFact(
        id="F1",
        statement=(
            "Content manager has read access only. Developer has read and update access but no "
            "delete. Admin has all access."
        ),
        evidence_quote=ROLES,
    )
    context = build(
        facts=[fact],
        authorization=AuthorizationProfile(
            access_boundaries=[
                claim("Content manager: read-only access (no update or delete).", "F1"),
                claim("Developer: Restricted to Read and Update operations.", "F1"),
                claim("Update (Admin only)", "F1"),
            ]
        ),
    )

    assert context.facts == [fact]
    assert [item.sources for item in context.authorization.access_boundaries] == [["F1"], [], []]


def test_data_is_not_sensitive_unless_stated_or_marked_as_an_inference() -> None:
    context = build(
        feature={
            "description": claim("Manages product inventory.", "F5"),
            "sensitive_data": [claim("product inventory", "F5"), claim("product inventory", "I1")],
        }
    )

    feature = context.application.features[0]
    assert feature.description.sources == ["F5"]
    assert [item.sources for item in feature.sensitive_data] == [[], ["I1"]]
    assert "sensitivity" in notes(context)[0]


@pytest.mark.parametrize(
    "text",
    [
        "Token expiration upon logout",
        "Tokens are deactivated upon logout.",
        "Tokens are revoked at logout.",
        "Logout invalidates the static API token.",
    ],
)
def test_token_that_stops_working_does_not_establish_a_mechanism(text: str) -> None:
    observed = "The token stops working after logout."
    context = build(
        authentication=AuthenticationProfile(session_management=claim(observed, "F2")),
        security_controls=[claim(text, "F2")],
    )

    assert context.authentication.session_management == claim(observed, "F2")
    assert context.security_controls[0].sources == []
    assert "token mechanism" in notes(context)[0]


def test_explicitly_stated_mechanism_is_accepted() -> None:
    fact = ContextFact(
        id="F1",
        statement="Bearer tokens are used.",
        evidence_quote="uses bearer token for authentication",
    )
    context = build(facts=[fact], security_controls=[claim("Bearer token authentication", "F1")])
    assert context.security_controls[0].sources == ["F1"]
    assert notes(context) == []


@pytest.mark.parametrize("sources", [["F5"], ["F99"], ["F5", "F99"]])
def test_a_quote_elsewhere_does_not_support_an_unrelated_claim(sources) -> None:
    context = build(security_controls=[claim("Rate limiting is enforced", *sources)])
    assert context.security_controls[0].sources == []
    assert "Rate limiting is enforced" in notes(context)[0]


def test_duplicate_fact_ids_support_nothing() -> None:
    facts = [
        ContextFact(id="F1", statement="Bearer tokens.", evidence_quote="uses bearer token"),
        ContextFact(id="F1", statement="Four endpoints.", evidence_quote="4 api endpoints"),
    ]
    context = build(facts=facts, security_controls=[claim("Bearer tokens", "F1")])
    assert context.security_controls[0].sources == []


def _saved_artifact(tmp_path: Path, monkeypatch) -> tuple[Path, ApplicationContextArtifact, list]:
    # A wide console keeps assertions independent of line wrapping.
    monkeypatch.setattr("orpheus.cli.console.width", 200)
    workspace = tmp_path / "projects"
    project = initialize_project("Demo SaaS", workspace, tmp_path / "orpheus.db")
    path = project / "application_context.json"
    now = "2026-12-27T00:00:00Z"
    artifact = ApplicationContextArtifact(
        project_id="p",
        project_name="Demo SaaS",
        created_at=now,
        updated_at=now,
        original_description=DESCRIPTION,
        context=build(security_controls=[claim("Token expiration upon logout", "F2")]),
    )
    save_context_artifact(path, artifact)
    return path, artifact, ["demo-saas", "--workspace", str(workspace)]


@pytest.mark.parametrize(
    ("state", "expected"),
    [
        ("pending", "Status: Pending review"),
        ("approved", "Status: Approved"),
        ("changed", "Status: Approval invalid"),
    ],
)
def test_show_distinguishes_approval_states(tmp_path, monkeypatch, state, expected) -> None:
    path, artifact, options = _saved_artifact(tmp_path, monkeypatch)
    if state != "pending":
        artifact = approve_context_artifact(path, artifact)
    if state == "changed":
        artifact.context.unknowns.append("edited after approval")
        save_context_artifact(path, artifact)

    shown = CliRunner().invoke(app, ["context", "show", *options])

    assert shown.exit_code == 0, shown.stdout
    labels = ("Status: Pending review", "Status: Approved", "Status: Approval invalid")
    assert [label for label in labels if label in shown.stdout] == [expected]


def test_unconfirmed_claims_are_shown_and_never_approved_automatically(
    tmp_path, monkeypatch
) -> None:
    path, _, options = _saved_artifact(tmp_path, monkeypatch)
    result = CliRunner().invoke(app, ["context", "approve", *options], input="n\n")

    assert result.exit_code == 1
    assert "Not established by your description or answers" in result.stdout
    assert "- security_controls: Token expiration upon logout" in result.stdout
    assert load_context_artifact(path).review_status == "pending_review"


def test_older_artifact_asks_to_be_rebuilt(tmp_path: Path) -> None:
    path = tmp_path / "application_context.json"
    path.write_text('{"schema_version": "1.0"}', encoding="utf-8")
    with pytest.raises(ContextArtifactError, match="--force"):
        load_context_artifact(path)


LIVE_ROLES = (
    "it has rbac in place, 3 user roles, admin, developer and content manager. content manager "
    "has just read access, developer has read and update access only and admin has all access of "
    "read, update and delete"
)


@pytest.mark.parametrize(
    ("text", "supported"),
    [
        ("Content manager has just read access, developer has read and update access only, and "
         "admin has all access of read, update and delete.", True),
        ("Developer: has read and update access only", True),
        ("Developer is restricted to read and update operations", True),
        ("Content manager: read-only access", True),
        ("Admin has all access of read, update and delete.", True),
        ("Update (Admin only)", False),
        ("Delete (Admin only)", False),
        ("Create (Admin only)", False),
        ("Only admin can read, update, and delete", False),
        ("Developer: read-only access; content manager is restricted to read and update", False),
        ("Content manager is restricted to read, update, and delete", False),
    ],
)  # fmt: skip
def test_only_is_matched_to_the_role_the_user_said_it_about(text: str, supported: bool) -> None:
    """These roles come from a live interview where accurate statements were rejected."""
    context = ApplicationContextData(
        application=ApplicationProfile(
            name="unknown",
            summary="unknown",
            application_type="unknown",
            deployment_model="unknown",
        ),
        facts=[ContextFact(id="F5", statement=text, evidence_quote=LIVE_ROLES)],
        security_controls=[claim(text, "F5"), claim("RBAC with 3 user roles", "F5")],
    )
    check_claims(context, LIVE_ROLES)

    assert context.security_controls[0].sources == (["F5"] if supported else [])
    assert context.facts[0].statement == (text if supported else LIVE_ROLES)
    assert context.security_controls[1].sources == ["F5"], "one overstatement must not cascade"
