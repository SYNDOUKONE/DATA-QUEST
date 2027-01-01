"use client";

import { Award, Flame, Gem, Heart, Loader2, Trophy, UserPlus } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";
import { ChallengeCard } from "@/components/challenge-card";
import { UserAvatar } from "@/components/user-avatar";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { gamificationApi } from "@/lib/gamification-api";
import { cn } from "@/lib/utils";
import type { ChallengeRead, FriendRead, GamificationSummary, LeaderboardResponse } from "@/types";

const periods = [
  { slug: "global", label: "Global" },
  { slug: "weekly", label: "Cette semaine" },
  { slug: "monthly", label: "Ce mois" },
  { slug: "friends", label: "Amis" },
];

export default function LeaderboardPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [period, setPeriod] = useState("global");
  const [leaderboard, setLeaderboard] = useState<LeaderboardResponse | null>(null);
  const [summary, setSummary] = useState<GamificationSummary | null>(null);
  const [challenges, setChallenges] = useState<ChallengeRead[]>([]);
  const [friends, setFriends] = useState<FriendRead[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [friendUsername, setFriendUsername] = useState("");
  const [friendMessage, setFriendMessage] = useState<string | null>(null);
  const [timezone, setTimezone] = useState("UTC");
  const [isListed, setIsListed] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadGamification() {
      try {
        const [summaryData, challengeData, friendData] = await Promise.all([
          gamificationApi.summary(authToken),
          gamificationApi.challenges(authToken),
          gamificationApi.friends(authToken),
        ]);
        if (active) {
          setSummary(summaryData);
          setChallenges(challengeData);
          setFriends(friendData);
          setTimezone(summaryData.timezone);
          setIsListed(summaryData.is_listed);
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger la gamification.");
      }
    }
    void loadGamification();
    return () => {
      active = false;
    };
  }, [token]);

  useEffect(() => {
    if (!token) return;
    const authToken = token;
    let active = true;
    async function loadLeaderboard() {
      try {
        const data = await gamificationApi.leaderboard(authToken, period);
        if (active) setLeaderboard(data);
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger le classement.");
      }
    }
    void loadLeaderboard();
    return () => {
      active = false;
    };
  }, [token, period]);

  async function sendFriendRequest(username: string) {
    if (!token || !username.trim()) return;
    setSaving(true);
    setFriendMessage(null);
    try {
      const friend = await gamificationApi.addFriend(token, username.trim());
      setFriendMessage(
        friend.direction === "incoming"
          ? `${friend.username} vous a envoyé une demande. Acceptez-la pour le rendre ami.`
          : friend.status === "accepted"
            ? `${friend.username} est déjà dans vos amis.`
            : `Demande envoyée à ${friend.username}. Il devra l’accepter.`,
      );
      setFriendUsername("");
      setFriends(await gamificationApi.friends(token));
    } catch (caughtError) {
      setFriendMessage(caughtError instanceof Error ? caughtError.message : "Impossible d’envoyer la demande.");
    } finally {
      setSaving(false);
    }
  }

  async function addFriend(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await sendFriendRequest(friendUsername);
  }

  async function acceptFriend(username: string) {
    if (!token) return;
    setSaving(true);
    setError(null);
    try {
      await gamificationApi.acceptFriend(token, username);
      setFriends(await gamificationApi.friends(token));
      if (period === "friends") {
        setLeaderboard(await gamificationApi.leaderboard(token, period));
      }
      setFriendMessage(`${username} est maintenant dans vos amis.`);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible d’accepter cette demande.");
    } finally {
      setSaving(false);
    }
  }

  async function saveSettings(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    setSaving(true);
    setError(null);
    try {
      await gamificationApi.updateTimezone(token, timezone);
      const updated = await gamificationApi.updatePrivacy(token, isListed);
      setSummary(updated);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible d’enregistrer les réglages.");
    } finally {
      setSaving(false);
    }
  }

  async function recoverHeart() {
    if (!token) return;
    try {
      await gamificationApi.recoverHeart(token);
      setSummary(await gamificationApi.summary(token));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de récupérer un heart.");
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de votre espace…" /></main>;
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <Badge>Phase 3 · Gamification</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Classement & récompenses</h1>
          <p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Gagnez de l’XP, faites des streaks et débloquez des badges en apprenant.</p>
        </div>
        <Trophy className="hidden h-10 w-10 text-brand-600 sm:block" />
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}

      <section className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4" aria-label="Statistiques de gamification">
        <Card><CardHeader><CardDescription>Niveau</CardDescription><CardTitle>{summary ? `${summary.level.level} · ${summary.level.name}` : "—"}</CardTitle></CardHeader><CardContent><Progress value={summary?.level.progress_rate ?? 0} label="Progression du niveau" /></CardContent></Card>
        <Card><CardHeader><CardDescription>Streak actuel</CardDescription><CardTitle className="flex items-center gap-2"><Flame className="h-6 w-6 text-orange-500" />{summary?.current_streak ?? "—"} jour(s)</CardTitle></CardHeader></Card>
        <Card><CardHeader><CardDescription>Hearts</CardDescription><CardTitle className="flex items-center gap-2"><Heart className="h-6 w-6 text-red-500" />{summary?.hearts ?? "—"}/5</CardTitle></CardHeader><CardContent><Button variant="ghost" size="sm" onClick={recoverHeart} disabled={!summary || summary.hearts >= 5 || summary.gems < 20}>Récupérer · 20 gems</Button></CardContent></Card>
        <Card><CardHeader><CardDescription>Gems</CardDescription><CardTitle className="flex items-center gap-2"><Gem className="h-6 w-6 text-blue-500" />{summary?.gems ?? "—"}</CardTitle></CardHeader></Card>
      </section>

      <section className="mt-10">
        <div className="flex items-end justify-between gap-4">
          <div><p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Classements</p><h2 className="mt-2 text-2xl font-black">Qui progresse le plus ?</h2></div>
        </div>
        <div className="mt-5 flex flex-wrap gap-2">
          {periods.map((item) => <Button key={item.slug} variant={period === item.slug ? "primary" : "outline"} size="sm" onClick={() => setPeriod(item.slug)}>{item.label}</Button>)}
        </div>
        <Card className="mt-4">
          <CardContent className="p-0">
            {!leaderboard ? <PageLoader label="Chargement du classement…" /> : leaderboard.entries.length === 0 ? <p className="p-6 text-sm text-slate-500">Aucun apprenant dans cette catégorie pour le moment.</p> : (
              <ol className="divide-y divide-slate-100 dark:divide-slate-800">
                {leaderboard.entries.map((entry) => (
                  <li key={entry.user_id} className="flex items-center gap-2 px-3 py-4 sm:gap-4 sm:px-5">
                    <span className={cn("grid h-9 w-9 shrink-0 place-items-center rounded-2xl text-sm font-black", entry.rank <= 3 ? "bg-brand-100 text-brand-700 dark:bg-brand-900 dark:text-brand-100" : "bg-slate-100 text-slate-500 dark:bg-slate-800")}>{entry.rank}</span>
                    <UserAvatar avatar={entry.avatar} size={40} className="shrink-0" />
                    <div className="min-w-0 flex-1"><p className="truncate font-bold">{entry.username}</p>{entry.user_id === user.id && <p className="text-xs text-brand-600">C’est vous</p>}</div>
                    {entry.user_id !== user.id && <Button variant="ghost" size="sm" className="shrink-0 px-2" disabled={saving} onClick={() => { void sendFriendRequest(entry.username); }} aria-label={`Envoyer une demande d’amitié à ${entry.username}`}><UserPlus className="h-4 w-4" /><span className="hidden sm:inline">Ajouter</span></Button>}
                    <span className="shrink-0 font-black text-brand-600 dark:text-brand-100">{entry.total_xp} XP</span>
                  </li>
                ))}
              </ol>
            )}
          </CardContent>
        </Card>
      </section>

      <section className="mt-10">
        <div><p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Défis quotidiens</p><h2 className="mt-2 text-2xl font-black">Relevez un nouveau défi</h2></div>
        <div className="mt-5 grid gap-4 lg:grid-cols-3">{challenges.map((challenge) => <ChallengeCard key={challenge.id} challenge={challenge} token={token} />)}</div>
      </section>

      <section className="mt-10">
        <div><p className="text-sm font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">Badges</p><h2 className="mt-2 text-2xl font-black">Votre collection</h2></div>
        <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {summary?.badges.map((badge) => (
            <Card key={badge.id} className={cn(!badge.awarded && "opacity-60")}>
              <CardHeader><Award className={cn("h-7 w-7", badge.awarded ? "text-brand-600" : "text-slate-400")} /><CardTitle className="pt-2 text-base">{badge.name}</CardTitle><CardDescription className="leading-6">{badge.description}</CardDescription><Badge className="mt-2 w-fit">{badge.awarded ? "Débloqué" : "À débloquer"}</Badge></CardHeader>
            </Card>
          ))}
        </div>
      </section>

      <section className="mt-10 grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><UserPlus className="h-5 w-5" />Demandes d’amis</CardTitle>
            <CardDescription>Envoyez une demande depuis le classement ou par nom d’utilisateur. L’autre compte doit l’accepter avant d’entrer dans le classement Amis.</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            <form onSubmit={addFriend} className="flex flex-col gap-3 sm:flex-row">
              <Input value={friendUsername} onChange={(event) => setFriendUsername(event.target.value)} placeholder="Nom d’utilisateur" aria-label="Nom d’utilisateur de l’ami" required />
              <Button type="submit" disabled={saving || !friendUsername.trim()}>Envoyer la demande</Button>
            </form>
            {friendMessage && <p className="text-sm text-brand-600">{friendMessage}</p>}
            {friends.length > 0 && (
              <div className="flex flex-col gap-2">
                {friends.map((friend) => (
                  <div key={friend.id} className="flex items-center gap-3 rounded-2xl bg-slate-50 p-3 dark:bg-slate-800">
                    <UserAvatar avatar={friend.avatar} size={36} className="shrink-0" />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-bold">{friend.username}</p>
                      <p className="text-xs text-slate-500">{friend.direction === "incoming" ? "Demande reçue" : friend.direction === "outgoing" ? "En attente d’acceptation" : "Ami accepté"}</p>
                    </div>
                    {friend.direction === "incoming" ? (
                      <Button size="sm" onClick={() => { void acceptFriend(friend.username); }} disabled={saving}>Accepter</Button>
                    ) : (
                      <Badge>{friend.status === "accepted" ? "Ami" : "En attente"}</Badge>
                    )}
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Réglages de progression</CardTitle><CardDescription>Choisissez votre fuseau pour les streaks et votre visibilité dans les classements.</CardDescription></CardHeader>
          <CardContent><form onSubmit={saveSettings} className="flex flex-col gap-4"><label className="flex flex-col gap-2 text-sm font-semibold">Fuseau horaire<Input value={timezone} onChange={(event) => setTimezone(event.target.value)} placeholder="Africa/Abidjan" required /></label><label className="flex items-center gap-3 text-sm font-semibold"><input type="checkbox" checked={isListed} onChange={(event) => setIsListed(event.target.checked)} className="h-4 w-4 accent-brand-600" />Apparaître dans les classements</label><Button type="submit" disabled={saving}>{saving ? <Loader2 className="h-4 w-4 animate-spin" /> : null}Enregistrer</Button></form></CardContent>
        </Card>
      </section>
    </AppShell>
  );
}
