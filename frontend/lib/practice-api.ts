import { apiFetch } from "@/lib/api";
import type {
  AssessmentAttemptResult,
  AssessmentRead,
  CertificateRead,
  CodeExecutionStatus,
  ExecutionResult,
  ProjectRead,
  ProjectSubmissionRead,
} from "@/types";

export const practiceApi = {
  status: (token: string) => apiFetch<CodeExecutionStatus>("/practice/status", { token }),
  execute: (token: string, language: "python" | "sql", code: string) =>
    apiFetch<ExecutionResult>("/practice/execute", { method: "POST", body: { language, code }, token }),
  projects: (token: string) => apiFetch<ProjectRead[]>("/projects", { token }),
  submitProject: (token: string, projectId: number, content: string) =>
    apiFetch<ProjectSubmissionRead>(`/projects/${projectId}/submit`, { method: "POST", body: { content }, token }),
  submissions: (token: string) => apiFetch<ProjectSubmissionRead[]>("/project-submissions", { token }),
  assessments: (token: string, learningPathId?: number) =>
    apiFetch<AssessmentRead[]>(`/assessments${learningPathId ? `?learning_path_id=${learningPathId}` : ""}`, { token }),
  attemptAssessment: (token: string, assessmentId: number, answers: Record<string, string>) =>
    apiFetch<AssessmentAttemptResult>(`/assessments/${assessmentId}/attempt`, {
      method: "POST",
      body: { answers },
      token,
    }),
  issueCertificate: (token: string, learningPathId: number) =>
    apiFetch<CertificateRead>("/certificates/issue", { method: "POST", body: { learning_path_id: learningPathId }, token }),
  myCertificates: (token: string) => apiFetch<CertificateRead[]>("/certificates/mine", { token }),
  verifyCertificate: (uid: string) => apiFetch<CertificateRead>(`/certificates/verify/${uid}`),
};
