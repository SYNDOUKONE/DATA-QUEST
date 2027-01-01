"use client";

import { BarChart3, Lightbulb, Loader2, MessageCircle, ShieldCheck, Sparkles, Wand2 } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { QuestyMascot } from "@/components/questy-mascot";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { aiApi } from "@/lib/ai-api";
import type { ExerciseGenerationResponse, HintResponse, TutorResponse } from "@/types";
import type { AIQuotaInfo, AIStatus } from "@/types";

function optionalId(value: string) {
  if (!value.trim()) return undefined;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : undefined;
}

export default function QuestyPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [question, setQuestion] = useState("");
  const [lessonId, setLessonId] = useState("");
  const [tutorResult, setTutorResult] = useState<TutorResponse | null>(null);
  const [tutorLoading, setTutorLoading] = useState(false);
  const [hintExerciseId, setHintExerciseId] = useState("");
  const [hintResult, setHintResult] = useState<HintResponse | null>(null);
  const [hintLoading, setHintLoading] = useState(false);
  const [generationLessonId, setGenerationLessonId] = useState("");
  const [generationCount, setGenerationCount] = useState(1);
  const [generationResult, setGenerationResult] = useState<ExerciseGenerationResponse | null>(null);
  const [generationLoading, setGenerationLoading] = useState(false);
  const [usage, setUsage] = useState<AIQuotaInfo | null>(null);
  const [aiStatus, setAiStatus] = useState<AIStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const language = user?.language;
  const aiConfigured = aiStatus?.configured === true;
  const canGenerate = user ? ["instructor", "administrator", "super_admin"].includes(user.role) : false;

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadUsage() {
      try {
        const [data, status] = await Promise.all([aiApi.usage(authToken), aiApi.status(authToken)]);
        if (active) {
          setUsage(data);
          setAiStatus(status);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les quotas IA.");
      }
    }
    void loadUsage();
    return () => {
      active = false;
    };
  }, [token]);

  async function submitTutor(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !aiConfigured) return;
    setTutorLoading(true);
    setError(null);
    try {
      const result = await aiApi.tutor(token, question, optionalId(lessonId));
      setTutorResult(result);
      setUsage(result.quota);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "QUESTY est indisponible.");
    } finally {
      setTutorLoading(false);
    }
  }

  async function submitHint(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !aiConfigured) return;
    const exerciseId = optionalId(hintExerciseId);
    if (!exerciseId) return;
    setHintLoading(true);
    setError(null);
    try {
      const result = await aiApi.hint(token, exerciseId);
      setHintResult(result);
      setUsage(result.quota);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de générer un indice.");
    } finally {
      setHintLoading(false);
    }
  }

  async function submitGeneration(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !aiConfigured || !canGenerate) return;
    const parsedLessonId = optionalId(generationLessonId);
    if (!parsedLessonId) return;
    setGenerationLoading(true);
    setError(null);
    try {
      const result = await aiApi.generateExercises(token, parsedLessonId, generationCount);
      setGenerationResult(result);
      setUsage(result.quota);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de générer des exercices.");
    } finally {
      setGenerationLoading(false);
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de QUESTY…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col items-start gap-6 rounded-4xl bg-blue-600 p-6 text-white shadow-soft sm:p-8 lg:flex-row lg:items-center">
        <QuestyMascot className="w-32 shrink-0 drop-shadow-xl" />
        <div>
          <Badge className="bg-white/20 text-white">Phase 4 · QUESTY AI</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Votre copilote Data & AI</h1>
          <p className="mt-3 max-w-2xl leading-7 text-blue-100">Posez une question, demandez un indice ou générez des exercices. QUESTY utilise le contexte de votre leçon et ne révèle pas les réponses directement.</p>
        </div>
      </section>

      <Card className="mt-6 border-blue-200 bg-blue-50 dark:border-blue-900 dark:bg-slate-900">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><ShieldCheck className="h-5 w-5 text-blue-600" />{language === "en" ? "Automatic AI access" : "Accès IA automatique"}</CardTitle>
          <CardDescription>{language === "en" ? "QUESTY uses the server’s Mistral key automatically. Every client has its own usage quota; you never have to enter a key." : "QUESTY utilise automatiquement la clé Mistral du serveur. Chaque client a son propre quota ; vous n’avez aucune clé à saisir."}</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm font-semibold" role="status">
            {aiConfigured
              ? (language === "en" ? "AI is ready. Your usage is counted separately from every other client." : "L’IA est prête. Votre consommation est comptée séparément de celle des autres clients.")
              : (language === "en" ? "The server AI key is not configured. Please contact the platform administrator." : "La clé IA du serveur n’est pas configurée. Contactez l’administrateur de la plateforme.")}
          </p>
        </CardContent>
      </Card>

      {error && <div className="mt-6"><PageError message={error} /></div>}
      {aiStatus && <p className="mt-3 text-xs text-slate-400">Modèle : {aiStatus.model} · {aiStatus.key_source === "account" ? (language === "en" ? "account key" : "clé de compte") : aiStatus.key_source === "server" ? (language === "en" ? "server key with per-client quotas" : "clé serveur avec quotas par client") : aiStatus.key_source === "request" ? (language === "en" ? "request key" : "clé de requête") : (language === "en" ? "AI key unavailable" : "clé IA indisponible")}</p>}

      <div className="mt-6 grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><MessageCircle className="h-5 w-5 text-brand-600" />Tutorat QUESTY</CardTitle><CardDescription>Expliquez une notion avec le contexte de votre leçon.</CardDescription></CardHeader>
          <CardContent>
            <form onSubmit={submitTutor} className="flex flex-col gap-4">
              <label className="flex flex-col gap-2 text-sm font-semibold">Votre question<textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Pourquoi une liste commence-t-elle à l’index 0 ?" required rows={4} className="w-full rounded-2xl border border-slate-300 bg-white p-4 text-base outline-none sm:text-sm focus:border-brand-500 focus:ring-2 focus:ring-brand-100 dark:border-slate-700 dark:bg-slate-950" /></label>
              <label className="flex flex-col gap-2 text-sm font-semibold">ID de leçon (optionnel)<Input value={lessonId} onChange={(event) => setLessonId(event.target.value)} placeholder="Ex. 1" inputMode="numeric" /></label>
              <Button type="submit" disabled={tutorLoading || !question.trim() || !aiConfigured}>{tutorLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}Demander à QUESTY</Button>
            </form>
            {tutorResult && <div className="mt-5 rounded-2xl bg-brand-50 p-4 text-sm leading-6 dark:bg-slate-800"><p className="font-bold text-brand-700 dark:text-brand-100">Réponse de QUESTY</p><p className="mt-2 whitespace-pre-wrap">{tutorResult.answer}</p><p className="mt-3 text-xs text-slate-500">Conversation #{tutorResult.conversation_id} · {tutorResult.usage.total_tokens} tokens</p></div>}
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Lightbulb className="h-5 w-5 text-amber-500" />Indice pédagogique</CardTitle><CardDescription>Un indice pour avancer sans recevoir la correction directe.</CardDescription></CardHeader>
          <CardContent>
            <form onSubmit={submitHint} className="flex flex-col gap-4">
              <label className="flex flex-col gap-2 text-sm font-semibold">ID de l’exercice<Input value={hintExerciseId} onChange={(event) => setHintExerciseId(event.target.value)} placeholder="Ex. 1" inputMode="numeric" required /></label>
              <Button type="submit" variant="secondary" disabled={hintLoading || !hintExerciseId.trim() || !aiConfigured}>{hintLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Lightbulb className="h-4 w-4" />}Obtenir un indice</Button>
            </form>
            {hintResult && <div className="mt-5 rounded-2xl bg-amber-50 p-4 text-sm leading-6 text-amber-900 dark:bg-amber-950 dark:text-amber-100"><p className="font-bold">Indice de QUESTY</p><p className="mt-2">{hintResult.hint}</p></div>}
          </CardContent>
        </Card>
      </div>

      {canGenerate ? (
        <Card className="mt-5">
          <CardHeader><CardTitle className="flex items-center gap-2"><Wand2 className="h-5 w-5 text-brand-600" />Générateur d’exercices</CardTitle><CardDescription>Générez et enregistrez des exercices JSON validés pour votre leçon.</CardDescription></CardHeader>
          <CardContent>
            <form onSubmit={submitGeneration} className="grid gap-4 sm:grid-cols-[1fr_160px_auto] sm:items-end">
              <label className="flex flex-col gap-2 text-sm font-semibold">ID de leçon<Input value={generationLessonId} onChange={(event) => setGenerationLessonId(event.target.value)} placeholder="Ex. 1" inputMode="numeric" required /></label>
              <label className="flex flex-col gap-2 text-sm font-semibold">Nombre<select value={generationCount} onChange={(event) => setGenerationCount(Number(event.target.value))} className="h-12 rounded-2xl border border-slate-300 bg-white px-3 text-sm dark:border-slate-700 dark:bg-slate-950"><option value={1}>1</option><option value={2}>2</option><option value={3}>3</option><option value={4}>4</option><option value={5}>5</option></select></label>
              <Button type="submit" disabled={generationLoading || !generationLessonId.trim() || !aiConfigured}>{generationLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Wand2 className="h-4 w-4" />}Générer et enregistrer</Button>
            </form>
            {generationResult && <div className="mt-6 flex flex-col gap-4"><p className="text-sm font-semibold text-green-700 dark:text-green-300">{generationResult.saved_exercise_ids.length} exercice(s) enregistré(s).</p>{generationResult.exercises.map((exercise, index) => <div key={index} className="rounded-2xl border border-slate-200 p-4 dark:border-slate-700"><Badge>Exercice généré {index + 1}</Badge><p className="mt-3 font-bold">{exercise.prompt}</p>{exercise.options && <ul className="mt-2 list-inside list-disc text-sm text-slate-500">{exercise.options.map((option) => <li key={option}>{option}</li>)}</ul>}<p className="mt-3 text-sm"><strong>Réponse :</strong> {exercise.correct_answer}</p><p className="mt-1 text-sm text-slate-500">{exercise.explanation}</p></div>)}</div>}
          </CardContent>
        </Card>
      ) : (
        <Card className="mt-5"><CardContent className="flex items-start gap-3 p-5"><ShieldCheck className="mt-1 h-5 w-5 shrink-0 text-brand-600" /><p className="text-sm text-slate-500 dark:text-slate-400">La génération et l’enregistrement de nouvelles questions sont réservés aux instructeurs et administrateurs.</p></CardContent></Card>
      )}

      <Card className="mt-5">
        <CardHeader><CardTitle className="flex items-center gap-2"><BarChart3 className="h-5 w-5 text-blue-500" />Consommation IA</CardTitle><CardDescription>Quotas configurables côté administration et calculés à partir des usages enregistrés.</CardDescription></CardHeader>
        <CardContent>{usage ? <dl className="grid gap-4 text-sm sm:grid-cols-3"><div><dt className="text-slate-500">Requêtes aujourd’hui</dt><dd className="mt-1 text-xl font-black">{usage.daily_requests_used}/{usage.daily_requests_limit}</dd></div><div><dt className="text-slate-500">Tokens aujourd’hui</dt><dd className="mt-1 text-xl font-black">{usage.daily_tokens_used}/{usage.daily_tokens_limit}</dd></div><div><dt className="text-slate-500">Requêtes / minute</dt><dd className="mt-1 text-xl font-black">{usage.per_minute_requests_used}/{usage.per_minute_requests_limit}</dd></div></dl> : <PageLoader label="Chargement des quotas…" />}</CardContent>
      </Card>
      <p className="mt-5 text-xs leading-5 text-slate-400">QUESTY utilise la clé Mistral configurée côté serveur. Les requêtes, tokens et limites par minute sont calculés séparément pour chaque client ; la clé n’est jamais exposée au navigateur.</p>
    </AppShell>
  );
}
