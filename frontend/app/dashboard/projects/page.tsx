"use client";

import { FolderKanban, Loader2, Lock, Send } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { practiceApi } from "@/lib/practice-api";
import type { ProjectRead, ProjectSubmissionRead } from "@/types";

export default function ProjectsPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [projects, setProjects] = useState<ProjectRead[]>([]);
  const [submissions, setSubmissions] = useState<ProjectSubmissionRead[]>([]);
  const [selected, setSelected] = useState<ProjectRead | null>(null);
  const [content, setContent] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadProjects() {
      try {
        const [projectData, submissionData] = await Promise.all([
          practiceApi.projects(authToken),
          practiceApi.submissions(authToken),
        ]);
        if (active) {
          setProjects(projectData);
          setSubmissions(submissionData);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les projets.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadProjects();
    return () => {
      active = false;
    };
  }, [token]);

  async function submitProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !selected) return;
    setSubmitting(true);
    setError(null);
    setSuccess(null);
    try {
      await practiceApi.submitProject(token, selected.id, content);
      setSubmissions(await practiceApi.submissions(token));
      setSuccess("Votre projet a été envoyé pour revue.");
      setContent("");
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible d’envoyer le projet.");
    } finally {
      setSubmitting(false);
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement des projets…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section><Badge>Phase 7 · Projets pratiques</Badge><h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Construisez de vrais projets</h1><p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Choisissez un projet, suivez les instructions et envoyez vos livrables pour évaluation.</p></section>
      {error && <div className="mt-6"><PageError message={error} /></div>}
      {success && <p className="mt-4 rounded-2xl bg-green-50 p-4 text-sm text-green-700 dark:bg-green-950 dark:text-green-200">{success}</p>}

      {loading ? <PageLoader label="Chargement des projets…" /> : <div className="mt-6 grid gap-5 lg:grid-cols-2">{projects.map((project) => <Card key={project.id} className={selected?.id === project.id ? "border-brand-500" : ""}><CardHeader><div className="flex items-start justify-between gap-3"><span className="grid h-11 w-11 place-items-center rounded-2xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100"><FolderKanban className="h-5 w-5" /></span><Badge>{project.is_unlocked ? project.school_name : "Verrouillé"}</Badge></div><CardTitle className="pt-3">{project.title}</CardTitle><CardDescription className="leading-6">{project.description}</CardDescription></CardHeader><CardContent><Button variant={selected?.id === project.id ? "secondary" : "outline"} disabled={!project.is_unlocked} onClick={() => { setSelected(project); setSuccess(null); }}>{!project.is_unlocked && <Lock className="h-4 w-4" />}{project.is_unlocked ? "Voir le projet" : "Modules requis"}</Button>{!project.is_unlocked && <div className="mt-3 flex flex-wrap gap-2">{project.required_modules.map((module) => <Badge key={module}>{module}</Badge>)}</div>}</CardContent></Card>)}</div>}

      {selected && <Card className="mt-6"><CardHeader><CardTitle>{selected.title}</CardTitle><CardDescription>{selected.instructions}</CardDescription></CardHeader><CardContent className="flex flex-col gap-5"><div><h3 className="font-bold">Objectifs</h3><ul className="mt-2 list-inside list-disc text-sm text-slate-500">{selected.objectives.map((objective) => <li key={objective}>{objective}</li>)}</ul></div><div><h3 className="font-bold">Prérequis</h3><div className="mt-2 flex flex-wrap gap-2">{selected.prerequisites.map((prerequisite) => <Badge key={prerequisite}>{prerequisite}</Badge>)}</div></div><div><h3 className="font-bold">Livrables</h3><ul className="mt-2 list-inside list-disc text-sm text-slate-500">{selected.deliverables.map((deliverable) => <li key={deliverable}>{deliverable}</li>)}</ul></div><form onSubmit={submitProject} className="flex flex-col gap-3"><label className="text-sm font-semibold" htmlFor="project-content">Vos livrables ou lien de dépôt<textarea id="project-content" value={content} onChange={(event) => setContent(event.target.value)} required rows={5} className="mt-2 w-full rounded-2xl border border-slate-300 bg-white p-4 text-base dark:border-slate-700 dark:bg-slate-950 sm:text-sm" placeholder="Décrivez votre implémentation ou collez le lien de votre dépôt" /></label><Button type="submit" disabled={submitting || !content.trim()} className="w-fit">{submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}Envoyer pour revue</Button></form></CardContent></Card>}

      <Card className="mt-6"><CardHeader><CardTitle>Mes soumissions</CardTitle></CardHeader><CardContent className="flex flex-col gap-3">{submissions.length === 0 ? <p className="text-sm text-slate-500">Aucune soumission pour le moment.</p> : submissions.map((submission) => <div key={submission.id} className="flex flex-wrap items-center justify-between gap-3 rounded-2xl bg-slate-50 p-4 dark:bg-slate-800"><div><p className="font-bold">Projet #{submission.project_id}</p><p className="text-xs text-slate-500">{new Date(submission.submitted_at).toLocaleString("fr-FR")}</p></div><Badge>{submission.status}</Badge></div>)}</CardContent></Card>
    </AppShell>
  );
}
