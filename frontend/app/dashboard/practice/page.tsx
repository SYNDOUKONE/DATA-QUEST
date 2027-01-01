"use client";

import { Code2, Loader2, Play, Trophy } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button, buttonStyles } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { executeInBrowser } from "@/lib/browser-executor";
import { practiceApi } from "@/lib/practice-api";
import type { AssessmentAttemptResult, AssessmentRead, CodeExecutionStatus, ExecutionResult } from "@/types";

export default function PracticePage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [language, setLanguage] = useState<"python" | "sql">("python");
  const [code, setCode] = useState("print('Bonjour DATA QUEST')");
  const [execution, setExecution] = useState<ExecutionResult | null>(null);
  const [executionStatus, setExecutionStatus] = useState<CodeExecutionStatus | null>(null);
  const [executing, setExecuting] = useState(false);
  const [assessments, setAssessments] = useState<AssessmentRead[]>([]);
  const [answers, setAnswers] = useState<Record<string, Record<string, string>>>({});
  const [results, setResults] = useState<Record<string, AssessmentAttemptResult>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadAssessments() {
      try {
        const data = await practiceApi.assessments(authToken);
        if (active) setAssessments(data);
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les évaluations.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadAssessments();
    return () => {
      active = false;
    };
  }, [token]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadExecutionStatus() {
      try {
        const status = await practiceApi.status(authToken);
        if (active) setExecutionStatus(status);
      } catch {
        if (active) setExecutionStatus(null);
      }
    }
    void loadExecutionStatus();
    return () => {
      active = false;
    };
  }, [token]);

  async function runCode(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    setExecuting(true);
    setError(null);
    try {
      const useServerDocker = executionStatus?.enabled && executionStatus.docker_required;
      if (useServerDocker) {
        try {
          setExecution(await practiceApi.execute(token, language, code));
          return;
        } catch {
          // Repli automatique sur le moteur WebAssembly dans le navigateur
        }
      }
      setExecution(await executeInBrowser(language, code));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Exécution indisponible.");
    } finally {
      setExecuting(false);
    }
  }

  async function submitAssessment(assessment: AssessmentRead) {
    if (!token) return;
    setError(null);
    try {
      const result = await practiceApi.attemptAssessment(token, assessment.id, answers[assessment.id] ?? {});
      setResults((current) => ({ ...current, [assessment.id]: result }));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de corriger l’évaluation.");
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de la pratique…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div><Badge>Phase 7 · Pratique</Badge><h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Pratiquez en conditions réelles</h1><p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Exécutez du Python ou SQL dans un conteneur isolé et validez vos évaluations.</p></div>
        <div className="flex gap-2"><Link href="/dashboard/projects" className={buttonStyles({ variant: "outline", size: "sm" })}>Projets</Link><Link href="/dashboard/certificates" className={buttonStyles({ size: "sm" })}>Certificats</Link></div>
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}

      <Card className="mt-6">
        <CardHeader><CardTitle className="flex items-center gap-2"><Code2 className="h-5 w-5 text-brand-600" />Environnement de code isolé</CardTitle><CardDescription>Python et SQL s’exécutent dans un environnement isolé ({executionStatus?.enabled && executionStatus.docker_required ? "conteneur Docker" : "WebAssembly dans le navigateur via Pyodide · premier lancement ~3 s"}).</CardDescription></CardHeader>
        <CardContent>
          <form onSubmit={runCode} className="flex flex-col gap-4">
            <div className="flex gap-2"><Button type="button" variant={language === "python" ? "primary" : "outline"} size="sm" onClick={() => setLanguage("python")}>Python</Button><Button type="button" variant={language === "sql" ? "primary" : "outline"} size="sm" onClick={() => setLanguage("sql")}>SQL</Button></div>
            <textarea value={code} onChange={(event) => setCode(event.target.value)} rows={10} className="w-full rounded-2xl border border-slate-300 bg-slate-950 p-4 font-mono text-base text-slate-100 outline-none focus:border-brand-500 dark:border-slate-700 sm:text-sm" aria-label="Code à exécuter" required />
            <Button type="submit" disabled={executing || !code.trim()} className="w-fit">{executing ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}{executing ? "Exécution…" : "Exécuter"}</Button>
          </form>
          {execution && <div className="mt-5 grid gap-3 md:grid-cols-2"><div className="rounded-2xl bg-slate-950 p-4 text-sm text-slate-100"><p className="mb-2 font-bold text-green-400">stdout</p><pre className="whitespace-pre-wrap">{execution.stdout || "—"}</pre></div><div className="rounded-2xl bg-red-950 p-4 text-sm text-red-100"><p className="mb-2 font-bold">stderr · exit {execution.exit_code} · {execution.duration_ms} ms</p><pre className="whitespace-pre-wrap">{execution.stderr || "—"}</pre></div></div>}
        </CardContent>
      </Card>

      <section className="mt-10">
        <div><p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Évaluations</p><h2 className="mt-2 text-2xl font-black">Testez vos compétences</h2></div>
        {loading ? <PageLoader label="Chargement des évaluations…" /> : <div className="mt-5 flex flex-col gap-5">{assessments.map((assessment) => <Card key={assessment.id}><CardHeader><div className="flex items-center justify-between gap-3"><CardTitle>{assessment.title}</CardTitle><Badge>Réussite : {assessment.passing_score}%</Badge></div><CardDescription>{assessment.description}</CardDescription></CardHeader><CardContent className="flex flex-col gap-5">{assessment.questions.map((question) => <div key={question.id} className="rounded-2xl bg-slate-50 p-4 dark:bg-slate-800"><p className="font-bold">{question.prompt}</p>{question.options ? <select value={answers[assessment.id]?.[question.id] ?? ""} onChange={(event) => setAnswers((current) => ({ ...current, [assessment.id]: { ...(current[assessment.id] ?? {}), [question.id]: event.target.value } }))} className="mt-3 h-11 w-full rounded-xl border border-slate-300 bg-white px-3 text-sm dark:border-slate-700 dark:bg-slate-950"><option value="">Choisir une réponse</option>{question.options.map((option) => <option key={option} value={option}>{option}</option>)}</select> : <Input className="mt-3" value={answers[assessment.id]?.[question.id] ?? ""} onChange={(event) => setAnswers((current) => ({ ...current, [assessment.id]: { ...(current[assessment.id] ?? {}), [question.id]: event.target.value } }))} placeholder="Votre réponse" />}</div>)}<Button onClick={() => submitAssessment(assessment)} className="w-fit"><Trophy className="h-4 w-4" />Soumettre l’évaluation</Button>{results[assessment.id] && <div className={results[assessment.id].passed ? "rounded-2xl bg-green-50 p-4 text-sm text-green-800 dark:bg-green-950 dark:text-green-200" : "rounded-2xl bg-amber-50 p-4 text-sm text-amber-800 dark:bg-amber-950 dark:text-amber-200"}><p className="font-black">Score : {results[assessment.id].score}% · {results[assessment.id].passed ? "Réussi" : "À refaire"}</p><div className="mt-3 flex flex-col gap-2">{results[assessment.id].corrections.map((correction) => <p key={correction.id}>Question {correction.id} : {correction.is_correct ? "correct" : `réponse attendue ${correction.correct_answer}`}. {correction.explanation}</p>)}</div></div>}</CardContent></Card>)}</div>}
      </section>
    </AppShell>
  );
}
