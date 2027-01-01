"use client";

import { useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { profileApi } from "@/lib/profile-api";
import { translate } from "@/lib/i18n";
import { cn } from "@/lib/utils";
import type { Language, User } from "@/types";

export function LanguageToggle({ user }: { user: User }) {
  const { token, updateUser } = useAuth();
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const currentLanguage: Language = user.language === "en" ? "en" : "fr";

  async function changeLanguage(language: Language) {
    if (!token || language === currentLanguage || saving) return;
    setSaving(true);
    setError(null);
    try {
      const updated = await profileApi.updateLanguage(token, language);
      updateUser(updated);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de changer la langue.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="flex items-center gap-1" role="group" aria-label={translate(currentLanguage, "language")}>
      {(["fr", "en"] as Language[]).map((language) => (
        <button
          key={language}
          type="button"
          disabled={saving}
          aria-pressed={currentLanguage === language}
          onClick={() => { void changeLanguage(language); }}
          className={cn(
            "rounded-lg px-1.5 py-1 text-xs font-black uppercase transition sm:px-2",
            currentLanguage === language ? "bg-brand-600 text-white" : "text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800",
          )}
        >
          {language}
        </button>
      ))}
      {error && <span className="sr-only" role="alert">{error}</span>}
    </div>
  );
}
