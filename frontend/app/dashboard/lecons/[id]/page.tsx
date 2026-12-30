"use client";

import { ArrowLeft, CheckCircle2, Loader2, Sparkles } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { ExerciseCard } from "@/components/exercise-card";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { learningApi } from "@/lib/learning-api";
import type { LessonCompleteResult, LessonDetail } from "@/types";

export default function LessonPage() {
  const params = useParams<{ id: string }>();
  const lessonId = Number(params.id);
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [completion, setCompletion] = useState<LessonCompleteResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [completing, setCompleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token || !Number.isFinite(lessonId)) return;
    const authToken = token;
    let active = true;
    async function loadLesson() {
      try {
        const data = await learningApi.lesson(authToken, lessonId);
        if (active) setLesson(data);
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger cette leçon.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadLesson();
    return () => {
      active = false;
    };
  }, [token, lessonId]);

  async function completeCurrentLesson() {
    if (!token || !lesson || lesson.completed) return;
    setCompleting(true);
    setError(null);
    try {
      const result = await learningApi.completeLesson(token, lesson.id);
      setCompletion(result);
      setLesson({ ...lesson, completed: true });
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de terminer la leçon.");
    } finally {
      setCompleting(false);
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de votre espace…" /></main>;
  }

  return (
    <AppShell user={user}>
      <Link href="/dashboard/parcours" className="inline-flex items-center gap-2 text-sm font-semibold text-brand-600 hover:text-brand-700 dark:text-brand-100">
        <ArrowLeft className="h-4 w-4" /> Retour aux parcours
      </Link>

      {loading ? <PageLoader label="Chargement de la leçon…" /> : error && !lesson ? <PageError message={error} /> : lesson ? (
        <div className="mx-auto mt-6 max-w-4xl">
          <section className="rounded-4xl bg-brand-600 p-6 text-white shadow-soft sm:p-8">
            <div className="flex flex-wrap items-center gap-3">
              <Badge className="bg-white/20 text-white">Python Academy</Badge>
              <Badge className="bg-white/20 text-white">+{lesson.xp_reward} XP à la completion</Badge>
              {lesson.completed && <Badge className="bg-green-400 text-green-950">Terminée</Badge>}
            </div>
            <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">{lesson.title}</h1>
            <p className="mt-3 leading-7 text-brand-100">Lisez la leçon, testez vos connaissances puis marquez-la comme terminée.</p>
          </section>

          <Card className="mt-6">
            <CardHeader>
              <CardTitle>Contenu de la leçon</CardTitle>
              <CardDescription>Des explications courtes et des exemples directement exploitables.</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-5">
              {lesson.content.map((block, index) => {
                if (block.type === "heading") {
                  return <h2 key={index} className="text-2xl font-black tracking-tight">{block.text}</h2>;
                }
                if (block.type === "code") {
                  return (
                    <div key={index} className="overflow-hidden rounded-2xl bg-slate-950 text-slate-100">
                      <div className="border-b border-slate-800 px-4 py-2 text-xs font-bold uppercase tracking-wider text-slate-400">
                        {block.language ?? "code"}
                      </div>
                      <pre className="overflow-x-auto p-5 text-sm leading-7"><code>{block.text}</code></pre>
                    </div>
                  );
                }
                return <p key={index} className="leading-7 text-slate-600 dark:text-slate-300">{block.text}</p>;
              })}
            </CardContent>
          </Card>

          <section className="mt-10">
            <div className="flex items-end justify-between gap-4">
              <div>
                <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">À vous de jouer</p>
                <h2 className="mt-2 text-2xl font-black tracking-tight">Exercices interactifs</h2>
              </div>
              <Badge>{lesson.exercises.length} exercices</Badge>
            </div>
            <div className="mt-5 flex flex-col gap-5">
              {lesson.exercises.map((exercise) => (
                <ExerciseCard key={exercise.id} exercise={exercise} token={token} />
              ))}
            </div>
          </section>

          <Card className="mt-8 border-brand-200 bg-brand-50 dark:border-brand-900 dark:bg-slate-900">
            <CardContent className="flex flex-col items-start justify-between gap-5 p-6 sm:flex-row sm:items-center">
              <div className="flex items-start gap-3">
                <Sparkles className="mt-1 h-6 w-6 shrink-0 text-brand-600" />
                <div>
                  <h2 className="text-lg font-black">{lesson.completed ? "Leçon validée" : "Terminer la leçon"}</h2>
                  <p className="mt-1 text-sm leading-6 text-slate-500 dark:text-slate-400">
                    {completion?.xp_awarded ? `+${completion.xp_awarded} XP ajoutés à votre total.` : "Votre progression sera sauvegardée sur votre compte."}
                  </p>
                </div>
              </div>
              <Button onClick={completeCurrentLesson} disabled={lesson.completed || completing} className="shrink-0">
                {completing ? <Loader2 className="h-4 w-4 animate-spin" /> : <CheckCircle2 className="h-4 w-4" />}
                {lesson.completed ? "Leçon terminée" : "Marquer comme terminée"}
              </Button>
            </CardContent>
          </Card>
          {error && <div className="mt-4"><PageError message={error} /></div>}
        </div>
      ) : null}
    </AppShell>
  );
}
