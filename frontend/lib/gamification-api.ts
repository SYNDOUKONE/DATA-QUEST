import { apiFetch } from "@/lib/api";
import type {
  ChallengeClaimResult,
  ChallengeRead,
  FriendRead,
  GamificationSummary,
  HeartRecoveryResult,
  LeaderboardResponse,
} from "@/types";

export const gamificationApi = {
  summary: (token: string) => apiFetch<GamificationSummary>("/gamification/summary", { token }),
  challenges: (token: string) => apiFetch<ChallengeRead[]>("/gamification/challenges", { token }),
  claimChallenge: (token: string, slug: string) =>
    apiFetch<ChallengeClaimResult>(`/gamification/challenges/${slug}/claim`, { method: "POST", token }),
  leaderboard: (token: string, period: string) =>
    apiFetch<LeaderboardResponse>(`/gamification/leaderboards?period=${period}`, { token }),
  addFriend: (token: string, username: string) =>
    apiFetch<FriendRead>(`/gamification/friends/${encodeURIComponent(username)}`, { method: "POST", token }),
  friends: (token: string) => apiFetch<FriendRead[]>("/gamification/friends", { token }),
  acceptFriend: (token: string, username: string) =>
    apiFetch<FriendRead>(`/gamification/friends/${encodeURIComponent(username)}/accept`, { method: "POST", token }),
  updateTimezone: (token: string, timezone: string) =>
    apiFetch<GamificationSummary>("/gamification/timezone", { method: "PATCH", body: { timezone }, token }),
  updatePrivacy: (token: string, isListed: boolean) =>
    apiFetch<GamificationSummary>("/gamification/privacy", { method: "PATCH", body: { is_listed: isListed }, token }),
  recoverHeart: (token: string) => apiFetch<HeartRecoveryResult>("/gamification/hearts/recover", { method: "POST", token }),
};
