import { cn } from "@/lib/utils";

export function Logo({ className, compact = false }: { className?: string; compact?: boolean }) {
  return (
    <span className={cn("inline-flex items-center gap-3", className)}>
      <span className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl bg-brand-600 text-sm font-black text-white shadow-soft">
        DQ
      </span>
      <span className={cn("leading-none", compact && "hidden sm:block")}>
        <span className="block text-lg font-black tracking-tight text-slate-900 dark:text-white">DATA QUEST</span>
        <span className="mt-1 block text-[10px] font-bold uppercase tracking-[0.18em] text-brand-600 dark:text-brand-100">
          Data · Science · AI
        </span>
      </span>
    </span>
  );
}
