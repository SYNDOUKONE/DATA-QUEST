import { Download, Share, Smartphone } from "lucide-react";
import Link from "next/link";

import { Logo } from "@/components/logo";

export default function InstallPage() {
  return (
    <main className="min-h-screen bg-slate-50 px-4 py-10 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <div className="mx-auto flex max-w-3xl flex-col gap-8">
        <Link href="/" aria-label="DATA QUEST — Accueil"><Logo /></Link>
        <section className="rounded-4xl bg-brand-600 p-6 text-white shadow-soft sm:p-8">
          <Smartphone className="h-10 w-10" />
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Installer DATA QUEST sur votre téléphone</h1>
          <p className="mt-3 max-w-2xl leading-7 text-brand-100">DATA QUEST est une PWA installable. Elle nécessite une adresse HTTPS publique ou un serveur accessible depuis votre téléphone.</p>
        </section>

        <section className="rounded-3xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="flex items-center gap-2 text-2xl font-black"><Download className="h-6 w-6 text-brand-600" />Android · Chrome</h2>
          <ol className="mt-4 list-inside list-decimal space-y-2 leading-7 text-slate-600 dark:text-slate-300">
            <li>Ouvrez l’adresse HTTPS de DATA QUEST dans Chrome.</li>
            <li>Ouvrez le menu ⋮ en haut à droite.</li>
            <li>Choisissez « Installer l’application » ou « Ajouter à l’écran d’accueil ».</li>
            <li>Confirmez l’installation. L’icône DATA QUEST apparaîtra sur votre téléphone.</li>
          </ol>
        </section>

        <section className="rounded-3xl border border-slate-200 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
          <h2 className="flex items-center gap-2 text-2xl font-black"><Share className="h-6 w-6 text-brand-600" />iPhone · Safari</h2>
          <ol className="mt-4 list-inside list-decimal space-y-2 leading-7 text-slate-600 dark:text-slate-300">
            <li>Ouvrez l’adresse HTTPS de DATA QUEST dans Safari.</li>
            <li>Touchez le bouton Partager en bas de l’écran.</li>
            <li>Choisissez « Sur l’écran d’accueil ».</li>
            <li>Touchez « Ajouter ». L’application sera accessible depuis l’écran d’accueil.</li>
          </ol>
        </section>

        <section className="rounded-3xl bg-amber-50 p-6 text-amber-900 dark:bg-amber-950 dark:text-amber-100">
          <h2 className="text-xl font-black">Avant l’installation</h2>
          <p className="mt-2 leading-7">Le service doit être déployé avec HTTPS et accessible depuis le réseau de votre téléphone. Une adresse locale du sandbox ou un tunnel temporaire ne doit pas être exposé publiquement. La progression et les paiements sont resynchronisés après reconnexion.</p>
        </section>

        <Link href="/dashboard" className="w-fit text-sm font-bold text-brand-600 hover:text-brand-700 dark:text-brand-100">Ouvrir DATA QUEST →</Link>
      </div>
    </main>
  );
}
