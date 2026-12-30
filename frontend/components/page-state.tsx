import { Loader2 } from "lucide-react";

export function PageLoader({ label = "Chargement…" }: { label?: string }) {
  return (
    <div className="flex min-h-64 items-center justify-center gap-3 text-sm font-semibold text-brand-600 dark:text-brand-100">
      <Loader2 className="h-5 w-5 animate-spin" />
      {label}
    </div>
  );
}

export function PageError({ message }: { message: string }) {
  return (
    <div role="alert" className="rounded-3xl bg-red-50 p-6 text-sm text-red-700 dark:bg-red-950 dark:text-red-200">
      {message}
    </div>
  );
}
