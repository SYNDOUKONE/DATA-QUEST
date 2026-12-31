import { apiFetch } from "@/lib/api";
import type { Avatar, User } from "@/types";

export const profileApi = {
  updateAvatar: (token: string, avatar: Partial<Avatar>) =>
    apiFetch<User>("/profile/avatar", { method: "PATCH", body: avatar, token }),
};
