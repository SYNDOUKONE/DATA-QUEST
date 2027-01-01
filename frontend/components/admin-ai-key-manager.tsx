"use client";

import { KeyRound, Loader2, Save, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { adminApi } from "@/lib/admin-api";
import type { AdminAIKeyStatus, AdminUser } from "@/types";

export function AdminAIKeyManager({ users, token }: { users: AdminUser[]; token: string }) {
  const [statuses, setStatuses] = useState<Record<number, AdminAIKeyStatus>>({});
  const [drafts, setDrafts] = useState<Record<number, string>>({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function loadStatuses() {
      try {
        const data = await adminApi.aiKeys(token);
        if (active) setStatuses(Object.fromEntries(data.map((item) => [item.user_id, item])));
      } catch (caughtError) {
        if (active) setError(caughtError instanceof Error ? caughtError.message : "Impossible de charger les clés IA.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadStatuses();
    return () => {
      active = false;
    };
  }, [token]);

  function updateStatus(updated: AdminAIKeyStatus) {
    setStatuses((current) => ({ ...current, [updated.user_id]: updated }));
  }

  async function saveKey(userId: number) {
    const apiKey = drafts[userId]?.trim();
    if (!apiKey) return;
    setSaving(userId);
    setError(null);
    try {
      updateStatus(await adminApi.saveAIKey(token, userId, apiKey));
      setDrafts((current) => ({ ...current, [userId]: "" }));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible d’enregistrer la clé.");
    } finally {
      setSaving(null);
    }
  }

  async function deleteKey(userId: number) {
    if (!window.confirm("Supprimer la clé IA de ce compte ?")) return;
    setSaving(userId);
    setError(null);
    try {
      updateStatus(await adminApi.deleteAIKey(token, userId));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de supprimer la clé.");
    } finally {
      setSaving(null);
    }
  }

  return (
    <div className="border-b border-slate-200 p-4 dark:border-slate-800">
      <div className="flex items-center gap-2">
        <KeyRound className="h-5 w-5 text-brand-600" />
        <h2 className="font-black">Clés Mistral des comptes</h2>
      </div>
      <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">Les clés de compte sont optionnelles et chiffrées. Si `MISTRAL_API_KEY` n’est pas configurée, une clé de compte valide peut être utilisée ; les quotas restent distincts pour chaque client.</p>
      {error && <p role="alert" className="mt-3 text-sm text-red-600 dark:text-red-300">{error}</p>}
      {loading ? <p className="mt-4 text-sm text-slate-500">Chargement des statuts…</p> : (
        <div className="mt-4 flex flex-col gap-3">
          {users.map((user) => {
            const status = statuses[user.id];
            const configured = status?.configured ?? false;
            return (
              <div key={user.id} className="grid gap-3 rounded-2xl bg-slate-50 p-3 dark:bg-slate-800 md:grid-cols-[1fr_1fr_auto] md:items-center">
                <div>
                  <p className="font-bold">{user.username}</p>
                  <p className="text-xs text-slate-500">{user.email}</p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge>{configured ? "Configurée" : "Non configurée"}</Badge>
                  <Input
                    type="password"
                    value={drafts[user.id] ?? ""}
                    onChange={(event) => setDrafts((current) => ({ ...current, [user.id]: event.target.value }))}
                    placeholder="Nouvelle clé Mistral"
                    autoComplete="off"
                    aria-label={`Nouvelle clé Mistral pour ${user.username}`}
                  />
                </div>
                <div className="flex gap-2">
                  <Button size="sm" onClick={() => { void saveKey(user.id); }} disabled={saving === user.id || !drafts[user.id]?.trim()}>
                    {saving === user.id ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
                    Enregistrer
                  </Button>
                  <Button size="sm" variant="outline" onClick={() => { void deleteKey(user.id); }} disabled={saving === user.id || !configured}>
                    <Trash2 className="h-4 w-4" />
                    Supprimer
                  </Button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
