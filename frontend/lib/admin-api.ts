import { apiFetch } from "@/lib/api";
import type {
  AdminAIUsage,
  AdminAIKeyStatus,
  AdminAnnouncement,
  AdminOverview,
  AdminReport,
  AdminSchool,
  AdminSubscription,
  AdminUser,
  AuditLogEntry,
  RoleName,
} from "@/types";

export const adminApi = {
  overview: (token: string) => apiFetch<AdminOverview>("/admin/overview", { token }),
  users: (token: string) => apiFetch<AdminUser[]>("/admin/users", { token }),
  updateUser: (token: string, userId: number, role: RoleName) =>
    apiFetch<AdminUser>(`/admin/users/${userId}`, { method: "PATCH", body: { role }, token }),
  aiKeys: (token: string) => apiFetch<AdminAIKeyStatus[]>("/admin/ai-keys", { token }),
  saveAIKey: (token: string, userId: number, apiKey: string) =>
    apiFetch<AdminAIKeyStatus>(`/admin/users/${userId}/ai-key`, { method: "PUT", body: { api_key: apiKey }, token }),
  deleteAIKey: (token: string, userId: number) =>
    apiFetch<AdminAIKeyStatus>(`/admin/users/${userId}/ai-key`, { method: "DELETE", token }),
  schools: (token: string) => apiFetch<AdminSchool[]>("/admin/schools", { token }),
  createSchool: (token: string, payload: { slug: string; name: string; description: string }) =>
    apiFetch<{ id: number }>("/admin/schools", { method: "POST", body: payload, token }),
  announcements: (token: string) => apiFetch<AdminAnnouncement[]>("/admin/announcements", { token }),
  createAnnouncement: (token: string, payload: { title: string; content: string; is_published: boolean }) =>
    apiFetch<{ id: number }>("/admin/announcements", { method: "POST", body: payload, token }),
  auditLogs: (token: string) => apiFetch<AuditLogEntry[]>("/admin/audit-logs", { token }),
  aiUsage: (token: string) => apiFetch<AdminAIUsage[]>("/admin/ai-usage", { token }),
  subscriptions: (token: string) => apiFetch<AdminSubscription[]>("/admin/subscriptions", { token }),
  reports: (token: string) => apiFetch<AdminReport[]>("/admin/reports", { token }),
  updateReport: (token: string, reportId: number, status: "open" | "reviewed" | "closed") =>
    apiFetch<{ id: number; status: string }>(`/admin/reports/${reportId}`, { method: "PATCH", body: { status }, token }),
};
