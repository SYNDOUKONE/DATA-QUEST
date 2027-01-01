from typing import Literal

from pydantic import BaseModel, Field


class TutorRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    lesson_id: int | None = None


class ExerciseGenerationRequest(BaseModel):
    lesson_id: int
    count: int = Field(default=1, ge=1, le=5)
    save: bool = True


class AIUsageTokens(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class AIQuotaInfo(BaseModel):
    daily_requests_used: int
    daily_requests_limit: int
    daily_tokens_used: int
    daily_tokens_limit: int
    per_minute_requests_used: int
    per_minute_requests_limit: int


class TutorResponse(BaseModel):
    answer: str
    conversation_id: int
    usage: AIUsageTokens
    quota: AIQuotaInfo


class HintResponse(BaseModel):
    hint: str
    usage: AIUsageTokens
    quota: AIQuotaInfo


class GeneratedExercise(BaseModel):
    kind: Literal["single_choice", "true_false", "fill_blank"]
    prompt: str
    options: list[str] | None = None
    correct_answer: str
    explanation: str


class ExerciseGenerationResponse(BaseModel):
    exercises: list[GeneratedExercise]
    saved_exercise_ids: list[int] = Field(default_factory=list)
    saved: bool = False
    usage: AIUsageTokens
    quota: AIQuotaInfo
