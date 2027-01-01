"use client";

import { BarChart3, BookOpen, Megaphone, Plus, Save, ScrollText, ShieldCheck, Users } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";

import { useAuth } from "@/components/auth-provider";
import { AdminAIKeyManager } from "@/components/admin-ai-key-manager";
import { AppShell } from "@/components/app-shell";
import { PageError, PageLoader } from "@/components/page-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { adminApi } from "@/lib/admin-api";
import type {
  AdminAIUsage,
  AdminAnnouncement,
  AdminOverview,
  AdminReport,
  AdminSchool,
  AdminSubscription,
  AdminUser,
  AuditLogEntry,
  RoleName,
} from "@/types";

const roles: RoleName[] = ["student", "instructor", "administrator", "super_admin"];
const tabs = [
  { slug: "overview", label: "Overview", icon: BarChart3 },
  { slug: "users", label: "Utilisateurs", icon: Users },
  { slug: "content", label: "Contenu", icon: BookOpen },
  { slug: "analytics", label: "Analytics", icon: BarChart3 },
  { slug: "audit", label: "Audit & reports", icon: ScrollText },
] as const;

type Tab = (typeof tabs)[number]["slug"];

export default function AdminPage() {
  const { user, token, loading: authLoading } = useAuth();
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("overview");
  const [overview, setOverview] = useState<AdminOverview | null>(null);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [schools, setSchools] = useState<AdminSchool[]>([]);
  const [announcements, setAnnouncements] = useState<AdminAnnouncement[]>([]);
  const [logs, setLogs] = useState<AuditLogEntry[]>([]);
  const [aiUsage, setAiUsage] = useState<AdminAIUsage[]>([]);
  const [subscriptions, setSubscriptions] = useState<AdminSubscription[]>([]);
  const [reports, setReports] = useState<AdminReport[]>([]);
  const [roleDrafts, setRoleDrafts] = useState<Record<number, RoleName>>({});
  const [schoolForm, setSchoolForm] = useState({ slug: "", name: "", description: "" });
  const [announcementForm, setAnnouncementForm] = useState({ title: "", content: "", is_published: false });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const role = user?.role;
  const isAdmin = role === "administrator" || role === "super_admin";
  const isSuperAdmin = role === "super_admin";
  const canContent = role === "instructor" || isAdmin;
  const activeTab: Tab = isAdmin ? tab : "content";

  useEffect(() => {
    if (!authLoading && !user) router.replace("/login");
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!token || !role || !canContent) return;
    const authToken = token;
    let active = true;
    async function loadAdmin() {
      try {
        const schoolData = await adminApi.schools(authToken);
        if (active) setSchools(schoolData);
        if (isAdmin) {
          const [overviewData, userData, announcementData, logData, usageData, subscriptionData, reportData] = await Promise.all([
            adminApi.overview(authToken),
            adminApi.users(authToken),
            adminApi.announcements(authToken),
            adminApi.auditLogs(authToken),
            adminApi.aiUsage(authToken),
            adminApi.subscriptions(authToken),
            adminApi.reports(authToken),
          ]);
          if (active) {
            setOverview(overviewData);
            setUsers(userData);
            setAnnouncements(announcementData);
            setLogs(logData);
            setAiUsage(usageData);
            setSubscriptions(subscriptionData);
            setReports(reportData);
            setRoleDrafts(Object.fromEntries(userData.map((item) => [item.id, item.role])));
          }
        }
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger l’administration.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadAdmin();
    return () => {
      active = false;
    };
  }, [token, role, isAdmin, canContent]);

  async function createSchool(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    setSaving(true);
    setError(null);
    try {
      await adminApi.createSchool(token, schoolForm);
      setSchools(await adminApi.schools(token));
      setSchoolForm({ slug: "", name: "", description: "" });
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de créer l’école.");
    } finally {
      setSaving(false);
    }
  }

  async function createAnnouncement(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token) return;
    setSaving(true);
    setError(null);
    try {
      await adminApi.createAnnouncement(token, announcementForm);
      setAnnouncements(await adminApi.announcements(token));
      setAnnouncementForm({ title: "", content: "", is_published: false });
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de créer l’annonce.");
    } finally {
      setSaving(false);
    }
  }

  async function updateRole(userId: number) {
    if (!token) return;
    const nextRole = roleDrafts[userId];
    if (!nextRole) return;
    setSaving(true);
    setError(null);
    try {
      await adminApi.updateUser(token, userId, nextRole);
      setUsers(await adminApi.users(token));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de modifier le rôle.");
    } finally {
      setSaving(false);
    }
  }

  async function updateReportStatus(reportId: number, status: "open" | "reviewed" | "closed") {
    if (!token) return;
    try {
      await adminApi.updateReport(token, reportId, status);
      setReports(await adminApi.reports(token));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de mettre à jour le report.");
    }
  }

  if (authLoading || !user || !token) {
    return <main className="grid min-h-screen place-items-center bg-slate-50 dark:bg-slate-950"><PageLoader label="Chargement de l’administration…" /></main>;
  }

  if (!canContent) {
    return (
      <AppShell user={user}>
        <Card className="mx-auto mt-12 max-w-xl text-center">
          <CardHeader><ShieldCheck className="mx-auto h-10 w-10 text-brand-600" /><CardTitle className="pt-3">Accès administrateur requis</CardTitle><CardDescription>Votre rôle student ne permet pas d’accéder à cette espace.</CardDescription></CardHeader>
        </Card>
      </AppShell>
    );
  }

  return (
    <AppShell user={user}>
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div><Badge>Phase 6 · Administration</Badge><h1 className="mt-4 text-3xl font-black tracking-tight sm:text-4xl">Console d’administration</h1><p className="mt-3 max-w-2xl leading-7 text-slate-500 dark:text-slate-400">Gérez les utilisateurs, le contenu, les analytics et les audits avec un accès RBAC strict.</p></div>
        <Badge className="w-fit">{role}</Badge>
      </section>

      {error && <div className="mt-6"><PageError message={error} /></div>}

      <nav className="mt-6 flex gap-2 overflow-x-auto pb-2" aria-label="Sections administration">
        {tabs.filter((item) => isAdmin || item.slug === "content").map(({ slug, label, icon: Icon }) => (
          <Button key={slug} variant={activeTab === slug ? "primary" : "outline"} size="sm" onClick={() => setTab(slug)}><Icon className="h-4 w-4" />{label}</Button>
        ))}
      </nav>

      {loading ? <PageLoader label="Chargement des données admin…" /> : (
        <div className="mt-6">
          {activeTab === "overview" && isAdmin && overview && (
            <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
              {[
                ["Utilisateurs", overview.users_count],
                ["Écoles", overview.schools_count],
                ["Leçons", overview.lessons_count],
                ["Subscriptions actives", overview.active_subscriptions],
                ["Tokens IA", overview.ai_tokens_used],
                ["Reports ouverts", overview.open_reports],
              ].map(([label, value]) => <Card key={label}><CardHeader><CardDescription>{label}</CardDescription><CardTitle className="text-3xl">{value}</CardTitle></CardHeader></Card>)}
            </section>
          )}

          {activeTab === "users" && isAdmin && (
            <Card>
              <AdminAIKeyManager users={users} token={token} />
              <CardHeader><CardTitle>Utilisateurs & rôles</CardTitle><CardDescription>Seul un super-administrateur peut modifier les rôles.</CardDescription></CardHeader>
              <CardContent className="overflow-x-auto p-0">
                <table className="w-full min-w-[640px] text-left text-sm">
                  <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-800"><tr><th className="p-4">Utilisateur</th><th className="p-4">E-mail</th><th className="p-4">Rôle</th><th className="p-4">Action</th></tr></thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {users.map((item) => (
                      <tr key={item.id}>
                        <td className="p-4 font-bold">{item.username}</td><td className="p-4">{item.email}</td>
                        <td className="p-4"><select value={roleDrafts[item.id] ?? item.role} onChange={(event) => setRoleDrafts((current) => ({ ...current, [item.id]: event.target.value as RoleName }))} disabled={!isSuperAdmin} className="h-10 rounded-xl border border-slate-300 bg-white px-2 dark:border-slate-700 dark:bg-slate-950">{roles.map((roleName) => <option key={roleName} value={roleName}>{roleName}</option>)}</select></td>
                        <td className="p-4"><Button size="sm" onClick={() => updateRole(item.id)} disabled={!isSuperAdmin || saving}><Save className="h-4 w-4" />Sauver</Button></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </CardContent>
            </Card>
          )}

          {activeTab === "content" && (
            <div className="flex flex-col gap-5">
              <Card>
                <CardHeader><CardTitle className="flex items-center gap-2"><Plus className="h-5 w-5" />Nouvelle école</CardTitle><CardDescription>Créez une école pour enrichir le catalogue.</CardDescription></CardHeader>
                <CardContent><form onSubmit={createSchool} className="grid gap-4 md:grid-cols-3"><Input placeholder="slug-ecole" value={schoolForm.slug} onChange={(event) => setSchoolForm({ ...schoolForm, slug: event.target.value })} required /><Input placeholder="Nom de l’école" value={schoolForm.name} onChange={(event) => setSchoolForm({ ...schoolForm, name: event.target.value })} required /><Input placeholder="Description" value={schoolForm.description} onChange={(event) => setSchoolForm({ ...schoolForm, description: event.target.value })} required /><Button type="submit" disabled={saving} className="md:col-span-3 md:w-fit">Créer l’école</Button></form></CardContent>
              </Card>
              <Card><CardHeader><CardTitle>Écoles</CardTitle></CardHeader><CardContent className="grid gap-3 sm:grid-cols-2">{schools.map((school) => <div key={school.id} className="rounded-2xl bg-slate-50 p-4 dark:bg-slate-800"><p className="font-bold">{school.name}</p><p className="mt-1 text-xs text-slate-500">{school.slug} · {school.position}</p></div>)}</CardContent></Card>
              {isAdmin && <Card><CardHeader><CardTitle className="flex items-center gap-2"><Megaphone className="h-5 w-5" />Annonces</CardTitle><CardDescription>Publiez une annonce pour les apprenants.</CardDescription></CardHeader><CardContent className="flex flex-col gap-5"><form onSubmit={createAnnouncement} className="flex flex-col gap-3"><Input placeholder="Titre" value={announcementForm.title} onChange={(event) => setAnnouncementForm({ ...announcementForm, title: event.target.value })} required /><textarea placeholder="Message" value={announcementForm.content} onChange={(event) => setAnnouncementForm({ ...announcementForm, content: event.target.value })} required rows={3} className="rounded-2xl border border-slate-300 bg-white p-3 text-base dark:border-slate-700 dark:bg-slate-950 sm:text-sm" /><label className="flex items-center gap-2 text-sm font-semibold"><input type="checkbox" checked={announcementForm.is_published} onChange={(event) => setAnnouncementForm({ ...announcementForm, is_published: event.target.checked })} />Publier immédiatement</label><Button type="submit" disabled={saving} className="w-fit">Créer l’annonce</Button></form><div className="flex flex-col gap-2">{announcements.map((announcement) => <div key={announcement.id} className="rounded-2xl bg-slate-50 p-4 dark:bg-slate-800"><p className="font-bold">{announcement.title}</p><p className="mt-1 text-sm text-slate-500">{announcement.content}</p><Badge className="mt-2">{announcement.is_published ? "Publiée" : "Brouillon"}</Badge></div>)}</div></CardContent></Card>}
            </div>
          )}

          {activeTab === "analytics" && isAdmin && (
            <div className="grid gap-5 xl:grid-cols-2">
              <Card><CardHeader><CardTitle>Consommation IA</CardTitle></CardHeader><CardContent className="overflow-x-auto p-0"><table className="w-full min-w-[520px] text-sm"><tbody className="divide-y divide-slate-100 dark:divide-slate-800">{aiUsage.map((item) => <tr key={item.id}><td className="p-4 font-bold">{item.username}</td><td className="p-4">{item.model}</td><td className="p-4">{item.endpoint}</td><td className="p-4 font-black">{item.total_tokens} tokens</td></tr>)}</tbody></table>{aiUsage.length === 0 && <p className="p-4 text-sm text-slate-500">Aucun usage IA.</p>}</CardContent></Card>
              <Card><CardHeader><CardTitle>Subscriptions</CardTitle></CardHeader><CardContent className="overflow-x-auto p-0"><table className="w-full min-w-[520px] text-sm"><tbody className="divide-y divide-slate-100 dark:divide-slate-800">{subscriptions.map((item) => <tr key={item.id}><td className="p-4 font-bold">{item.username}</td><td className="p-4">{item.plan_name}</td><td className="p-4"><Badge>{item.status}</Badge></td><td className="p-4">{new Date(item.current_period_end).toLocaleDateString("fr-FR")}</td></tr>)}</tbody></table>{subscriptions.length === 0 && <p className="p-4 text-sm text-slate-500">Aucune subscription.</p>}</CardContent></Card>
            </div>
          )}

          {activeTab === "audit" && isAdmin && (
            <div className="flex flex-col gap-5">
              <Card><CardHeader><CardTitle>Reports</CardTitle></CardHeader><CardContent className="flex flex-col gap-3">{reports.map((report) => <div key={report.id} className="flex flex-col gap-3 rounded-2xl bg-slate-50 p-4 dark:bg-slate-800 sm:flex-row sm:items-center"><div className="flex-1"><p className="font-bold">{report.username}</p><p className="text-sm text-slate-500">{report.reason}</p></div><select value={report.status} onChange={(event) => updateReportStatus(report.id, event.target.value as "open" | "reviewed" | "closed")} className="h-10 rounded-xl border border-slate-300 bg-white px-2 dark:border-slate-700 dark:bg-slate-950"><option value="open">Ouvert</option><option value="reviewed">Révisé</option><option value="closed">Fermé</option></select></div>)}</CardContent></Card>
              <Card><CardHeader><CardTitle>Audit logs</CardTitle><CardDescription>Actions administratives horodatées.</CardDescription></CardHeader><CardContent className="flex flex-col gap-2">{logs.map((log) => <div key={log.id} className="rounded-2xl border border-slate-100 p-3 text-sm dark:border-slate-800"><div className="flex flex-wrap justify-between gap-2"><span className="font-bold">{log.action}</span><span className="text-xs text-slate-400">{new Date(log.created_at).toLocaleString("fr-FR")}</span></div><p className="mt-1 text-xs text-slate-500">{log.username ?? "Système"} · {log.entity_type} #{log.entity_id}</p></div>)}</CardContent></Card>
            </div>
          )}
        </div>
      )}
    </AppShell>
  );
}
