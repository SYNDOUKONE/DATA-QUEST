import { HTMLAttributes } from "react";

import { cn } from "@/lib/utils";

export function badgeStyles(className?: string) {
  return cn(
    "inline-flex items-center rounded-full bg-brand-100 px-3 py-1 text-xs font-semibold text-brand-700 dark:bg-brand-900 dark:text-brand-100",
    className,
  );
}

export function Badge({ className, ...props }: HTMLAttributes<HTMLSpanElement>) {
  return <span className={badgeStyles(className)} {...props} />;
}
