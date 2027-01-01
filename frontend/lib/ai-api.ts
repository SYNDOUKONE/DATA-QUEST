import { apiFetch } from "@/lib/api";
import type {
  AIQuotaInfo,
  AIStatus,
  ExerciseGenerationResponse,
  HintResponse,
  TutorResponse,
} from "@/types";

function keyHeaders(apiKey?: string) {
  return apiKey ? { "X-Mistral-API-Key": apiKey } : undefined;
}

export const aiApi = {
  status: (token: string, apiKey?: string) =>
    apiFetch<AIStatus>("/ai/status", { token, headers: keyHeaders(apiKey) }),
  tutor: (token: string, question: string, lessonId?: number, apiKey?: string) =>
    apiFetch<TutorResponse>("/ai/tutor", {
      method: "POST",
      body: { question, lesson_id: lessonId ?? null },
      token,
      headers: keyHeaders(apiKey),
    }),
  hint: (token: string, exerciseId: number, apiKey?: string) =>
    apiFetch<HintResponse>(`/ai/hints/${exerciseId}`, { method: "POST", token, headers: keyHeaders(apiKey) }),
  generateExercises: (token: string, lessonId: number, count: number, apiKey?: string, save = true) =>
    apiFetch<ExerciseGenerationResponse>("/ai/exercises", {
      method: "POST",
      body: { lesson_id: lessonId, count, save },
      token,
      headers: keyHeaders(apiKey),
    }),
  usage: (token: string) => apiFetch<AIQuotaInfo>("/ai/usage", { token }),
};
