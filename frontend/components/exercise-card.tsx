"use client";

import { CheckCircle2, Loader2, XCircle } from "lucide-react";
import { useState, type FormEvent } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { learningApi } from "@/lib/learning-api";
import { cn } from "@/lib/utils";
import type { ExercisePublic, ExerciseResult, LessonCompleteResult } from "@/types";

export function ExerciseCard({
  exercise,
  token,
  onLessonCompleted,
}: {
  exercise: ExercisePublic;
  token: string;
  onLessonCompleted?: (completion: LessonCompleteResult) => void;
}) {
  const [answer, setAnswer] = useState("");
  const [result, setResult] = useState<ExerciseResult | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function updateAnswer(value: string) {
    setAnswer(value);
    setResult(null);
    setError(null);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!answer.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const nextResult = await learningApi.submitExercise(token, exercise.id, answer);
      setResult(nextResult);
      if (nextResult.lesson_completion) {
        onLessonCompleted?.(nextResult.lesson_completion);
      }
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "La correction a échoué.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-start justify-between gap-3">
          <Badge>Exercice {exercise.position}</Badge>
          <span className="text-xs font-semibold text-brand-600 dark:text-brand-100">+{exercise.xp_reward} XP</span>
        </div>
        <CardTitle className="pt-2 leading-6">{exercise.prompt}</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="flex flex-col gap-5">
          {exercise.options ? (
            <div className="grid gap-2" role="radiogroup" aria-label={`Réponses pour l’exercice ${exercise.position}`}>
              {exercise.options.map((option) => (
                <label
                  key={option}
                  className={cn(
                    "flex cursor-pointer items-center gap-3 rounded-2xl border border-slate-200 px-4 py-3 text-sm transition hover:border-brand-500 dark:border-slate-700",
                    answer === option && "border-brand-600 bg-brand-50 dark:bg-brand-900",
                  )}
                >
                  <input
                    type="radio"
                    name={`exercise-${exercise.id}`}
                    value={option}
                    checked={answer === option}
                    onChange={(event) => updateAnswer(event.target.value)}
                    className="h-4 w-4 accent-brand-600"
                  />
                  {option}
                </label>
              ))}
            </div>
          ) : (
            <Input
              value={answer}
              onChange={(event) => updateAnswer(event.target.value)}
              placeholder="Écrivez votre réponse"
              aria-label={`Réponse pour l’exercice ${exercise.position}`}
              required
            />
          )}
          {error && <p role="alert" className="text-sm text-red-600 dark:text-red-300">{error}</p>}
          <Button type="submit" disabled={!answer.trim() || submitting} className="self-start">
            {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
            {submitting ? "Correction…" : "Valider ma réponse"}
          </Button>
        </form>

        {result && (
          <div
            className={cn(
              "mt-5 rounded-2xl p-4 text-sm",
              result.is_correct
                ? "bg-green-50 text-green-800 dark:bg-green-950 dark:text-green-200"
                : "bg-amber-50 text-amber-800 dark:bg-amber-950 dark:text-amber-200",
            )}
            aria-live="polite"
          >
            <div className="flex items-center gap-2 font-bold">
              {result.is_correct ? <CheckCircle2 className="h-5 w-5" /> : <XCircle className="h-5 w-5" />}
              {result.is_correct ? "Bonne réponse !" : "Pas encore, réessayez."}
            </div>
            <p className="mt-2">Correction : <strong>{result.correct_answer}</strong></p>
            <p className="mt-2 leading-6">{result.explanation}</p>
            {result.xp_awarded > 0 && <p className="mt-2 font-bold">+{result.xp_awarded} XP gagnés</p>}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
