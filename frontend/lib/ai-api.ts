import { apiFetch } from "@/lib/api";
import type {
  AIQuotaInfo,
  AIStatus,
  ExerciseGenerationResponse,
  HintResponse,
  TutorResponse,
} from "@/types";

export const aiApi = {
  status: (token: string) => apiFetch<AIStatus>("/ai/status", { token }),
  tutor: (token: string, question: string, lessonId?: number) =>
    apiFetch<TutorResponse>("/ai/tutor", {
      method: "POST",
      body: { question, lesson_id: lessonId ?? null },
      token,
    }),
  hint: (token: string, exerciseId: number) =>
    apiFetch<HintResponse>(`/ai/hints/${exerciseId}`, { method: "POST", token }),
  generateExercises: (token: string, lessonId: number, count: number) =>
    apiFetch<ExerciseGenerationResponse>("/ai/exercises", {
      method: "POST",
      body: { lesson_id: lessonId, count },
      token,
    }),
  usage: (token: string) => apiFetch<AIQuotaInfo>("/ai/usage", { token }),
};
