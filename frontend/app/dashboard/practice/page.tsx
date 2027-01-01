"use client";

import { Code2, Loader2, Play } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button, buttonStyles } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { executeInBrowser } from "@/lib/browser-executor";
import { practiceApi } from "@/lib/practice-api";
import type { CodeExecutionStatus, ExecutionResult } from "@/types";

export default function PracticePage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [language, setLanguage] = useState<"python" | "sql">("python");
  const [code, setCode] = useState("print('Bonjour DATA QUEST')");
  const [execution, setExecution] = useState<ExecutionResult | null>(null);
  const [executionStatus, setExecutionStatus] = useState<CodeExecutionStatus | null>(null);
  const [executing, setExecuting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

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

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de la pratique…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <Badge>Phase 7 · Pratique</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Pratiquez en conditions réelles</h1>
          <p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Exécutez du Python ou SQL dans un environnement isolé et testez vos compétences.</p>
        </div>
        <div className="flex gap-2">
          <Link href="/dashboard/projects" className={buttonStyles({ variant: "outline", size: "sm" })}>Projets</Link>
          <Link href="/dashboard/certificates" className={buttonStyles({ size: "sm" })}>Certificats</Link>
        </div>
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}

      <Card className="mt-6">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Code2 className="h-5 w-5 text-brand-600" />Testez vos compétences</CardTitle>
          <CardDescription>Python et SQL s’exécutent dans un environnement isolé ({executionStatus?.enabled && executionStatus.docker_required ? "conteneur Docker" : "WebAssembly dans le navigateur via Pyodide · premier lancement ~3 s"}).</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={runCode} className="flex flex-col gap-4">
            <div className="flex gap-2">
              <Button type="button" variant={language === "python" ? "primary" : "outline"} size="sm" onClick={() => setLanguage("python")}>Python</Button>
              <Button type="button" variant={language === "sql" ? "primary" : "outline"} size="sm" onClick={() => setLanguage("sql")}>SQL</Button>
            </div>
            <textarea value={code} onChange={(event) => setCode(event.target.value)} rows={10} className="w-full rounded-2xl border border-slate-300 bg-slate-950 p-4 font-mono text-base text-slate-100 outline-none focus:border-brand-500 dark:border-slate-700 sm:text-sm" aria-label="Code à exécuter" required />
            <Button type="submit" disabled={executing || !code.trim()} className="w-fit">{executing ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}{executing ? "Exécution…" : "Exécuter"}</Button>
          </form>
          {execution && <div className="mt-5 grid gap-3 md:grid-cols-2"><div className="rounded-2xl bg-slate-950 p-4 text-sm text-slate-100"><p className="mb-2 font-bold text-green-400">stdout</p><pre className="whitespace-pre-wrap">{execution.stdout || "—"}</pre></div><div className="rounded-2xl bg-red-950 p-4 text-sm text-red-100"><p className="mb-2 font-bold">stderr · exit {execution.exit_code} · {execution.duration_ms} ms</p><pre className="whitespace-pre-wrap">{execution.stderr || "—"}</pre></div></div>}
        </CardContent>
      </Card>
    </AppShell>
  );
}
