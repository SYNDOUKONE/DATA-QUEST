"use client";

import { Download, ShieldCheck } from "lucide-react";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { Logo } from "@/components/logo";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { buttonStyles } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { practiceApi } from "@/lib/practice-api";
import type { CertificateRead } from "@/types";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api").replace(/\/$/, "");

export default function PublicCertificatePage() {
  const params = useParams<{ uid: string }>();
  const [certificate, setCertificate] = useState<CertificateRead | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function verify() {
      try {
        const data = await practiceApi.verifyCertificate(params.uid);
        if (active) setCertificate(data);
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Certificat introuvable.");
      }
    }
    void verify();
    return () => {
      active = false;
    };
  }, [params.uid]);

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-10 dark:bg-slate-950">
      <div className="mx-auto max-w-2xl"><Logo /><div className="mt-8">{error ? <PageError message={error} /> : !certificate ? <PageLoader label="Vérification du certificat…" /> : <Card className="border-green-200"><CardHeader className="text-center"><ShieldCheck className="mx-auto h-12 w-12 text-green-600" /><Badge className="mx-auto mt-3 bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200">Certificat valide</Badge><CardTitle className="pt-3 text-3xl">DATA QUEST</CardTitle><CardDescription>Certificate of Completion</CardDescription></CardHeader><CardContent className="text-center"><p className="text-2xl font-black">{certificate.learner_name}</p><p className="mt-2 text-lg text-brand-600 dark:text-brand-100">{certificate.learning_path_title}</p><p className="mt-4 text-sm text-slate-500">Émis le {new Date(certificate.issued_at).toLocaleDateString("fr-FR")}</p><p className="mt-2 break-all text-xs text-slate-400">ID : {certificate.certificate_uid}</p><a href={`${API_URL}/certificates/${certificate.certificate_uid}/pdf`} className={buttonStyles({ className: "mt-6" })}><Download className="h-4 w-4" />Télécharger le PDF</a><p className="mt-6 text-xs text-slate-400">Certificat délivré par la plateforme, sans accréditation académique.</p></CardContent></Card>}</div></div>
    </main>
  );
}
