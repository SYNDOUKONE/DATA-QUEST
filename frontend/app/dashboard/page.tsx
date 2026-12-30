"use client";

import { ArrowRight, BookOpen, Database, LockKeyhole, Sparkles, Trophy } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { QuestyMascot } from "@/components/questy-mascot";
import { Badge } from "@/components/ui/badge";
import { buttonStyles } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { learningApi } from "@/lib/learning-api";
import type { ProgressSummary, SchoolWithPaths } from "@/types";

const pendingSections = [
  {
    id: "classement",
    icon: Trophy,
    title: "Classement & récompenses",
    description: "Streaks, gems, badges et leaderboards seront activés dans la Phase 3.",
    phase: "Phase 3",
  },
  {
    id: "projets",
    icon: Database,
    title: "Projets pratiques",
    description: "Les projets professionnels et leur évaluation arriveront dans la Phase 7.",
    phase: "Phase 7",
  },
];

export default function DashboardPage() {
  const { user, token, loading } = useAuth();
  const router = useRouter();
  const [progress, setProgress] = useState<ProgressSummary | null>(null);
  const [schools, setSchools] = useState<SchoolWithPaths[]>([]);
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
        const [progressData, schoolsData] = await Promise.all([
          learningApi.progress(authToken),
          learningApi.schools(authToken),
        ]);
        if (active) {
          setProgress(progressData);
          setSchools(schoolsData);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger votre progression.");
      }
    }
    void loadDashboard();
    return () => {
      active = false;
    };
  }, [token]);

  if (loading) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de votre espace…" /></main>;
  }
  if (!user) return null;

  const pythonPath = schools
    .flatMap((school) => school.learning_paths)
    .find((path) => path.slug === "python-fondamentaux");
  const pythonPercentage = pythonPath?.lesson_count
    ? Math.round((pythonPath.completed_count / pythonPath.lesson_count) * 100)
    : 0;

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-6 overflow-hidden rounded-4xl bg-brand-600 p-6 text-white shadow-soft sm:p-8 lg:flex-row lg:items-center">
        <div>
          <Badge className="bg-white/20 text-white">Phase 2 · Learning Engine</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Bonjour, {user.username} !</h1>
          <p className="mt-3 max-w-xl leading-7 text-brand-100">
            Votre parcours Python est ouvert. Apprenez, répondez aux exercices et sauvegardez votre progression.
          </p>
          <Link href="/dashboard/parcours" className={buttonStyles({ variant: "secondary", className: "mt-6 bg-white text-brand-700 hover:bg-brand-50" })}>
            Continuer Python Academy <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        <QuestyMascot className="mx-auto w-40 shrink-0 drop-shadow-xl lg:w-48" />
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}

      <section className="mt-6 grid gap-4 sm:grid-cols-3" aria-label="Progression">
        <Card>
          <CardHeader className="pb-3">
            <CardDescription>Points d’expérience</CardDescription>
            <CardTitle className="text-3xl">{progress ? `${progress.total_xp} XP` : "—"}</CardTitle>
          </CardHeader>
          <CardContent>
            <Progress value={progress?.completion_rate ?? 0} label="Progression globale" />
            <p className="mt-3 text-xs text-slate-400">Les récompenses sont calculées côté serveur.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardDescription>Leçons terminées</CardDescription>
            <CardTitle className="text-3xl">{progress ? `${progress.completed_lessons}/${progress.total_lessons}` : "—"}</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm leading-6 text-slate-500 dark:text-slate-400">
              {progress ? `${progress.completion_rate}% du Learning Engine est terminé.` : "Chargement de votre progression…"}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardDescription>Série quotidienne</CardDescription>
            <CardTitle className="text-3xl">0 jour</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm leading-6 text-slate-500 dark:text-slate-400">Les streaks seront activés avec la gamification complète en Phase 3.</p>
          </CardContent>
        </Card>
      </section>

      <section id="parcours" className="mt-12 scroll-mt-28">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Votre aventure</p>
            <h2 className="mt-2 text-2xl font-black tracking-tight">Python Academy</h2>
          </div>
          <Link href="/dashboard/parcours" className="text-sm font-bold text-brand-600 hover:text-brand-700 dark:text-brand-100">Voir toutes les écoles</Link>
        </div>
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          {pythonPath ? (
            <Link href={`/dashboard/parcours/${pythonPath.slug}`} className="group">
              <Card className="h-full transition group-hover:border-brand-500">
                <CardHeader>
                  <div className="flex items-start justify-between gap-3">
                    <span className="grid h-11 w-11 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100">
                      <BookOpen className="h-5 w-5" />
                    </span>
                    <Badge className="bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200">Disponible</Badge>
                  </div>
                  <CardTitle className="pt-3">{pythonPath.title}</CardTitle>
                  <CardDescription className="leading-6">{pythonPath.description}</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="mb-2 flex justify-between text-xs font-semibold">
                    <span>{pythonPath.completed_count}/{pythonPath.lesson_count} leçons</span>
                    <span>{pythonPercentage}%</span>
                  </div>
                  <Progress value={pythonPercentage} label="Progression Python Academy" />
                </CardContent>
              </Card>
            </Link>
          ) : (
            <Card>
              <CardHeader>
                <CardTitle>Python Academy</CardTitle>
                <CardDescription>Chargement du parcours…</CardDescription>
              </CardHeader>
            </Card>
          )}
          {pendingSections.map(({ id, icon: Icon, title, description, phase }) => (
            <Card key={id} id={id} className="scroll-mt-28">
              <CardHeader>
                <div className="flex items-start justify-between gap-3">
                  <span className="grid h-11 w-11 place-items-center rounded-2xl bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                    <Icon className="h-5 w-5" />
                  </span>
                  <Badge className="bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300">{phase}</Badge>
                </div>
                <CardTitle className="pt-3">{title}</CardTitle>
                <CardDescription className="leading-6">{description}</CardDescription>
              </CardHeader>
            </Card>
          ))}
        </div>
      </section>

      <section id="questy" className="mt-12 scroll-mt-28">
        <Card className="flex flex-col items-start gap-6 bg-blue-50 p-6 dark:bg-blue-950 sm:p-8 lg:flex-row lg:items-center">
          <span className="grid h-14 w-14 shrink-0 place-items-center rounded-2xl bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-200">
            <Sparkles className="h-7 w-7" />
          </span>
          <div className="flex-1">
            <div className="flex flex-wrap items-center gap-3">
              <h2 className="text-2xl font-black tracking-tight">Questy AI</h2>
              <Badge className="bg-blue-100 text-blue-700 dark:bg-blue-900 dark:text-blue-200">Phase 4</Badge>
            </div>
            <p className="mt-2 max-w-2xl leading-7 text-slate-600 dark:text-slate-300">
              Votre assistant pédagogique expliquera les notions, corrigera du code et générera des exercices avec le provider Mistral API.
            </p>
          </div>
          <LockKeyhole className="h-6 w-6 text-blue-400" aria-label="Fonctionnalité à venir" />
        </Card>
      </section>

      <section id="profil" className="mt-12 scroll-mt-28">
        <Card>
          <CardHeader>
            <CardTitle>Informations du compte</CardTitle>
            <CardDescription>Ces informations proviennent de l’API d’authentification.</CardDescription>
          </CardHeader>
          <CardContent>
            <dl className="grid gap-4 text-sm sm:grid-cols-2">
              <div>
                <dt className="font-semibold text-slate-500 dark:text-slate-400">Nom d’utilisateur</dt>
                <dd className="mt-1 font-bold">{user.username}</dd>
              </div>
              <div>
                <dt className="font-semibold text-slate-500 dark:text-slate-400">E-mail</dt>
                <dd className="mt-1 break-all font-bold">{user.email}</dd>
              </div>
            </dl>
          </CardContent>
        </Card>
      </section>
    </AppShell>
  );
}
