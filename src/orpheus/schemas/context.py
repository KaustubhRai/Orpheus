"""Pydantic contracts for application discovery and context artifacts."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ApplicationFeature(StrictModel):
    name: str = Field(description="Feature or user-facing capability name.")
    description: str = Field(description="What the feature does, based only on supplied context.")
    actors: list[str] = Field(default_factory=list)
    workflows: list[str] = Field(default_factory=list)
    sensitive_data: list[str] = Field(default_factory=list)
    exposed_interfaces: list[str] = Field(default_factory=list)


class ApplicationProfile(StrictModel):
    name: str
    summary: str
    application_type: str = Field(
        description="For example web application, mobile application, API, or desktop app."
    )
    deployment_model: str = Field(
        description="Deployment model, or 'unknown' when not established by supplied context."
    )
    technologies: list[str] = Field(default_factory=list)
    features: list[ApplicationFeature] = Field(default_factory=list)


class AuthenticationProfile(StrictModel):
    description: str = "unknown"
    methods: list[str] = Field(default_factory=list)
    session_management: str = "unknown"
    multi_factor_authentication: str = "unknown"


class AuthorizationProfile(StrictModel):
    description: str = "unknown"
    model: str = "unknown"
    roles: list[str] = Field(default_factory=list)
    access_boundaries: list[str] = Field(default_factory=list)
    privileged_operations: list[str] = Field(default_factory=list)


class ContextFact(StrictModel):
    statement: str
    evidence_quote: str = Field(
        min_length=3,
        description="A verbatim quote from the user's description or clarification answers.",
    )


class ContextInference(StrictModel):
    statement: str
    rationale: str
    confidence: float = Field(ge=0.0, le=1.0)


class ApplicationContextData(StrictModel):
    application: ApplicationProfile
    authentication: AuthenticationProfile = Field(default_factory=AuthenticationProfile)
    authorization: AuthorizationProfile = Field(default_factory=AuthorizationProfile)
    business_logic: list[str] = Field(default_factory=list)
    integrations: list[str] = Field(default_factory=list)
    trust_boundaries: list[str] = Field(default_factory=list)
    security_controls: list[str] = Field(default_factory=list)
    facts: list[ContextFact] = Field(default_factory=list)
    inferences: list[ContextInference] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)


class ClarifyingQuestion(StrictModel):
    question: str
    why_it_matters: str


class ContextInterviewResponse(StrictModel):
    summary: str
    ready_for_review: bool
    clarifying_questions: list[ClarifyingQuestion] = Field(default_factory=list)
    context: ApplicationContextData

    @model_validator(mode="after")
    def validate_interview_state(self) -> ContextInterviewResponse:
        if self.ready_for_review and self.clarifying_questions:
            raise ValueError("A response ready for review cannot contain clarifying questions.")
        if not self.ready_for_review and not self.clarifying_questions:
            raise ValueError("A response not ready for review must contain clarifying questions.")
        return self


class ClarificationAnswer(StrictModel):
    question: str
    why_it_matters: str
    answer: str


class ContextInterviewDiagnostic(StrictModel):
    """Record of a failed interview. It is not a context artifact and cannot be approved."""

    schema_version: Literal["1.0"] = "1.0"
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
    schema_version: Literal["1.0"] = "1.0"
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
