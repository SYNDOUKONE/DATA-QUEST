import { WifiOff } from "lucide-react";
import Link from "next/link";

import { Logo } from "@/components/logo";
import { buttonStyles } from "@/components/ui/button";

export default function OfflinePage() {
  return (
    <main className="grid min-h-screen place-items-center bg-slate-50 px-6 dark:bg-slate-950">
      <div className="w-full max-w-md text-center">
        <Logo className="justify-center" />
        <span className="mx-auto mt-10 grid h-20 w-20 place-items-center rounded-3xl bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100">
          <WifiOff className="h-10 w-10" />
        </span>
        <h1 className="mt-6 text-3xl font-black tracking-tight">Vous êtes hors ligne</h1>
        <p className="mt-3 leading-7 text-slate-500 dark:text-slate-400">La navigation de base de DATA QUEST est disponible hors ligne. Reconnectez-vous pour charger les leçons et synchroniser votre progression.</p>
        <Link href="/dashboard" className={buttonStyles({ className: "mt-8" })}>Réessayer</Link>
      </div>
    </main>
  );
}
