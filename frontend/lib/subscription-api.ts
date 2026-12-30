import { apiFetch } from "@/lib/api";
import type {
  CheckoutResponse,
  PlanRead,
  SubscriptionActionResponse,
  SubscriptionStatus,
} from "@/types";

export const subscriptionApi = {
  plans: (token: string) => apiFetch<PlanRead[]>("/subscriptions/plans", { token }),
  status: (token: string) => apiFetch<SubscriptionStatus>("/subscriptions/status", { token }),
  checkout: (token: string, planSlug: string, returnUrl: string) =>
    apiFetch<CheckoutResponse>("/subscriptions/checkout", {
      method: "POST",
      body: { plan_slug: planSlug, return_url: returnUrl },
      token,
    }),
  cancel: (token: string) =>
    apiFetch<SubscriptionActionResponse>("/subscriptions/cancel", { method: "POST", token }),
  resume: (token: string) =>
    apiFetch<SubscriptionActionResponse>("/subscriptions/resume", { method: "POST", token }),
};
