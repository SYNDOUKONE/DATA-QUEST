"use client";

import { ArrowRight, BookOpen, CheckCircle2, Map } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { learningApi } from "@/lib/learning-api";
import { translate } from "@/lib/i18n";
import type { SchoolWithPaths } from "@/types";

export default function PathsPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const language = user?.language;
  const [schools, setSchools] = useState<SchoolWithPaths[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadSchools() {
      try {
        const data = await learningApi.schools(authToken);
        if (active) setSchools(data);
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les parcours.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadSchools();
    return () => {
      active = false;
    };
  }, [token, language]);

  if (authLoading || !user) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label={translate(language, "loadingPaths")} /></main>;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <Badge>Phase 2 · Learning Engine</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">{translate(language, "chooseSchool")}</h1>
          <p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">
            {translate(language, "chooseSchoolDescription")}
          </p>
        </div>
        <Map className="hidden h-10 w-10 text-brand-600 sm:block" />
      </section>

      <div className="mt-8">
        {loading ? <PageLoader label={translate(language, "loadingPaths")} /> : error ? <PageError message={error} /> : (
          <div className="grid gap-5 lg:grid-cols-2">
            {schools.map((school) => (
              <Card key={school.id} className="overflow-hidden">
                <CardHeader className="bg-brand-50 dark:bg-slate-800">
                  <div className="flex items-center gap-3">
                    <span className="grid h-12 w-12 place-items-center rounded-2xl bg-brand-600 text-white">
                      <BookOpen className="h-6 w-6" />
                    </span>
                    <div>
                      <CardTitle>{school.name}</CardTitle>
                      <CardDescription>{school.learning_paths.length} parcours disponible</CardDescription>
                    </div>
                  </div>
                  <CardDescription className="pt-3 leading-6">{school.description}</CardDescription>
                </CardHeader>
                <CardContent className="flex flex-col gap-4 pt-6">
                  {school.learning_paths.map((path) => {
                    const percentage = path.lesson_count ? Math.round((path.completed_count / path.lesson_count) * 100) : 0;
                    return (
                      <Link
                        key={path.id}
                        href={`/dashboard/parcours/${path.slug}`}
                        className="group rounded-3xl border border-slate-200 p-5 transition hover:border-brand-500 hover:shadow-soft dark:border-slate-700"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <Badge className="bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-200">{path.level}</Badge>
                            <h2 className="mt-3 text-xl font-black group-hover:text-brand-600">{path.title}</h2>
                          </div>
                          <ArrowRight className="h-5 w-5 shrink-0 text-brand-600 transition group-hover:translate-x-1" />
                        </div>
                        <p className="mt-2 text-sm leading-6 text-slate-500 dark:text-slate-400">{path.description}</p>
                        <p className="mt-2 text-xs font-semibold text-brand-600 dark:text-brand-100">{path.lesson_count} modules avec leçon et quiz</p>
                        <div className="mt-5">
                          <div className="mb-2 flex items-center justify-between text-xs font-semibold">
                            <span>{path.completed_count}/{path.lesson_count} leçons terminées</span>
                            <span>{percentage}%</span>
                          </div>
                          <Progress value={percentage} label={`Progression dans ${path.title}`} />
                        </div>
                        {path.completed_count > 0 && (
                          <p className="mt-3 flex items-center gap-2 text-xs font-semibold text-green-600">
                            <CheckCircle2 className="h-4 w-4" /> Votre progression est sauvegardée
                          </p>
                        )}
                      </Link>
                    );
                  })}
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
