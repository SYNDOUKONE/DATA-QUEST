import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.prompts import context_message, system_prompt
from app.ai.provider import AIProvider, AIProviderError, AIResponse
from app.ai.quotas import get_quota_info, request_max_tokens
from app.ai.schemas import (
    AIUsageTokens,
    ExerciseGenerationResponse,
    GeneratedExercise,
    HintResponse,
    TutorResponse,
)
from app.config import settings
from app.gamification_service import level_info
from app.i18n import exercise_localization, language_for, lesson_localization, translated_field
from app.learning_service import total_xp
from app.models import AIConversation, AIMessage, AIUsage, Exercise, ExerciseAttempt, Lesson, User


class AITutorService:
    def __init__(self, db: Session, user: User, provider: AIProvider) -> None:
        self.db = db
        self.user = user
        self.provider = provider

    def build_context(self, lesson_id: int | None = None) -> dict:
        language = language_for(self.user)
        lesson = self.db.get(Lesson, lesson_id) if lesson_id is not None else None
        school_name = None
        course_title = None
        lesson_title = None
        objectives = ["Apprentissage général Data & AI" if language == "fr" else "General Data & AI learning"]
        if lesson is not None:
            lesson_title, _ = lesson_localization(lesson, language)
            course_title = translated_field(lesson.module.course, language, "title")
            school_name = translated_field(lesson.module.course.learning_path.school, language, "name")
            objectives = [f"Maîtriser : {lesson_title}" if language == "fr" else f"Master: {lesson_title}"]

        previous_mistakes = self.db.scalars(
            select(Exercise.prompt)
            .join(ExerciseAttempt, ExerciseAttempt.exercise_id == Exercise.id)
            .where(ExerciseAttempt.user_id == self.user.id, ExerciseAttempt.is_correct.is_(False))
            .order_by(ExerciseAttempt.created_at.desc())
            .limit(5)
        ).all()
        return {
            "school": school_name,
            "course": course_title,
            "lesson": lesson_title,
            "learner_level": level_info(total_xp(self.db, self.user.id)).name,
            "previous_mistakes": previous_mistakes,
            "knowledge_gaps": previous_mistakes,
            "objectives": objectives,
        }

    def messages(self, context: dict, content: str) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": system_prompt(language_for(self.user)) + "\n" + context_message(context)},
            {"role": "user", "content": content},
        ]

    def usage_tokens(self, response: AIResponse) -> AIUsageTokens:
        return AIUsageTokens(
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            total_tokens=response.total_tokens,
        )

    def record_usage(self, response: AIResponse, endpoint: str, conversation: AIConversation | None = None) -> None:
        self.db.add(
            AIUsage(
                user_id=self.user.id,
                conversation_id=conversation.id if conversation else None,
                provider=response.provider,
                model=response.model,
                endpoint=endpoint,
                prompt_tokens=response.prompt_tokens,
                completion_tokens=response.completion_tokens,
                total_tokens=response.total_tokens,
            )
        )

    async def tutor(self, question: str, lesson_id: int | None = None) -> TutorResponse:
        max_tokens = request_max_tokens(self.db, self.user)
        context = self.build_context(lesson_id)
        conversation = self.db.scalar(
            select(AIConversation)
            .where(AIConversation.user_id == self.user.id, AIConversation.lesson_id == lesson_id)
            .order_by(AIConversation.created_at.desc())
        )
        base_messages = self.messages(context, question)
        if conversation is not None:
            history = self.db.scalars(
                select(AIMessage)
                .where(AIMessage.conversation_id == conversation.id)
                .order_by(AIMessage.created_at)
            ).all()
            base_messages = [
                base_messages[0],
                *[
                    {"role": message.role, "content": message.content}
                    for message in history[-10:]
                ],
                base_messages[1],
            ]
        response = await self.provider.chat(
            base_messages,
            model=settings.mistral_model,
            max_tokens=max_tokens,
        )

        if conversation is None:
            conversation = AIConversation(user_id=self.user.id, lesson_id=lesson_id)
            self.db.add(conversation)
            self.db.flush()
        self.db.add(AIMessage(conversation_id=conversation.id, role="user", content=question))
        self.db.add(AIMessage(conversation_id=conversation.id, role="assistant", content=response.content))
        self.record_usage(response, "tutor", conversation)
        self.db.commit()
        return TutorResponse(
            answer=response.content,
            conversation_id=conversation.id,
            usage=self.usage_tokens(response),
            quota=get_quota_info(self.db, self.user),
        )

    async def hint(self, exercise_id: int) -> HintResponse | None:
        exercise = self.db.get(Exercise, exercise_id)
        if exercise is None:
            return None
        context = self.build_context(exercise.lesson_id)
        localized = exercise_localization(exercise, language_for(self.user))
        options = " | ".join(localized["options"] or [])
        content = (
            f"Exercice : {localized['prompt']}\nOptions : {options}\n"
            "Donne un indice pédagogique court. Ne révèle pas la réponse et ne donne pas la correction."
            if language_for(self.user) == "fr"
            else
            f"Exercise: {localized['prompt']}\nOptions: {options}\n"
            "Give a short pedagogical hint. Do not reveal the answer or the correction."
        )
        response = await self.provider.chat(
            self.messages(context, content),
            model=settings.mistral_model,
            max_tokens=request_max_tokens(self.db, self.user),
        )
        self.record_usage(response, "hint")
        self.db.commit()
        return HintResponse(
            hint=response.content,
            usage=self.usage_tokens(response),
            quota=get_quota_info(self.db, self.user),
        )

    async def generate_exercises(self, lesson_id: int, count: int, save: bool = True) -> ExerciseGenerationResponse | None:
        lesson = self.db.get(Lesson, lesson_id)
        if lesson is None:
            return None
        language = language_for(self.user)
        lesson_title, _ = lesson_localization(lesson, language)
        context = self.build_context(lesson.id)
        if language == "en":
            content = (
                f"Create {count} practice exercise(s) for the lesson “{lesson_title}”.\n"
                "Return only a JSON object with an `exercises` key.\n"
                "Each exercise must contain `kind` (single_choice, true_false or fill_blank), `prompt`, "
                "`options` (list or null), `correct_answer` and `explanation`, all in English.\n"
                "Do not create administrator content and never request an API key."
            )
        else:
            content = (
                f"Crée {count} exercice(s) de pratique pour la leçon « {lesson_title} ».\n"
                "Retourne uniquement un objet JSON avec une clé `exercises`.\n"
                "Chaque exercice doit contenir `kind` (single_choice, true_false ou fill_blank), `prompt`, "
                "`options` (liste ou null), `correct_answer` et `explanation`, tous en français.\n"
                "Ne crée pas de contenu administrateur et ne demande aucune clé API."
            )
        response = await self.provider.chat(
            self.messages(context, content),
            model=settings.mistral_model,
            max_tokens=request_max_tokens(self.db, self.user),
            json_mode=True,
        )
        try:
            raw_content = response.content.strip()
            if raw_content.startswith("```"):
                raw_content = raw_content.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            data = json.loads(raw_content)
            exercises = [GeneratedExercise.model_validate(item) for item in data["exercises"]]
            if len(exercises) != count:
                raise ValueError("Invalid exercise count")
            for exercise in exercises:
                if exercise.kind in {"single_choice", "true_false"} and not exercise.options:
                    raise ValueError("Missing exercise options")
                if exercise.options and exercise.correct_answer not in exercise.options:
                    raise ValueError("Answer is not among the options")
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
            raise AIProviderError("Invalid generated exercises") from error

        saved_exercise_ids = []
        if save:
            positions = self.db.scalars(select(Exercise.position).where(Exercise.lesson_id == lesson.id)).all()
            next_position = max(positions, default=0) + 1
            for index, exercise in enumerate(exercises):
                values = exercise.model_dump()
                record = Exercise(
                    lesson_id=lesson.id,
                    kind=exercise.kind,
                    prompt=exercise.prompt,
                    options=exercise.options,
                    correct_answer=exercise.correct_answer,
                    explanation=exercise.explanation,
                    position=next_position + index,
                    xp_reward=20,
                    translations={language: values},
                )
                self.db.add(record)
                self.db.flush()
                saved_exercise_ids.append(record.id)

        from app import admin_service

        admin_service.log_action(
            self.db,
            self.user,
            "ai_exercises.generated",
            "lesson",
            lesson.id,
            {"count": len(exercises), "saved": save},
        )
        self.record_usage(response, "exercise_generation")
        self.db.commit()
        return ExerciseGenerationResponse(
            exercises=exercises,
            saved_exercise_ids=saved_exercise_ids,
            saved=save,
            usage=self.usage_tokens(response),
            quota=get_quota_info(self.db, self.user),
        )
