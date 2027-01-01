"use client";

import { ArrowLeft, CheckCircle2, Sparkles } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { ExerciseCard } from "@/components/exercise-card";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { learningApi } from "@/lib/learning-api";
import { translate } from "@/lib/i18n";
import type { LessonCompleteResult, LessonDetail } from "@/types";

export default function LessonPage() {
  const params = useParams<{ id: string }>();
  const lessonId = Number(params.id);
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const language = user?.language;
  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [completion, setCompletion] = useState<LessonCompleteResult | null>(null);
  const [loading, setLoading] = useState(true);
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
  }, [token, lessonId, language]);

  function handleLessonCompleted(result: LessonCompleteResult) {
    setCompletion(result);
    setLesson((current) => (current ? { ...current, completed: true } : current));
    setError(null);
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label={translate(language, "loadingLesson")} /></main>;
  }

  return (
    <AppShell user={user}>
      <Link href="/dashboard/parcours" className="inline-flex items-center gap-2 text-sm font-semibold text-brand-600 hover:text-brand-700 dark:text-brand-100">
        <ArrowLeft className="h-4 w-4" /> {translate(language, "backToPaths")}
      </Link>

      {loading ? <PageLoader label={translate(language, "loadingLesson")} /> : error && !lesson ? <PageError message={error} /> : lesson ? (
        <div className="mx-auto mt-6 max-w-4xl">
          <section className="rounded-4xl bg-brand-600 p-4 text-white shadow-soft sm:p-8">
            <div className="flex flex-wrap items-center gap-3">
              <Badge className="bg-white/20 text-white">Python Academy</Badge>
              <Badge className="bg-white/20 text-white">+{lesson.xp_reward} XP à la completion</Badge>
              {lesson.completed && <Badge className="bg-green-400 text-green-950">{translate(language, "completed")}</Badge>}
            </div>
            <h1 className="mt-4 break-words text-2xl font-black tracking-tight sm:text-4xl">{lesson.title}</h1>
            <p className="mt-3 leading-7 text-brand-100">Lisez la leçon puis réussissez tous les exercices pour la valider automatiquement. En cas d’erreur, corrigez votre réponse et réessayez.</p>
          </section>

          <Card className="mt-6">
            <CardHeader>
              <CardTitle>{translate(language, "lessonContent")}</CardTitle>
              <CardDescription>{translate(language, "lessonContentDescription")}</CardDescription>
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
                      <pre className="max-w-full overflow-x-auto p-4 text-xs leading-6 sm:p-5 sm:text-sm sm:leading-7"><code>{block.text}</code></pre>
                    </div>
                  );
                }
                return <p key={index} className="leading-7 text-slate-600 dark:text-slate-300">{block.text}</p>;
              })}
            </CardContent>
          </Card>

          <section className="mt-10">
            <div className="flex flex-col items-start gap-3 sm:flex-row sm:items-end sm:justify-between sm:gap-4">
              <div>
                <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">À vous de jouer</p>
                <h2 className="mt-2 text-2xl font-black tracking-tight">{translate(language, "interactiveExercises")}</h2>
              </div>
              <Badge>{lesson.exercises.length} exercices</Badge>
            </div>
            <div className="mt-5 flex flex-col gap-5">
              {lesson.exercises.map((exercise) => (
                <ExerciseCard key={exercise.id} exercise={exercise} token={token} onLessonCompleted={handleLessonCompleted} />
              ))}
            </div>
          </section>

          <Card className="mt-8 border-brand-200 bg-brand-50 dark:border-brand-900 dark:bg-slate-900">
            <CardContent className="flex items-start gap-3 p-4 sm:p-6">
              {lesson.completed ? (
                <CheckCircle2 className="mt-1 h-6 w-6 shrink-0 text-green-600" />
              ) : (
                <Sparkles className="mt-1 h-6 w-6 shrink-0 text-brand-600" />
              )}
              <div>
                <h2 className="text-lg font-black">{lesson.completed ? "Leçon validée" : "Validation après les exercices"}</h2>
                <p className="mt-1 text-sm leading-6 text-slate-500 dark:text-slate-400">
                  {completion?.xp_awarded
                    ? `+${completion.xp_awarded} XP ajoutés à votre total.`
                    : lesson.completed
                      ? "Votre progression est sauvegardée sur votre compte."
                      : "Réussissez tous les exercices pour valider la leçon. Une mauvaise réponse peut être retravaillée."}
                </p>
              </div>
            </CardContent>
          </Card>
          {error && <div className="mt-4"><PageError message={error} /></div>}
        </div>
      ) : null}
    </AppShell>
  );
}
