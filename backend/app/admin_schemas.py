from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.learning_schemas import ContentBlock

RoleName = Literal["student", "instructor", "administrator", "super_admin"]


class AdminUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    username: str
    role: RoleName
    is_active: bool
    created_at: datetime


class AdminUserUpdate(BaseModel):
    role: RoleName | None = None
    is_active: bool | None = None


class AIKeyUpdate(BaseModel):
    api_key: str = Field(min_length=8, max_length=512)


class AIKeyStatus(BaseModel):
    user_id: int
    username: str
    configured: bool
    updated_at: datetime | None


class SchoolCreate(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9-]+$")
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1)
    position: int = 0


class SchoolUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    description: str | None = None
    position: int | None = None


class CourseCreate(BaseModel):
    learning_path_id: int
    slug: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=1, max_length=180)
    description: str
    position: int = 0


class ModuleCreate(BaseModel):
    course_id: int
    title: str = Field(min_length=1, max_length=180)
    description: str
    position: int = 0


class LessonCreate(BaseModel):
    module_id: int
    slug: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str = Field(min_length=1, max_length=180)
    content: list[ContentBlock]
    position: int = 0
    xp_reward: int = 10
    is_published: bool = True


class ExerciseCreate(BaseModel):
    lesson_id: int
    kind: Literal["single_choice", "true_false", "fill_blank"]
    prompt: str
    options: list[str] | None = None
    correct_answer: str
    explanation: str
    position: int = 0
    xp_reward: int = 20


class ExerciseUpdate(BaseModel):
    prompt: str | None = None
    correct_answer: str | None = None
    explanation: str | None = None


class AnnouncementCreate(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    content: str = Field(min_length=1)
    is_published: bool = False


class AnnouncementUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=180)
    content: str | None = None
    is_published: bool | None = None


class ReportCreate(BaseModel):
    reason: str = Field(min_length=1)


class ReportUpdate(BaseModel):
    status: Literal["open", "reviewed", "closed"]


class AnnouncementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    created_at: datetime


class AuditLogRead(BaseModel):
    id: int
    user_id: int | None
    username: str | None
    action: str
    entity_type: str
    entity_id: str | None
    details: dict | None
    created_at: datetime


class AIUsageAdminRead(BaseModel):
    id: int
    username: str
    provider: str
    model: str
    endpoint: str
    total_tokens: int
    created_at: datetime


class SubscriptionAdminRead(BaseModel):
    id: int
    username: str
    plan_name: str
    status: str
    current_period_end: datetime


class AdminOverview(BaseModel):
    users_count: int
    schools_count: int
    lessons_count: int
    active_subscriptions: int
    ai_tokens_used: int
    open_reports: int
