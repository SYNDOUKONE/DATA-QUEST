import { ArrowRight, Code2, Database, Sparkles, Trophy } from "lucide-react";
import Link from "next/link";

import { Logo } from "@/components/logo";
import { QuestyMascot } from "@/components/questy-mascot";
import { ThemeToggle } from "@/components/theme-toggle";
import { badgeStyles } from "@/components/ui/badge";
import { buttonStyles } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const features = [
  {
    icon: Code2,
    title: "Apprendre en pratiquant",
    description: "Des leçons courtes, des exercices interactifs et une progression qui donne envie de revenir.",
    color: "bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100",
  },
  {
    icon: Database,
    title: "Huit écoles Data & AI",
    description: "Python, SQL, Data Science, Machine Learning, Deep Learning, Big Data, Generative AI et MLOps.",
    color: "bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-200",
  },
  {
    icon: Trophy,
    title: "Progresser comme un jeu",
    description: "XP, niveaux, streaks et badges pour transformer chaque compétence en une récompense.",
    color: "bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200",
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen overflow-hidden bg-white text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <header className="mx-auto flex h-24 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link href="/" aria-label="DATA QUEST — Accueil">
          <Logo />
        </Link>
        <div className="flex items-center gap-2">
          <ThemeToggle />
          <Link href="/login" className={buttonStyles({ variant: "ghost", size: "sm" })}>
            Connexion
          </Link>
          <Link href="/register" className={buttonStyles({ size: "sm" })}>
            Commencer
          </Link>
        </div>
      </header>

      <section className="mx-auto grid max-w-7xl items-center gap-12 px-4 pb-20 pt-10 sm:px-6 lg:grid-cols-2 lg:px-8 lg:pb-28 lg:pt-20">
        <div>
          <span className={badgeStyles()}>Phase 1 · Les fondations sont là</span>
          <h1 className="mt-6 max-w-2xl text-5xl font-black leading-[1.05] tracking-tight sm:text-6xl lg:text-7xl">
            Learn Data.
            <span className="block text-brand-600 dark:text-brand-100">Build Intelligence.</span>
            <span className="block">Level Up.</span>
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-8 text-slate-500 dark:text-slate-400">
            DATA QUEST est l’académie interactive où l’on apprend la Data en jouant, où l’on pratique et où l’on progresse jusqu’à construire de vrais projets.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row">
            <Link href="/register" className={buttonStyles({ size: "lg" })}>
              Créer mon compte gratuit
              <ArrowRight className="h-5 w-5" />
            </Link>
            <Link href="/login" className={buttonStyles({ variant: "outline", size: "lg" })}>
              J’ai déjà un compte
            </Link>
          </div>
          <p className="mt-5 text-sm text-slate-400 dark:text-slate-500">Français au lancement · Architecture prête pour l’anglais · Freemium</p>
        </div>
        <div className="relative mx-auto w-full max-w-lg">
          <div className="absolute inset-8 rounded-full bg-brand-100 blur-3xl dark:bg-brand-900" />
          <QuestyMascot className="relative drop-shadow-2xl" />
          <Card className="absolute -bottom-4 left-0 right-0 mx-4 flex items-center gap-4 p-4 sm:mx-10">
            <span className="grid h-11 w-11 shrink-0 place-items-center rounded-2xl bg-green-100 text-green-600 dark:bg-green-950">
              <Sparkles className="h-5 w-5" />
            </span>
            <div>
              <p className="text-sm font-bold">QUESTY, votre copilote</p>
              <p className="text-xs text-slate-500 dark:text-slate-400">Un robot explorateur original pour vous guider.</p>
            </div>
          </Card>
        </div>
      </section>

      <section className="border-y border-slate-100 bg-slate-50 px-4 py-20 dark:border-slate-800 dark:bg-slate-900 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <div className="max-w-2xl">
            <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Une académie, pas une simple application</p>
            <h2 className="mt-3 text-3xl font-black tracking-tight sm:text-4xl">De la première ligne de code au projet professionnel.</h2>
          </div>
          <div className="mt-10 grid gap-5 md:grid-cols-3">
            {features.map(({ icon: Icon, title, description, color }) => (
              <Card key={title}>
                <CardHeader>
                  <span className={`grid h-12 w-12 place-items-center rounded-2xl ${color}`}>
                    <Icon className="h-6 w-6" />
                  </span>
                  <CardTitle className="pt-3">{title}</CardTitle>
                  <CardDescription className="leading-6">{description}</CardDescription>
                </CardHeader>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:px-8">
        <Card className="overflow-hidden bg-brand-600 text-white dark:bg-brand-700">
          <CardContent className="flex flex-col items-start justify-between gap-6 p-8 sm:p-12 lg:flex-row lg:items-center">
            <div>
              <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-100">Prêt à entrer dans la Quest ?</p>
              <h2 className="mt-3 text-3xl font-black tracking-tight">Votre première école vous attend : Python Academy.</h2>
            </div>
            <Link href="/register" className={buttonStyles({ variant: "secondary", size: "lg", className: "shrink-0 bg-white text-brand-700 hover:bg-brand-50" })}>
              Rejoindre DATA QUEST
              <ArrowRight className="h-5 w-5" />
            </Link>
          </CardContent>
        </Card>
      </section>
      <footer className="border-t border-slate-100 px-4 py-8 text-center text-sm text-slate-400 dark:border-slate-800 dark:text-slate-500">
        DATA QUEST · Data · Science · Artificial Intelligence
      </footer>
    </main>
  );
}
