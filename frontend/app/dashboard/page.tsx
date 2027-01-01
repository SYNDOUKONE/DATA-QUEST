"use client";

import { ArrowRight, BookOpen, Crown, Database, Flame, Gem, Heart, ShieldCheck, Sparkles, Trophy } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { QuestyMascot } from "@/components/questy-mascot";
import { UserAvatar } from "@/components/user-avatar";
import { Badge } from "@/components/ui/badge";
import { buttonStyles } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { gamificationApi } from "@/lib/gamification-api";
import { learningApi } from "@/lib/learning-api";
import { subscriptionApi } from "@/lib/subscription-api";
import type { GamificationSummary, ProgressSummary, SchoolWithPaths, SubscriptionStatus } from "@/types";

export default function DashboardPage() {
  const { user, token, loading } = useAuth();
  const router = useRouter();
  const language = user?.language;
  const [progress, setProgress] = useState<ProgressSummary | null>(null);
  const [schools, setSchools] = useState<SchoolWithPaths[]>([]);
  const [gamification, setGamification] = useState<GamificationSummary | null>(null);
  const [subscription, setSubscription] = useState<SubscriptionStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadDashboard() {
      try {
        const [progressData, schoolsData, gamificationData, subscriptionData] = await Promise.all([
          learningApi.progress(authToken),
          learningApi.schools(authToken),
          gamificationApi.summary(authToken),
          subscriptionApi.status(authToken),
        ]);
        if (active) {
          setProgress(progressData);
          setSchools(schoolsData);
          setGamification(gamificationData);
          setSubscription(subscriptionData);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger votre progression.");
      }
    }
    void loadDashboard();
    return () => {
      active = false;
    };
  }, [token, language]);

  if (loading) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de votre espace…" /></main>;
  }
  if (!user) return null;

  const pythonPath = schools.flatMap((school) => school.learning_paths).find((path) => path.slug === "python-fondamentaux");
  const pythonPercentage = pythonPath?.lesson_count ? Math.round((pythonPath.completed_count / pythonPath.lesson_count) * 100) : 0;
  const unlockedBadges = gamification?.badges.filter((badge) => badge.awarded).length ?? 0;

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-6 overflow-hidden rounded-4xl bg-brand-600 p-6 text-white shadow-soft sm:p-8 lg:flex-row lg:items-center">
        <div>
          <Badge className="bg-white/20 text-white">Phases 2 & 3 · Apprendre et progresser</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Bonjour, {user.username} !</h1>
          <p className="mt-3 max-w-xl leading-7 text-brand-100">Explorez les 8 écoles Data & AI, terminez vos leçons et faites grandir votre streak.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/dashboard/parcours" className={buttonStyles({ variant: "secondary", className: "bg-white text-brand-700 hover:bg-brand-50" })}>Explorer les écoles <ArrowRight className="h-4 w-4" /></Link>
            <Link href="/dashboard/classement" className={buttonStyles({ variant: "ghost", className: "text-white hover:bg-white/10 hover:text-white" })}>Voir mes récompenses</Link>
          </div>
        </div>
        <QuestyMascot className="mx-auto w-40 shrink-0 drop-shadow-xl lg:w-48" />
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}

      <section className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4" aria-label="Progression et gamification">
        <Card><CardHeader className="pb-3"><CardDescription>XP & niveau</CardDescription><CardTitle className="text-2xl">{gamification ? `${gamification.total_xp} XP · ${gamification.level.name}` : "—"}</CardTitle></CardHeader><CardContent><Progress value={gamification?.level.progress_rate ?? 0} label="Progression du niveau" /></CardContent></Card>
        <Card><CardHeader className="pb-3"><CardDescription>Leçons terminées</CardDescription><CardTitle className="text-3xl">{progress ? `${progress.completed_lessons}/${progress.total_lessons}` : "—"}</CardTitle></CardHeader><CardContent><p className="text-sm text-slate-500 dark:text-slate-400">{progress ? `${progress.completion_rate}% du catalogue complet.` : "Chargement…"}</p></CardContent></Card>
        <Card><CardHeader className="pb-3"><CardDescription>Streak</CardDescription><CardTitle className="flex items-center gap-2 text-3xl"><Flame className="h-7 w-7 text-orange-500" />{gamification?.current_streak ?? "—"}</CardTitle></CardHeader><CardContent><p className="text-sm text-slate-500 dark:text-slate-400">Record : {gamification?.longest_streak ?? "—"} jour(s)</p></CardContent></Card>
        <Card><CardHeader className="pb-3"><CardDescription>Hearts & gems</CardDescription><CardTitle className="flex flex-wrap gap-4 text-2xl"><span className="flex items-center gap-1"><Heart className="h-6 w-6 text-red-500" />{gamification?.hearts ?? "—"}</span><span className="flex items-center gap-1"><Gem className="h-6 w-6 text-blue-500" />{gamification?.gems ?? "—"}</span></CardTitle></CardHeader></Card>
      </section>

      <section className="mt-6">
        <Link href="/dashboard/classement" className="group block">
          <Card className="transition group-hover:border-brand-500">
            <CardContent className="flex flex-col items-start justify-between gap-4 p-6 sm:flex-row sm:items-center">
              <div className="flex items-start gap-4"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100"><Trophy className="h-6 w-6" /></span><div><h2 className="text-xl font-black">Classement, défis et badges</h2><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{unlockedBadges} badge(s) débloqué(s) · Relevez les défis quotidiens pour gagner des gems.</p></div></div>
              <ArrowRight className="h-5 w-5 text-brand-600 transition group-hover:translate-x-1" />
            </CardContent>
          </Card>
        </Link>
      </section>

      <section className="mt-6">
        <Link href="/dashboard/premium" className="group block">
          <Card className="transition group-hover:border-brand-500">
            <CardContent className="flex flex-col items-start justify-between gap-4 p-6 sm:flex-row sm:items-center">
              <div className="flex items-start gap-4"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100"><Crown className="h-6 w-6" /></span><div><h2 className="text-xl font-black">Formule {subscription?.plan.name ?? "Free"} · Premium & freemium</h2><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Consultez vos avantages, votre historique de facturation et vos quotas IA.</p></div></div>
              <ArrowRight className="h-5 w-5 text-brand-600 transition group-hover:translate-x-1" />
            </CardContent>
          </Card>
        </Link>
      </section>

      {["instructor", "administrator", "super_admin"].includes(user.role) && (
        <section className="mt-6">
          <Link href="/dashboard/admin" className="group block"><Card className="transition group-hover:border-brand-500"><CardContent className="flex items-center gap-4 p-6"><span className="grid h-12 w-12 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100"><ShieldCheck className="h-6 w-6" /></span><div className="flex-1"><h2 className="text-xl font-black">Console d’administration</h2><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Gérez les utilisateurs, le contenu, les analytics et les audits selon votre rôle.</p></div><ArrowRight className="h-5 w-5 text-brand-600 transition group-hover:translate-x-1" /></CardContent></Card></Link>
        </section>
      )}

      <section id="parcours" className="mt-12 scroll-mt-28">
        <div className="flex items-end justify-between gap-4"><div><p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Votre aventure</p><h2 className="mt-2 text-2xl font-black tracking-tight">8 écoles Data & AI</h2></div><Link href="/dashboard/parcours" className="text-sm font-bold text-brand-600 dark:text-brand-100">Voir le catalogue</Link></div>
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          {pythonPath ? <Link href={`/dashboard/parcours/${pythonPath.slug}`} className="group"><Card className="h-full transition group-hover:border-brand-500"><CardHeader><div className="flex items-start justify-between gap-3"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100"><BookOpen className="h-5 w-5" /></span><Badge className="bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200">Disponible</Badge></div><CardTitle className="pt-3">{pythonPath.title}</CardTitle><CardDescription className="leading-6">{pythonPath.description}</CardDescription></CardHeader><CardContent><div className="mb-2 flex justify-between text-xs font-semibold"><span>{pythonPath.completed_count}/{pythonPath.lesson_count} leçons</span><span>{pythonPercentage}%</span></div><Progress value={pythonPercentage} label="Progression Python Academy" /></CardContent></Card></Link> : <Card><CardHeader><CardTitle>Python Academy</CardTitle><CardDescription>Chargement du parcours…</CardDescription></CardHeader></Card>}
          <Link href="/dashboard/parcours"><Card className="h-full transition hover:border-brand-500"><CardHeader><div className="flex items-start justify-between gap-3"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-200"><BookOpen className="h-5 w-5" /></span><Badge className="bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-200">8 écoles</Badge></div><CardTitle className="pt-3">SQL, Data Science, ML, Deep Learning et plus</CardTitle><CardDescription className="leading-6">Chaque école dispose de son parcours, de ses modules, de ses leçons et de ses quiz.</CardDescription></CardHeader></Card></Link>
          <Link href="/dashboard/projects" className="md:col-span-2"><Card id="projets" className="scroll-mt-28 transition hover:border-brand-500"><CardHeader><div className="flex items-start justify-between gap-3"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100"><Database className="h-5 w-5" /></span><Badge className="bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200">Disponible</Badge></div><CardTitle className="pt-3">Projets pratiques & environnement de code</CardTitle><CardDescription className="leading-6">Exécutez du Python/SQL isolément, réalisez des projets et obtenez vos certificats vérifiables.</CardDescription></CardHeader></Card></Link>
        </div>
      </section>

      <section id="questy" className="mt-12 scroll-mt-28"><Link href="/dashboard/questy" className="group block"><Card className="flex flex-col items-start gap-6 bg-blue-50 p-6 transition group-hover:border-blue-500 dark:bg-blue-950 sm:p-8 lg:flex-row lg:items-center"><span className="grid h-14 w-14 shrink-0 place-items-center rounded-2xl bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-200"><Sparkles className="h-7 w-7" /></span><div className="flex-1"><div className="flex flex-wrap items-center gap-3"><h2 className="text-2xl font-black tracking-tight">Questy AI</h2><Badge className="bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-200">Phase 4</Badge></div><p className="mt-2 max-w-2xl leading-7 text-slate-600 dark:text-slate-300">Discutez avec votre tuteur, demandez des indices et générez des exercices avec Mistral API.</p></div><ArrowRight className="h-6 w-6 text-blue-500 transition group-hover:translate-x-1" /></Card></Link></section>

      <section id="profil" className="mt-12 scroll-mt-28">
        <Link href="/dashboard/profil" className="group block">
          <Card className="transition group-hover:border-brand-500">
            <CardContent className="flex items-center gap-4 p-6">
              <UserAvatar avatar={user.avatar} size={72} />
              <div className="flex-1">
                <CardTitle>Mon profil et mon avatar</CardTitle>
                <CardDescription className="mt-2">{user.username} · {user.email}</CardDescription>
                <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Choisissez un style Drôle, Sérieux ou Rigolo, une couleur et un accessoire.</p>
              </div>
              <ArrowRight className="h-5 w-5 shrink-0 text-brand-600 transition group-hover:translate-x-1" />
            </CardContent>
          </Card>
        </Link>
      </section>
    </AppShell>
  );
}
