"use client";

import { Award, Download, Loader2, Search } from "lucide-react";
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
import { learningApi } from "@/lib/learning-api";
import { practiceApi } from "@/lib/practice-api";
import type { CertificateRead, LearningPathSummary } from "@/types";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api").replace(/\/$/, "");

export default function CertificatesPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [paths, setPaths] = useState<LearningPathSummary[]>([]);
  const [selectedPath, setSelectedPath] = useState("");
  const [certificates, setCertificates] = useState<CertificateRead[]>([]);
  const [verifyUid, setVerifyUid] = useState("");
  const [verified, setVerified] = useState<CertificateRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [issuing, setIssuing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadCertificates() {
      try {
        const [schoolData, certificateData] = await Promise.all([
          learningApi.schools(authToken),
          practiceApi.myCertificates(authToken),
        ]);
        if (active) {
          setPaths(schoolData.flatMap((school) => school.learning_paths));
          setCertificates(certificateData);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les certificats.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadCertificates();
    return () => {
      active = false;
    };
  }, [token]);

  async function issueCertificate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !selectedPath) return;
    setIssuing(true);
    setError(null);
    try {
      const certificate = await practiceApi.issueCertificate(token, Number(selectedPath));
      setCertificates((current) => [certificate, ...current.filter((item) => item.id !== certificate.id)]);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Certificat non éligible.");
    } finally {
      setIssuing(false);
    }
  }

  async function verifyCertificate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    try {
      setVerified(await practiceApi.verifyCertificate(verifyUid));
    } catch (caughtError) {
      setVerified(null);
      setError(caughtError instanceof Error ? caughtError.message : "Certificat introuvable.");
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement des certificats…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section><Badge>Phase 7 · Certification</Badge><h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Vos certificats DATA QUEST</h1><p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Émettez un certificat après completion du parcours, réussite des évaluations et validation des projets requis.</p></section>
      {error && <div className="mt-6"><PageError message={error} /></div>}

      <div className="mt-6 grid gap-5 lg:grid-cols-2">
        <Card><CardHeader><CardTitle className="flex items-center gap-2"><Award className="h-5 w-5 text-brand-600" />Émettre un certificat</CardTitle><CardDescription>La délivrance est vérifiée côté serveur.</CardDescription></CardHeader><CardContent><form onSubmit={issueCertificate} className="flex flex-col gap-4"><label className="flex flex-col gap-2 text-sm font-semibold">Parcours<select value={selectedPath} onChange={(event) => setSelectedPath(event.target.value)} required className="h-12 rounded-2xl border border-slate-300 bg-white px-3 text-sm dark:border-slate-700 dark:bg-slate-950"><option value="">Choisir un parcours</option>{paths.map((path) => <option key={path.id} value={path.id}>{path.title} · {path.completed_count}/{path.lesson_count}</option>)}</select></label><Button type="submit" disabled={issuing || !selectedPath}>{issuing ? <Loader2 className="h-4 w-4 animate-spin" /> : <Award className="h-4 w-4" />}Vérifier mon éligibilité</Button></form></CardContent></Card>
        <Card><CardHeader><CardTitle className="flex items-center gap-2"><Search className="h-5 w-5 text-blue-500" />Vérifier un certificat</CardTitle><CardDescription>Entrez son identifiant unique.</CardDescription></CardHeader><CardContent><form onSubmit={verifyCertificate} className="flex flex-col gap-4"><Input value={verifyUid} onChange={(event) => setVerifyUid(event.target.value)} placeholder="Identifiant du certificat" required /><Button type="submit" variant="outline">Vérifier</Button></form>{verified && <div className="mt-4 rounded-2xl bg-green-50 p-4 text-sm text-green-800 dark:bg-green-950 dark:text-green-200"><p className="font-black">Certificat valide</p><p className="mt-1">{verified.learner_name} · {verified.learning_path_title}</p><Link href={`/certificates/${verified.certificate_uid}`} className="mt-2 inline-block font-bold">Voir la vérification</Link></div>}</CardContent></Card>
      </div>

      <section className="mt-8"><h2 className="text-2xl font-black">Mes certificats</h2>{loading ? <PageLoader label="Chargement…" /> : <div className="mt-4 grid gap-4 md:grid-cols-2">{certificates.map((certificate) => <Card key={certificate.id}><CardHeader><Badge>Certifié</Badge><CardTitle className="pt-2">{certificate.learning_path_title}</CardTitle><CardDescription>{certificate.learner_name} · {new Date(certificate.issued_at).toLocaleDateString("fr-FR")}</CardDescription></CardHeader><CardContent className="flex flex-wrap gap-2"><Link href={`/certificates/${certificate.certificate_uid}`} className={buttonStyles({ variant: "outline", size: "sm" })}>Vérification</Link><a href={`${API_URL}/certificates/${certificate.certificate_uid}/pdf`} className={buttonStyles({ size: "sm" })}><Download className="h-4 w-4" />PDF</a></CardContent></Card>)}{certificates.length === 0 && <p className="text-sm text-slate-500">Aucun certificat pour le moment.</p>}</div>}</section>
    </AppShell>
  );
}
