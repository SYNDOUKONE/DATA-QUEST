"use client";

import { ArrowRight, Loader2 } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { GoogleAuthButton } from "@/components/google-auth-button";
import { Logo } from "@/components/logo";
import { QuestyMascot } from "@/components/questy-mascot";
import { ThemeToggle } from "@/components/theme-toggle";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const isLogin = mode === "login";
  const router = useRouter();
  const { login, loginWithGoogle, register } = useAuth();
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (isLogin) {
        await login({ email, password });
      } else {
        await register({ email, username, password });
      }
      router.push("/dashboard");
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Une erreur est survenue.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="grid min-h-screen bg-slate-50 dark:bg-slate-950 lg:grid-cols-2">
      <section className="flex flex-col px-6 py-6 sm:px-12 lg:px-16">
        <div className="flex items-center justify-between">
          <Link href="/" aria-label="DATA QUEST — Accueil">
            <Logo />
          </Link>
          <ThemeToggle />
        </div>
        <div className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center py-12">
          <div className="mb-8">
            <p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">
              {isLogin ? "Heureux de vous revoir" : "Votre aventure commence"}
            </p>
            <h1 className="mt-3 text-3xl font-black tracking-tight text-slate-900 dark:text-white sm:text-4xl">
              {isLogin ? "Reprenez votre Quest." : "Créez votre compte."}
            </h1>
            <p className="mt-3 text-sm leading-6 text-slate-500 dark:text-slate-400">
              {isLogin
                ? "Connectez-vous pour retrouver votre espace apprenant."
                : "Inscrivez-vous pour activer votre espace DATA QUEST."}
            </p>
          </div>

          <Card className="p-6 sm:p-8">
            <form onSubmit={handleSubmit} className="flex flex-col gap-5">
              {!isLogin && (
                <label className="flex flex-col gap-2 text-sm font-semibold" htmlFor="username">
                  Nom d’utilisateur
                  <Input
                    id="username"
                    name="username"
                    autoComplete="username"
                    placeholder="data_explorer"
                    value={username}
                    onChange={(event) => setUsername(event.target.value)}
                    minLength={3}
                    maxLength={50}
                    required
                  />
                </label>
              )}
              <label className="flex flex-col gap-2 text-sm font-semibold" htmlFor="email">
                Adresse e-mail
                <Input
                  id="email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  placeholder="vous@exemple.com"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  required
                />
              </label>
              <label className="flex flex-col gap-2 text-sm font-semibold" htmlFor="password">
                Mot de passe
                <Input
                  id="password"
                  name="password"
                  type="password"
                  autoComplete={isLogin ? "current-password" : "new-password"}
                  placeholder="8 caractères minimum"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  minLength={8}
                  maxLength={72}
                  required
                />
              </label>
              {error && (
                <p role="alert" className="rounded-2xl bg-red-50 px-4 py-3 text-sm text-red-700 dark:bg-red-950 dark:text-red-200">
                  {error}
                </p>
              )}
              <Button type="submit" size="lg" disabled={submitting} className="w-full">
                {submitting ? <Loader2 className="h-5 w-5 animate-spin" /> : <ArrowRight className="h-5 w-5" />}
                {submitting ? "Connexion en cours…" : isLogin ? "Se connecter" : "Créer mon compte"}
              </Button>
            </form>
            <GoogleAuthButton
              disabled={submitting}
              onCredential={async (credential) => {
                setError(null);
                setSubmitting(true);
                try {
                  await loginWithGoogle(credential);
                  router.push("/dashboard");
                } finally {
                  setSubmitting(false);
                }
              }}
              onError={(message) => setError(message)}
            />
          </Card>
          <p className="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">
            {isLogin ? "Pas encore de compte ?" : "Déjà inscrit ?"}{" "}
            <Link
              href={isLogin ? "/register" : "/login"}
              className="font-bold text-brand-600 hover:text-brand-700 dark:text-brand-100"
            >
              {isLogin ? "Créer un compte" : "Se connecter"}
            </Link>
          </p>
        </div>
      </section>
      <aside className="hidden items-center justify-center overflow-hidden bg-brand-100 p-12 dark:bg-brand-900 lg:flex">
        <div className="max-w-md text-center">
          <QuestyMascot className="mx-auto max-w-sm drop-shadow-xl" />
          <h2 className="mt-8 text-3xl font-black text-brand-900 dark:text-white">Learn Data. Build Intelligence. Level Up.</h2>
          <p className="mt-4 leading-7 text-brand-700 dark:text-brand-100">
            QUESTY, votre robot explorateur, vous accompagnera dans votre première école : Python Academy.
          </p>
        </div>
      </aside>
    </main>
  );
}
