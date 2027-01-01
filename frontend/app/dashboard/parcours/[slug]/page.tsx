"use client";

import { ArrowLeft, CheckCircle2, Circle, Lock, Play } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { learningApi } from "@/lib/learning-api";
import { translate } from "@/lib/i18n";
import type { LearningPathDetail } from "@/types";

export default function PathDetailPage() {
  const params = useParams<{ slug: string }>();
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const language = user?.language;
  const [path, setPath] = useState<LearningPathDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadPath() {
      try {
        const data = await learningApi.path(authToken, params.slug);
        if (active) setPath(data);
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger ce parcours.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadPath();
    return () => {
      active = false;
    };
  }, [token, params.slug, language]);

  if (authLoading || !user) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label={translate(language, "loadingPath")} /></main>;
  }

  const percentage = path?.lesson_count ? Math.round((path.completed_count / path.lesson_count) * 100) : 0;

  return (
    <AppShell user={user}>
      <Link href="/dashboard/parcours" className="inline-flex items-center gap-2 text-sm font-semibold text-brand-600 hover:text-brand-700 dark:text-brand-100">
        <ArrowLeft className="h-4 w-4" /> {translate(language, "backToPaths")}
      </Link>
      {loading ? <PageLoader label={translate(language, "loadingPath")} /> : error ? <PageError message={error} /> : path ? (
        <>
          <section className="mt-6 rounded-4xl bg-brand-600 p-4 text-white shadow-soft sm:p-8">
            <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
              <div>
                <Badge className="bg-white/20 text-white">{path.school_name} · {path.level}</Badge>
                <h1 className="mt-4 break-words text-2xl font-black tracking-tight sm:text-4xl">{path.title}</h1>
                <p className="mt-3 max-w-2xl leading-7 text-brand-100">{path.description}</p>
              </div>
              <div className="w-full max-w-xs rounded-3xl bg-white/10 p-5">
                <div className="flex items-center justify-between text-sm font-bold">
                  <span>{path.completed_count}/{path.lesson_count} leçons</span>
                  <span>{percentage}%</span>
                </div>
                <Progress value={percentage} label="Progression du parcours" className="mt-3 bg-white/20" />
              </div>
            </div>
          </section>

          <div className="mt-8 flex flex-col gap-6">
            {path.courses.map((course) => (
              <Card key={course.id}>
                <CardHeader>
                  <Badge className="w-fit">Cours</Badge>
                  <CardTitle className="pt-2 text-2xl">{course.title}</CardTitle>
                  <CardDescription className="leading-6">{course.description}</CardDescription>
                </CardHeader>
                <CardContent className="flex flex-col gap-6">
                  {course.modules.map((module) => (
                    <section key={module.id} className="rounded-3xl bg-slate-50 p-4 dark:bg-slate-800/60 sm:p-5">
                      <div className="flex items-start gap-3">
                        <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-brand-100 font-black text-brand-700 dark:bg-brand-900 dark:text-brand-100">
                          {module.position}
                        </span>
                        <div className="min-w-0">
                          <h2 className="text-lg font-black">{module.title}</h2>
                          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{module.description}</p>
                        </div>
                      </div>
                      <div className="mt-5 grid gap-3">
                        {module.lessons.map((lesson) => {
                          const unlocked = lesson.is_unlocked !== false;
                          const content = (
                            <>
                              {!unlocked ? (
                                <Lock className="h-6 w-6 shrink-0 text-slate-400" />
                              ) : lesson.completed ? (
                                <CheckCircle2 className="h-6 w-6 shrink-0 text-green-500" />
                              ) : (
                                <Circle className="h-6 w-6 shrink-0 text-slate-300" />
                              )}
                              <div className="min-w-0 flex-1">
                                <p className={`font-bold ${unlocked ? "group-hover:text-brand-600" : ""}`}>{lesson.title}</p>
                                <p className="mt-1 text-xs leading-5 text-slate-500 dark:text-slate-400">
                                  {!unlocked
                                    ? language === "en"
                                      ? "Complete the previous lesson to unlock this lesson."
                                      : "Terminez la leçon précédente pour débloquer cette leçon."
                                    : `Leçon ${lesson.position} · +${lesson.xp_reward} XP`}
                                </p>
                              </div>
                              <span className={`flex w-full items-center justify-between gap-2 text-sm font-bold sm:w-auto sm:justify-end ${unlocked ? "text-brand-600 dark:text-brand-100" : "text-slate-500"}`}>
                                <span>
                                  {!unlocked
                                    ? language === "en" ? "Locked" : "Verrouillée"
                                    : lesson.completed ? translate(language, "review") : translate(language, "start")}
                                </span>
                                {unlocked && <Play className="h-4 w-4" />}
                              </span>
                            </>
                          );
                          const className = `group flex flex-col items-start gap-3 rounded-2xl border border-slate-200 bg-white p-4 transition dark:border-slate-700 dark:bg-slate-900 sm:flex-row sm:items-center sm:gap-4 ${unlocked ? "hover:border-brand-500" : "cursor-not-allowed opacity-70"}`;
                          return unlocked ? (
                            <Link key={lesson.id} href={`/dashboard/lecons/${lesson.id}`} className={className}>
                              {content}
                            </Link>
                          ) : (
                            <div key={lesson.id} aria-disabled="true" className={className}>
                              {content}
                            </div>
                          );
                        })}
                      </div>
                    </section>
                  ))}
                </CardContent>
              </Card>
            ))}
          </div>
        </>
      ) : null}
    </AppShell>
  );
}
