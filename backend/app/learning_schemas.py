from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ContentBlock(BaseModel):
    type: Literal["heading", "paragraph", "code"]
    text: str
    language: str | None = None


class SchoolRead(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    position: int


class LearningPathSummary(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    level: str
    lesson_count: int
    completed_count: int


class SchoolWithPaths(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    position: int
    learning_paths: list[LearningPathSummary]


class LessonSummary(BaseModel):
    id: int
    slug: str
    title: str
    position: int
    xp_reward: int
    completed: bool
    is_unlocked: bool = True
    locked_reason: str | None = None


class ModuleRead(BaseModel):
    id: int
    title: str
    description: str
    position: int
    lessons: list[LessonSummary]


class CourseRead(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    position: int
    modules: list[ModuleRead]


class LearningPathDetail(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    level: str
    school_name: str
    lesson_count: int
    completed_count: int
    courses: list[CourseRead]


class ExercisePublic(BaseModel):
    id: int
    kind: str
    prompt: str
    options: list[str] | None
    position: int
    xp_reward: int


class LessonDetail(BaseModel):
    id: int
    slug: str
    title: str
    content: list[ContentBlock]
    xp_reward: int
    completed: bool
    exercises: list[ExercisePublic]


class ExerciseSubmit(BaseModel):
    answer: str


class LessonCompleteResult(BaseModel):
    lesson_id: int
    completed: bool
    xp_awarded: int
    total_xp: int
    completed_lessons: int


class ExerciseResult(BaseModel):
    exercise_id: int
    is_correct: bool
    explanation: str
    correct_answer: str
    xp_awarded: int
    total_xp: int
    lesson_completion: LessonCompleteResult | None = None


class ProgressSummary(BaseModel):
    total_xp: int
    completed_lessons: int
    total_lessons: int
    completion_rate: float
    last_completed_at: datetime | None
