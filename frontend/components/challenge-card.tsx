"use client";

import { CheckCircle2, Gem, Loader2, Zap } from "lucide-react";
import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { gamificationApi } from "@/lib/gamification-api";
import type { ChallengeClaimResult, ChallengeRead } from "@/types";

export function ChallengeCard({ challenge, token }: { challenge: ChallengeRead; token: string }) {
  const [claiming, setClaiming] = useState(false);
  const [result, setResult] = useState<ChallengeClaimResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const claimed = challenge.claimed || Boolean(result?.claimed);

  async function claim() {
    setClaiming(true);
    setError(null);
    try {
      setResult(await gamificationApi.claimChallenge(token, challenge.slug));
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Impossible de valider le défi.");
    } finally {
      setClaiming(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <Badge className="bg-green-100 text-green-700 dark:bg-green-950 dark:text-green-200">Défi du jour</Badge>
          <span className="text-xs font-bold text-brand-600 dark:text-brand-100">+{challenge.xp_reward} XP · +{challenge.gems_reward} gems</span>
        </div>
        <CardTitle className="pt-2">{challenge.title}</CardTitle>
        <CardDescription className="leading-6">{challenge.description}</CardDescription>
      </CardHeader>
      <CardContent>
        <Button onClick={claim} disabled={claimed || claiming} variant={claimed ? "secondary" : "primary"}>
          {claiming ? <Loader2 className="h-4 w-4 animate-spin" /> : claimed ? <CheckCircle2 className="h-4 w-4" /> : <Zap className="h-4 w-4" />}
          {claimed ? "Défi validé" : "Valider le défi"}
        </Button>
        {result && result.xp_awarded > 0 && (
          <p className="mt-3 flex items-center gap-2 text-sm font-bold text-green-600">
            <Gem className="h-4 w-4" /> +{result.xp_awarded} XP et +{result.gems_awarded} gems
          </p>
        )}
        {error && <p role="alert" className="mt-3 text-sm text-red-600">{error}</p>}
      </CardContent>
    </Card>
  );
}
