"use client";

import { BookOpen, Code2, Database, Loader2, LockKeyhole, Sparkles, Trophy } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { QuestyMascot } from "@/components/questy-mascot";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";

const pendingSections = [
  {
    id: "ecoles",
    icon: BookOpen,
    title: "Parcours & écoles",
    description: "Python Academy et SQL Academy seront disponibles dans la Phase 2.",
    phase: "Phase 2",
  },
  {
    id: "pratique",
    icon: Code2,
    title: "Exercices interactifs",
    description: "Les quiz, exercices Python et corrections arriveront avec le Learning Engine.",
    phase: "Phase 2",
  },
  {
    id: "classement",
    icon: Trophy,
    title: "Classement & récompenses",
    description: "XP, streaks, badges et leaderboards seront activés dans la Phase 3.",
    phase: "Phase 3",
  },
  {
    id: "projets",
    icon: Database,
    title: "Projets pratiques",
    description: "Les projets professionnels et leur évaluation arriveront plus tard.",
    phase: "Phase 7",
  },
];

export default function DashboardPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [loading, user, router]);

  if (loading) {
    return (
      <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950">
        <div className="flex items-center gap-3 text-sm font-semibold text-brand-600 dark:text-brand-100">
          <Loader2 className="h-5 w-5 animate-spin" />
          Chargement de votre espace…
        </div>
      </main>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-6 overflow-hidden rounded-4xl bg-brand-600 p-6 text-white shadow-soft sm:p-8 lg:flex-row lg:items-center">
        <div>
          <Badge className="bg-white/20 text-white">Espace apprenant</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Bonjour, {user.username} !</h1>
          <p className="mt-3 max-w-xl leading-7 text-brand-100">
            Votre compte DATA QUEST est actif. La Phase 1 pose les fondations ; les premières leçons Python arrivent prochainement.
          </p>
        </div>
        <QuestyMascot className="mx-auto w-40 shrink-0 drop-shadow-xl lg:w-48" />
      </section>

      <section className="mt-6 grid gap-4 sm:grid-cols-3" aria-label="Progression">
        <Card>
          <CardHeader className="pb-3">
            <CardDescription>Points d’expérience</CardDescription>
            <CardTitle className="text-3xl">0 XP</CardTitle>
          </CardHeader>
          <CardContent>
            <Progress value={0} label="Progression XP, disponible en Phase 3" />
            <p className="mt-3 text-xs text-slate-400">Gamification · Phase 3</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardDescription>Série quotidienne</CardDescription>
            <CardTitle className="text-3xl">0 jour</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm leading-6 text-slate-500 dark:text-slate-400">Les streaks seront calculés avec votre fuseau horaire local.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-3">
            <CardDescription>Profil</CardDescription>
            <CardTitle className="break-all text-lg">{user.email}</CardTitle>
          </CardHeader>
          <CardContent>
            <Badge className="bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200">Compte actif</Badge>
          </CardContent>
        </Card>
      </section>

      <section id="parcours" className="mt-12 scroll-mt-28">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Votre aventure</p>
            <h2 className="mt-2 text-2xl font-black tracking-tight">Les prochaines étapes</h2>
          </div>
          <Badge>Feuille de route</Badge>
        </div>
        <div className="mt-5 grid gap-4 md:grid-cols-2">
          {pendingSections.map(({ id, icon: Icon, title, description, phase }) => (
            <Card key={id} id={id} className="scroll-mt-28">
              <CardHeader>
                <div className="flex items-start justify-between gap-3">
                  <span className="grid h-11 w-11 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100">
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
              Votre assistant pédagogique expliquera les notions, corrigera du code et générera des exercices avec le provider Mistral API. Aucune réponse de quiz ne sera donnée automatiquement.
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
