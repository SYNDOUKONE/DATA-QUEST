"use client";

import { Crown, Loader2, ReceiptText, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { aiApi } from "@/lib/ai-api";
import { subscriptionApi } from "@/lib/subscription-api";
import type { AIQuotaInfo, PlanRead, SubscriptionStatus } from "@/types";

function formatPrice(plan: PlanRead) {
  if (plan.price_amount === 0) return "Gratuit";
  return new Intl.NumberFormat("fr-FR", { style: "currency", currency: plan.currency }).format(plan.price_amount);
}

export default function PremiumPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [plans, setPlans] = useState<PlanRead[]>([]);
  const [subscription, setSubscription] = useState<SubscriptionStatus | null>(null);
  const [usage, setUsage] = useState<AIQuotaInfo | null>(null);
  const [loading, setLoading] = useState(true);
  const [checkoutLoading, setCheckoutLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadPremium() {
      try {
        const [planData, statusData, usageData] = await Promise.all([
          subscriptionApi.plans(authToken),
          subscriptionApi.status(authToken),
          aiApi.usage(authToken),
        ]);
        if (active) {
          setPlans(planData);
          setSubscription(statusData);
          setUsage(usageData);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les formules.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadPremium();
    return () => {
      active = false;
    };
  }, [token]);

  async function checkout(planSlug: string) {
    if (!token) return;
    setCheckoutLoading(true);
    setError(null);
    try {
      const result = await subscriptionApi.checkout(token, planSlug, `${window.location.origin}/dashboard/premium`);
      window.location.assign(result.checkout_url);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Le checkout est indisponible.");
      setCheckoutLoading(false);
    }
  }

  async function changeSubscription(action: "cancel" | "resume") {
    if (!token) return;
    setActionLoading(true);
    setError(null);
    try {
      if (action === "cancel") await subscriptionApi.cancel(token);
      else await subscriptionApi.resume(token);
      setSubscription(await subscriptionApi.status(token));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de modifier l’abonnement.");
    } finally {
      setActionLoading(false);
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement des formules…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <Badge>Phase 5 · Freemium</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">DATA QUEST Premium</h1>
          <p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Choisissez la formule qui vous convient. Les prix et quotas sont configurables côté serveur.</p>
        </div>
        <Crown className="hidden h-10 w-10 text-brand-600 sm:block" />
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}
      {loading ? <PageLoader label="Chargement de votre abonnement…" /> : subscription ? (
        <>
          <Card className="mt-6 border-brand-200 bg-brand-50 dark:border-brand-900 dark:bg-slate-900">
            <CardHeader>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div><CardDescription>Votre formule actuelle</CardDescription><CardTitle className="pt-1 text-2xl">{subscription.plan.name}</CardTitle></div>
                <Badge className={subscription.is_premium ? "bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200" : ""}>{subscription.is_premium ? "Premium actif" : "Free actif"}</Badge>
              </div>
              <CardDescription className="leading-6">{subscription.plan.description}</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              <div className="flex flex-wrap gap-2">{subscription.plan.features.map((feature) => <Badge key={feature} className="bg-white text-slate-600 dark:bg-slate-800 dark:text-slate-300">{feature}</Badge>)}</div>
              {subscription.current_period_end && <p className="text-sm text-slate-500">Prochaine échéance : {new Date(subscription.current_period_end).toLocaleDateString("fr-FR")}</p>}
              {subscription.is_premium && (subscription.cancel_at_period_end ? <Button variant="outline" onClick={() => changeSubscription("resume")} disabled={actionLoading}>Réactiver le renouvellement</Button> : <Button variant="outline" onClick={() => changeSubscription("cancel")} disabled={actionLoading}>Annuler au prochain renouvellement</Button>)}
            </CardContent>
          </Card>

          <section className="mt-8">
            <h2 className="text-2xl font-black tracking-tight">Les formules</h2>
            <div className="mt-5 grid gap-5 lg:grid-cols-2">
              {plans.map((plan) => {
                const current = subscription.plan.slug === plan.slug;
                return (
                  <Card key={plan.id} className={plan.slug === "premium" ? "border-brand-500" : ""}>
                    <CardHeader>
                      <div className="flex items-start justify-between gap-3"><CardTitle>{plan.name}</CardTitle>{current && <Badge>Actuel</Badge>}</div>
                      <p className="pt-2 text-3xl font-black text-brand-600 dark:text-brand-100">{formatPrice(plan)}</p>
                      <CardDescription className="leading-6">{plan.description}</CardDescription>
                    </CardHeader>
                    <CardContent className="flex flex-col gap-5">
                      <ul className="flex flex-col gap-2 text-sm text-slate-600 dark:text-slate-300">{plan.features.map((feature) => <li key={feature} className="flex items-center gap-2"><Sparkles className="h-4 w-4 text-brand-600" />{feature}</li>)}</ul>
                      {plan.slug === "premium" && !subscription.is_premium ? <Button onClick={() => checkout(plan.slug)} disabled={checkoutLoading}>{checkoutLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Crown className="h-4 w-4" />}Passer à Premium</Button> : current ? <Button variant="secondary" disabled>Formule actuelle</Button> : null}
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </section>

          <section className="mt-8 grid gap-5 lg:grid-cols-2">
            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><ReceiptText className="h-5 w-5" />Historique de facturation</CardTitle><CardDescription>Les paiements sont confirmés par le provider, jamais par un flag frontend.</CardDescription></CardHeader>
              <CardContent>{subscription.billing_history.length === 0 ? <p className="text-sm text-slate-500">Aucun paiement pour le moment.</p> : <div className="flex flex-col gap-3">{subscription.billing_history.map((payment) => <div key={payment.id} className="flex items-center justify-between gap-3 rounded-2xl bg-slate-50 p-3 text-sm dark:bg-slate-800"><div><p className="font-bold">{payment.provider_payment_id}</p><p className="text-xs text-slate-500">{new Date(payment.created_at).toLocaleDateString("fr-FR")}</p></div><div className="text-right"><p className="font-bold">{payment.amount} {payment.currency}</p><Badge className="mt-1">{payment.status}</Badge></div></div>)}</div>}</CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>Quotas IA de votre formule</CardTitle><CardDescription>Les limites Premium sont appliquées par le backend.</CardDescription></CardHeader>
              <CardContent>{usage ? <dl className="grid gap-4 text-sm sm:grid-cols-2"><div><dt className="text-slate-500">Requêtes / jour</dt><dd className="mt-1 text-xl font-black">{usage.daily_requests_used}/{usage.daily_requests_limit}</dd></div><div><dt className="text-slate-500">Tokens / jour</dt><dd className="mt-1 text-xl font-black">{usage.daily_tokens_used}/{usage.daily_tokens_limit}</dd></div></dl> : <PageLoader label="Chargement des quotas…" />}</CardContent>
            </Card>
          </section>
        </>
      ) : null}
      <p className="mt-6 text-xs leading-5 text-slate-400">Le checkout nécessite un provider de paiement configuré côté serveur. Aucun paiement n’est simulé dans cette application.</p>
    </AppShell>
  );
}
