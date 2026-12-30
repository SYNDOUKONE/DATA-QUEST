import { cn } from "@/lib/utils";

export function QuestyMascot({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 240 240"
      role="img"
      aria-labelledby="questy-title"
      className={cn("h-auto w-full", className)}
    >
      <title id="questy-title">QUESTY, le petit robot explorateur DATA QUEST</title>
      <ellipse cx="120" cy="214" rx="66" ry="12" fill="#ede9fe" />
      <path d="M120 35V18" stroke="#6d28d9" strokeWidth="8" strokeLinecap="round" />
      <circle cx="120" cy="14" r="10" fill="#22c55e" />
      <rect x="48" y="42" width="144" height="112" rx="42" fill="#8b5cf6" />
      <rect x="62" y="56" width="116" height="70" rx="30" fill="#ede9fe" />
      <circle cx="94" cy="88" r="10" fill="#4c1d95" />
      <circle cx="146" cy="88" r="10" fill="#4c1d95" />
      <circle cx="97" cy="84" r="3" fill="white" />
      <circle cx="149" cy="84" r="3" fill="white" />
      <path d="M101 111c12 10 26 10 38 0" fill="none" stroke="#6d28d9" strokeWidth="6" strokeLinecap="round" />
      <rect x="30" y="78" width="22" height="42" rx="11" fill="#7c3aed" />
      <rect x="188" y="78" width="22" height="42" rx="11" fill="#7c3aed" />
      <rect x="72" y="148" width="96" height="54" rx="22" fill="#6d28d9" />
      <circle cx="96" cy="174" r="7" fill="#22c55e" />
      <path d="M116 174h32" stroke="#ede9fe" strokeWidth="7" strokeLinecap="round" />
      <path d="M88 202v12M152 202v12" stroke="#4c1d95" strokeWidth="10" strokeLinecap="round" />
      <path d="m190 28 4 10 10 4-10 4-4 10-4-10-10-4 10-4 4-10z" fill="#3b82f6" />
    </svg>
  );
}
