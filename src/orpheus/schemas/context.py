"""Pydantic contracts for application discovery and context artifacts."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ContextClaim(StrictModel):
    """A structured statement and the ids of the facts or inferences that support it."""

    text: str = "unknown"
    sources: list[str] = Field(
        default_factory=list,
        description="Ids of supporting facts or inferences, e.g. ['F1']. Empty if unsupported.",
    )

    @model_validator(mode="before")
    @classmethod
    def accept_plain_text(cls, value: Any) -> Any:
        """Treat bare text as an unsupported claim instead of rejecting the whole response."""
        return {"text": value} if isinstance(value, str) else value


class ApplicationFeature(StrictModel):
    name: str = Field(description="Feature or user-facing capability name.")
    description: ContextClaim = Field(
        description="What the feature does, based only on supplied context."
    )
    actors: list[ContextClaim] = Field(default_factory=list)
    workflows: list[ContextClaim] = Field(default_factory=list)
    sensitive_data: list[ContextClaim] = Field(
        default_factory=list,
        description="Only data the user described as sensitive, or an inference that it is.",
    )
    exposed_interfaces: list[ContextClaim] = Field(default_factory=list)


class ApplicationProfile(StrictModel):
    name: str
    summary: ContextClaim
    application_type: ContextClaim = Field(
        description="For example web application, mobile application, API, or desktop app."
    )
    deployment_model: ContextClaim = Field(
        description="Deployment model, or 'unknown' when not established by supplied context."
    )
    technologies: list[ContextClaim] = Field(default_factory=list)
    features: list[ApplicationFeature] = Field(default_factory=list)


class AuthenticationProfile(StrictModel):
    description: ContextClaim = Field(default_factory=ContextClaim)
    methods: list[ContextClaim] = Field(default_factory=list)
    session_management: ContextClaim = Field(default_factory=ContextClaim)
    multi_factor_authentication: ContextClaim = Field(default_factory=ContextClaim)


class AuthorizationProfile(StrictModel):
    description: ContextClaim = Field(default_factory=ContextClaim)
    model: ContextClaim = Field(default_factory=ContextClaim)
    roles: list[ContextClaim] = Field(default_factory=list)
    access_boundaries: list[ContextClaim] = Field(default_factory=list)
    privileged_operations: list[ContextClaim] = Field(default_factory=list)


class ContextFact(StrictModel):
    id: str = Field(description="Unique id: F1, F2, ...")
    statement: str
    evidence_quote: str = Field(
        min_length=3,
        description="A verbatim quote from the user's description or clarification answers.",
    )


class ContextInference(StrictModel):
    id: str = Field(description="Unique id: I1, I2, ...")
    statement: str
    rationale: str
    confidence: float = Field(ge=0.0, le=1.0)


class ApplicationContextData(StrictModel):
    application: ApplicationProfile
    authentication: AuthenticationProfile = Field(default_factory=AuthenticationProfile)
    authorization: AuthorizationProfile = Field(default_factory=AuthorizationProfile)
    business_logic: list[ContextClaim] = Field(default_factory=list)
    integrations: list[ContextClaim] = Field(default_factory=list)
    trust_boundaries: list[ContextClaim] = Field(default_factory=list)
    security_controls: list[ContextClaim] = Field(default_factory=list)
    facts: list[ContextFact] = Field(default_factory=list)
    inferences: list[ContextInference] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)


def iter_claims(model: BaseModel, path: str = "") -> Iterator[tuple[str, ContextClaim]]:
    """Yield every structured claim in a model with its field path."""
    for name in type(model).model_fields:
        value = getattr(model, name)
        field_path = f"{path}.{name}" if path else name
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, ContextClaim):
                yield field_path, item
            elif isinstance(item, BaseModel):
                yield from iter_claims(item, field_path)


def _require_all_fields(schema: dict[str, Any]) -> None:
    schema["required"] = list(schema["properties"])


class ClarifyingQuestion(StrictModel):
    # Models must always supply examples, but a reply without them is still usable.
    model_config = ConfigDict(json_schema_extra=_require_all_fields)

    question: str
    why_it_matters: str
    answer_examples: list[str] = Field(
        default_factory=list,
        description="Two to four short, varied sample answers that show what detail is useful.",
    )


class ContextInterviewResponse(StrictModel):
    summary: str
    ready_for_review: bool
    clarifying_questions: list[ClarifyingQuestion] = Field(default_factory=list)
    context: ApplicationContextData


class ClarificationAnswer(StrictModel):
    question: str
    why_it_matters: str
    answer: str


class ContextInterviewDiagnostic(StrictModel):
    """Record of a failed interview. It is not a context artifact and cannot be approved."""

    schema_version: Literal["1.1"] = "1.1"
    status: Literal["failed_not_approvable"] = "failed_not_approvable"
    failure: Literal["unsupported_fact_evidence", "provider_error"]
    message: str
    project_id: str
    project_name: str
    created_at: datetime
    interview_round: int = Field(ge=1)
    original_description: str
    clarification_answers: list[ClarificationAnswer] = Field(default_factory=list)
    unsupported_facts: list[ContextFact] = Field(default_factory=list)
    last_response: ContextInterviewResponse


class ContextApproval(StrictModel):
    approved_at: datetime
    content_sha256: str = Field(min_length=64, max_length=64)


class ApplicationContextArtifact(StrictModel):
    schema_version: Literal["1.1"] = "1.1"
    project_id: str
    project_name: str
    created_at: datetime
    updated_at: datetime
    original_description: str
    clarification_answers: list[ClarificationAnswer] = Field(default_factory=list)
    context: ApplicationContextData
    unresolved_questions: list[ClarifyingQuestion] = Field(default_factory=list)
    review_status: Literal["pending_review", "approved"] = "pending_review"
    approval: ContextApproval | None = None

    @model_validator(mode="after")
    def validate_approval_state(self) -> ApplicationContextArtifact:
        if self.review_status == "approved" and self.approval is None:
            raise ValueError("Approved context must include approval metadata.")
        if self.review_status == "pending_review" and self.approval is not None:
            raise ValueError("Pending context cannot contain approval metadata.")
        return self
