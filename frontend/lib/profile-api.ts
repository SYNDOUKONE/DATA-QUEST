import { apiFetch } from "@/lib/api";
import type { Avatar, Language, User } from "@/types";

export const profileApi = {
  updateAvatar: (token: string, avatar: Partial<Avatar>) =>
    apiFetch<User>("/profile/avatar", { method: "PATCH", body: avatar, token }),
  updateLanguage: (token: string, language: Language) =>
    apiFetch<User>("/profile/language", { method: "PATCH", body: { language }, token }),
};
