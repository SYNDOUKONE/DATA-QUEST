import { apiFetch } from "@/lib/api";
import type {
  ExerciseResult,
  LessonCompleteResult,
  LessonDetail,
  LearningPathDetail,
  ProgressSummary,
  SchoolWithPaths,
} from "@/types";

export const learningApi = {
  schools: (token: string) => apiFetch<SchoolWithPaths[]>("/learning/schools", { token }),
  path: (token: string, slug: string) => apiFetch<LearningPathDetail>(`/learning/paths/${slug}`, { token }),
  lesson: (token: string, id: number) => apiFetch<LessonDetail>(`/learning/lessons/${id}`, { token }),
  submitExercise: (token: string, id: number, answer: string) =>
    apiFetch<ExerciseResult>(`/learning/exercises/${id}/submit`, {
      method: "POST",
      body: { answer },
      token,
    }),
  completeLesson: (token: string, id: number) =>
    apiFetch<LessonCompleteResult>(`/learning/lessons/${id}/complete`, { method: "POST", token }),
  progress: (token: string) => apiFetch<ProgressSummary>("/learning/progress", { token }),
};
