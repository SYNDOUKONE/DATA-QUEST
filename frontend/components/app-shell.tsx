"use client";

import {
  Award,
  BarChart3,
  Crown,
  FolderKanban,
  Home,
  LogOut,
  Map,
  ShieldCheck,
  Smartphone,
  Sparkles,
  Trophy,
  UserRound,
  Dumbbell,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, type ReactNode } from "react";

import { Logo } from "@/components/logo";
import { UserAvatar } from "@/components/user-avatar";
import { ThemeToggle } from "@/components/theme-toggle";
import { LanguageToggle } from "@/components/language-toggle";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/components/auth-provider";
import { translate, type TranslationKey } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import type { User } from "@/types";

const desktopLinks = [
  { href: "/dashboard", label: "Accueil", icon: Home },
  { href: "/dashboard/parcours", label: "Parcours", icon: Map },
  { href: "/dashboard/practice", label: "Pratique", icon: Dumbbell },
  { href: "/dashboard/classement", label: "Classement", icon: Trophy },
  { href: "/dashboard/premium", label: "Premium", icon: Crown },
  { href: "/dashboard/projects", label: "Projets", icon: FolderKanban },
  { href: "/dashboard/certificates", label: "Certificats", icon: Award },
  { href: "/dashboard/questy", label: "Questy AI", icon: Sparkles },
  { href: "/dashboard/profil", label: "Profil", icon: UserRound },
];

const mobileLinks = [
  { href: "/dashboard", label: "Accueil", icon: Home },
  { href: "/dashboard/parcours", label: "Parcours", icon: Map },
  { href: "/dashboard/practice", label: "Pratique", icon: Dumbbell },
  { href: "/dashboard/classement", label: "Classement", icon: Trophy },
  { href: "/dashboard/premium", label: "Premium", icon: Crown },
  { href: "/dashboard/profil", label: "Profil", icon: UserRound },
];

const linkTranslationKeys: Record<string, TranslationKey> = {
  "/dashboard": "home",
  "/dashboard/parcours": "paths",
  "/dashboard/practice": "practice",
  "/dashboard/classement": "leaderboard",
  "/dashboard/premium": "premium",
  "/dashboard/projects": "projects",
  "/dashboard/certificates": "certificates",
  "/dashboard/questy": "questy",
  "/dashboard/profil": "profile",
  "/dashboard/admin": "admin",
};

export function AppShell({ children, user }: { children: ReactNode; user: User }) {
  const pathname = usePathname();
  const { logout } = useAuth();
  const links = ["instructor", "administrator", "super_admin"].includes(user.role)
    ? [...desktopLinks, { href: "/dashboard/admin", label: "Admin", icon: ShieldCheck }]
    : desktopLinks;

  useEffect(() => {
    document.documentElement.lang = user.language === "en" ? "en" : "fr";
  }, [user.language]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900 lg:flex">
        <Link href="/dashboard" aria-label="DATA QUEST — Accueil">
          <Logo />
        </Link>
        <nav className="mt-10 flex flex-1 flex-col gap-1" aria-label="Navigation principale">
          {links.map(({ href, label, icon: Icon }) => {
            const isActive =
              (label === "Accueil" && pathname === "/dashboard") ||
              (label === "Parcours" && pathname.startsWith("/dashboard/parcours")) ||
              (label === "Classement" && pathname.startsWith("/dashboard/classement")) ||
              (label === "Questy AI" && pathname.startsWith("/dashboard/questy")) ||
              (label === "Premium" && pathname.startsWith("/dashboard/premium")) ||
              (label === "Admin" && pathname.startsWith("/dashboard/admin")) ||
              (label === "Pratique" && pathname.startsWith("/dashboard/practice")) ||
              (label === "Projets" && pathname.startsWith("/dashboard/projects")) ||
              (label === "Certificats" && pathname.startsWith("/dashboard/certificates")) ||
              (label === "Profil" && pathname.startsWith("/dashboard/profil"));
            return (
              <Link
                key={label}
                href={href}
                className={cn(
                  "flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-semibold text-slate-500 transition hover:bg-brand-50 hover:text-brand-700 dark:text-slate-400 dark:hover:bg-slate-800 dark:hover:text-brand-100",
                  isActive && "bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100",
                )}
              >
                <Icon className="h-5 w-5" />
                {translate(user.language, linkTranslationKeys[href] ?? "home")}
              </Link>
            );
          })}
        </nav>
        <div className="rounded-2xl bg-brand-50 p-4 dark:bg-slate-800">
          <p className="text-sm font-bold text-brand-700 dark:text-brand-100">QUESTY est là pour vous</p>
          <p className="mt-1 text-xs leading-5 text-slate-500 dark:text-slate-400">Votre copilote d’apprentissage arrive en Phase 4.</p>
        </div>
      </aside>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-2 border-b border-slate-200 bg-white/90 px-3 backdrop-blur dark:border-slate-800 dark:bg-slate-900/90 sm:h-20 sm:px-6 lg:px-8">
          <Link href="/dashboard" className="lg:hidden" aria-label="DATA QUEST — Accueil">
            <Logo compact />
          </Link>
          <div className="hidden items-center gap-2 lg:flex">
            <BarChart3 className="h-5 w-5 text-brand-600" />
            <span className="text-sm font-semibold text-slate-500 dark:text-slate-400">{translate(user.language, "workspace")}</span>
          </div>
          <div className="flex items-center gap-1 sm:gap-2">
            <Link href="/install" aria-label="Installer DATA QUEST sur votre téléphone" className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-brand-600 dark:hover:bg-slate-800">
              <Smartphone className="h-5 w-5" />
            </Link>
            <LanguageToggle user={user} />
            <ThemeToggle />
            <UserAvatar avatar={user.avatar} size={36} className="hidden sm:block" />
            <div className="hidden text-right sm:block">
              <p className="text-sm font-bold">{user.username}</p>
              <p className="text-xs text-slate-500 dark:text-slate-400">{user.email}</p>
            </div>
            <Button variant="ghost" size="sm" onClick={logout} aria-label={translate(user.language, "logout")}>
              <LogOut className="h-4 w-4" />
              <span className="hidden sm:inline">{translate(user.language, "logout")}</span>
            </Button>
          </div>
        </header>
        <main className="mx-auto w-full max-w-7xl px-4 pb-32 pt-6 sm:px-6 lg:px-8 lg:pb-10">{children}</main>
      </div>

      <nav
        className="fixed inset-x-0 bottom-0 z-40 grid grid-cols-6 items-center border-t border-slate-200 bg-white px-1 py-2 pb-[env(safe-area-inset-bottom)] dark:border-slate-800 dark:bg-slate-900 lg:hidden"
        aria-label="Navigation mobile"
      >
        {mobileLinks.map(({ href, label, icon: Icon }) => (
          <Link
            key={label}
            href={href}
            aria-label={translate(user.language, linkTranslationKeys[href] ?? "home")}
            className="flex min-w-0 flex-col items-center gap-1 rounded-xl px-0.5 py-2 text-[9px] font-semibold text-slate-500 hover:text-brand-600 dark:text-slate-400 sm:text-[10px]"
          >
            <Icon className="h-5 w-5 shrink-0" />
            <span className="max-w-full truncate">{translate(user.language, linkTranslationKeys[href] ?? "home")}</span>
          </Link>
        ))}
      </nav>
    </div>
  );
}
