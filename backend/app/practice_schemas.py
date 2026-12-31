from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ExecutionRequest(BaseModel):
    language: Literal["python", "sql"]
    code: str = Field(min_length=1, max_length=10000)


class ExecutionResult(BaseModel):
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int


class ProjectRead(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    school_name: str
    module_ids: list[int] = Field(default_factory=list)
    required_modules: list[str] = Field(default_factory=list)
    is_unlocked: bool = True
    locked_reason: str | None = None
    objectives: list[str]
    prerequisites: list[str]
    dataset: dict
    instructions: str
    deliverables: list[str]
    rubric: dict


class ProjectSubmissionCreate(BaseModel):
    content: str = Field(min_length=1, max_length=20000)


class ProjectSubmissionReview(BaseModel):
    status: Literal["pending", "approved", "rejected"]


class ProjectSubmissionRead(BaseModel):
    id: int
    project_id: int
    content: str
    status: str
    submitted_at: datetime
    reviewed_at: datetime | None


class AssessmentQuestionPublic(BaseModel):
    id: str
    prompt: str
    options: list[str] | None


class AssessmentRead(BaseModel):
    id: int
    learning_path_id: int
    title: str
    description: str
    passing_score: int
    questions: list[AssessmentQuestionPublic]


class AssessmentAttemptRequest(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)


class AssessmentAttemptResult(BaseModel):
    assessment_id: int
    score: int
    passed: bool
    corrections: list[dict]


class CertificateIssueRequest(BaseModel):
    learning_path_id: int


class CertificateRead(BaseModel):
    id: int
    certificate_uid: str
    learning_path_title: str
    learner_name: str
    issued_at: datetime
    verification_url: str
