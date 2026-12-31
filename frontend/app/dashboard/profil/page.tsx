"use client";

import { Check, Palette, RotateCcw, Save, Shuffle, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { AVATAR_COLORS, AVATAR_FACE_LABELS, AVATAR_STYLE_LABELS, DEFAULT_AVATAR, UserAvatar } from "@/components/user-avatar";
import { profileApi } from "@/lib/profile-api";
import { cn } from "@/lib/utils";
import type { Avatar, AvatarAccessory, AvatarColor, AvatarFace, AvatarStyle, User } from "@/types";

const styleOptions: { value: AvatarStyle; face: AvatarFace; description: string }[] = [
  { value: "funny", face: "smile", description: "Un grand sourire espiègle" },
  { value: "serious", face: "neutral", description: "Sérieux et concentré" },
  { value: "silly", face: "surprised", description: "Des yeux et une langue rigolos" },
];

const faceOptions: { value: AvatarFace; label: string }[] = [
  { value: "smile", label: AVATAR_FACE_LABELS.smile },
  { value: "neutral", label: AVATAR_FACE_LABELS.neutral },
  { value: "wink", label: AVATAR_FACE_LABELS.wink },
  { value: "surprised", label: AVATAR_FACE_LABELS.surprised },
  { value: "sleepy", label: AVATAR_FACE_LABELS.sleepy },
  { value: "cool", label: AVATAR_FACE_LABELS.cool },
];

const colorOptions: { value: AvatarColor; label: string }[] = [
  { value: "violet", label: "Violet" },
  { value: "blue", label: "Bleu" },
  { value: "green", label: "Vert" },
  { value: "orange", label: "Orange" },
  { value: "pink", label: "Rose" },
  { value: "red", label: "Rouge" },
  { value: "cyan", label: "Cyan" },
  { value: "yellow", label: "Jaune" },
  { value: "slate", label: "Ardoise" },
];

const accessoryOptions: { value: AvatarAccessory; label: string }[] = [
  { value: "none", label: "Aucun" },
  { value: "glasses", label: "Lunettes" },
  { value: "hat", label: "Chapeau" },
  { value: "headphones", label: "Casque" },
  { value: "crown", label: "Couronne" },
  { value: "scarf", label: "Écharpe" },
  { value: "backpack", label: "Sac à dos" },
  { value: "star", label: "Étoile" },
];

function normalizeAvatar(avatar?: Avatar): Avatar {
  return { ...DEFAULT_AVATAR, ...avatar };
}

function randomItem<T>(items: readonly T[]): T {
  return items[Math.floor(Math.random() * items.length)];
}

function ProfileEditor({ user, token, updateUser }: { user: User; token: string; updateUser: (user: User) => void }) {
  const [draft, setDraft] = useState<Avatar>(normalizeAvatar(user.avatar));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  async function saveAvatar() {
    if (!token) return;
    setSaving(true);
    setError(null);
    setSaved(false);
    try {
      const updated = await profileApi.updateAvatar(token, draft);
      updateUser(updated);
      setDraft(normalizeAvatar(updated.avatar));
      setSaved(true);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible d’enregistrer votre avatar.");
    } finally {
      setSaving(false);
    }
  }

  function surpriseAvatar() {
    setDraft({
      style: randomItem(styleOptions).value,
      face: randomItem(faceOptions).value,
      color: randomItem(colorOptions).value,
      accessory: randomItem(accessoryOptions).value,
    });
    setSaved(false);
  }

  function resetAvatar() {
    setDraft({ ...DEFAULT_AVATAR });
    setSaved(false);
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col gap-6 rounded-4xl bg-brand-600 p-6 text-white shadow-soft sm:p-8 sm:flex-row sm:items-center">
        <UserAvatar avatar={draft} size={112} className="drop-shadow-xl" />
        <div>
          <Badge className="bg-white/20 text-white">Votre profil DATA QUEST</Badge>
          <h1 className="mt-3 text-3xl font-black tracking-tight sm:text-4xl">{user.username}</h1>
          <p className="mt-2 break-all text-brand-100">{user.email}</p>
          <p className="mt-3 max-w-xl text-sm leading-6 text-brand-100">Choisissez votre style, votre visage, votre couleur et vos accessoires. Votre avatar sera visible sur chaque page de votre espace.</p>
        </div>
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}
      {saved && <p role="status" className="mt-6 rounded-3xl bg-green-50 p-4 text-sm font-semibold text-green-700 dark:bg-green-950 dark:text-green-200">Avatar enregistré sur votre compte.</p>}

      <div className="mt-6 grid gap-6 lg:grid-cols-[1fr_320px]">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Palette className="h-5 w-5 text-brand-600" />Personnalisez votre avatar</CardTitle>
            <CardDescription>Combinez 3 styles, 6 visages, 9 couleurs et 8 accessoires.</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-8">
            <section>
              <h2 className="text-sm font-black uppercase tracking-[0.16em] text-slate-500 dark:text-slate-400">Style</h2>
              <div className="mt-3 grid gap-3 sm:grid-cols-3">
                {styleOptions.map((option) => (
                  <button
                    key={option.value}
                    type="button"
                    aria-pressed={draft.style === option.value}
                    onClick={() => { setDraft((current) => ({ ...current, style: option.value, face: option.face })); setSaved(false); }}
                    className={cn(
                      "rounded-3xl border-2 p-4 text-left transition hover:border-brand-400",
                      draft.style === option.value ? "border-brand-600 bg-brand-50 dark:bg-brand-950" : "border-slate-200 dark:border-slate-700",
                    )}
                  >
                    <UserAvatar avatar={{ ...draft, style: option.value, face: option.face }} size={72} className="mx-auto" />
                    <span className="mt-3 block font-black">{AVATAR_STYLE_LABELS[option.value]}</span>
                    <span className="mt-1 block text-xs leading-5 text-slate-500 dark:text-slate-400">{option.description}</span>
                  </button>
                ))}
              </div>
            </section>

            <section>
              <h2 className="text-sm font-black uppercase tracking-[0.16em] text-slate-500 dark:text-slate-400">Visage</h2>
              <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
                {faceOptions.map((option) => (
                  <button
                    key={option.value}
                    type="button"
                    aria-pressed={draft.face === option.value}
                    onClick={() => { setDraft((current) => ({ ...current, face: option.value })); setSaved(false); }}
                    className={cn(
                      "flex items-center gap-3 rounded-3xl border-2 p-3 text-left transition hover:border-brand-400",
                      draft.face === option.value ? "border-brand-600 bg-brand-50 dark:bg-brand-950" : "border-slate-200 dark:border-slate-700",
                    )}
                  >
                    <UserAvatar avatar={{ ...draft, face: option.value }} size={52} />
                    <span className="text-sm font-bold">{option.label}</span>
                  </button>
                ))}
              </div>
            </section>

            <section>
              <h2 className="text-sm font-black uppercase tracking-[0.16em] text-slate-500 dark:text-slate-400">Couleur</h2>
              <div className="mt-3 flex flex-wrap gap-3">
                {colorOptions.map((option) => (
                  <button
                    key={option.value}
                    type="button"
                    aria-pressed={draft.color === option.value}
                    onClick={() => { setDraft((current) => ({ ...current, color: option.value })); setSaved(false); }}
                    className={cn(
                      "flex items-center gap-2 rounded-2xl border-2 px-3 py-2 text-sm font-bold transition",
                      draft.color === option.value ? "border-brand-600 bg-brand-50 dark:bg-brand-950" : "border-slate-200 dark:border-slate-700",
                    )}
                  >
                    <span className="h-5 w-5 rounded-full border border-white shadow-sm" style={{ backgroundColor: AVATAR_COLORS[option.value].main }} />
                    {option.label}
                    {draft.color === option.value && <Check className="h-4 w-4 text-brand-600" />}
                  </button>
                ))}
              </div>
            </section>

            <section>
              <h2 className="text-sm font-black uppercase tracking-[0.16em] text-slate-500 dark:text-slate-400">Accessoire</h2>
              <div className="mt-3 flex flex-wrap gap-2">
                {accessoryOptions.map((option) => (
                  <Button
                    key={option.value}
                    variant={draft.accessory === option.value ? "primary" : "outline"}
                    size="sm"
                    aria-pressed={draft.accessory === option.value}
                    onClick={() => { setDraft((current) => ({ ...current, accessory: option.value })); setSaved(false); }}
                  >
                    {option.label}
                  </Button>
                ))}
              </div>
            </section>

            <div className="flex flex-wrap gap-3">
              <Button variant="outline" onClick={surpriseAvatar}>
                <Shuffle className="h-4 w-4" />
                Avatar surprise
              </Button>
              <Button variant="outline" onClick={resetAvatar}>
                <RotateCcw className="h-4 w-4" />
                Réinitialiser
              </Button>
              <Button onClick={saveAvatar} disabled={saving}>
                <Save className="h-4 w-4" />
                {saving ? "Enregistrement…" : "Enregistrer mon avatar"}
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card className="h-fit">
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Sparkles className="h-5 w-5 text-brand-600" />Aperçu en direct</CardTitle>
            <CardDescription>Votre avatar est sauvegardé sur le serveur, pas seulement dans ce navigateur.</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col items-center gap-4 text-center">
            <UserAvatar avatar={draft} size={144} />
            <div>
              <p className="text-lg font-black">{user.username}</p>
              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{AVATAR_STYLE_LABELS[draft.style]} · {AVATAR_FACE_LABELS[draft.face]} · {draft.accessory === "none" ? "sans accessoire" : accessoryOptions.find((option) => option.value === draft.accessory)?.label}</p>
            </div>
            <Badge>{user.role}</Badge>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}

export default function ProfilePage() {
  const { user, token, loading, updateUser } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  if (loading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de votre profil…" /></main>;
  }

  return <ProfileEditor key={user.id} user={user} token={token} updateUser={updateUser} />;
}
