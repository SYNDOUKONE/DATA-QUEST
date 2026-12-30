import { cn } from "@/lib/utils";

export function Progress({
  value,
  className,
  label,
}: {
  value: number;
  className?: string;
  label: string;
}) {
  const normalizedValue = Math.min(100, Math.max(0, value));
  return (
    <div
      className={cn("h-3 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800", className)}
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={normalizedValue}
    >
      <div
        className="h-full rounded-full bg-gradient-to-r from-brand-600 to-success transition-all"
        style={{ width: `${normalizedValue}%` }}
      />
    </div>
  );
}
