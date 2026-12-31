import type { Avatar, AvatarColor, AvatarStyle } from "@/types";
import { cn } from "@/lib/utils";

export const DEFAULT_AVATAR: Avatar = {
  style: "funny",
  color: "violet",
  accessory: "none",
};

export const AVATAR_STYLE_LABELS: Record<AvatarStyle, string> = {
  funny: "Drôle",
  serious: "Sérieux",
  silly: "Rigolo",
};

export const AVATAR_COLORS: Record<AvatarColor, { main: string; dark: string; soft: string; accent: string }> = {
  violet: { main: "#8b5cf6", dark: "#5b21b6", soft: "#ede9fe", accent: "#fbbf24" },
  blue: { main: "#3b82f6", dark: "#1e40af", soft: "#dbeafe", accent: "#67e8f9" },
  green: { main: "#22c55e", dark: "#166534", soft: "#dcfce7", accent: "#fde68a" },
  orange: { main: "#f97316", dark: "#9a3412", soft: "#ffedd5", accent: "#fef08a" },
  pink: { main: "#ec4899", dark: "#9d174d", soft: "#fce7f3", accent: "#fde68a" },
};

export function UserAvatar({ avatar, size = 64, className }: { avatar?: Avatar; size?: number; className?: string }) {
  const value = avatar ?? DEFAULT_AVATAR;
  const palette = AVATAR_COLORS[value.color] ?? AVATAR_COLORS.violet;
  const style = value.style ?? "funny";
  const accessory = value.accessory ?? "none";

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 96 96"
      className={cn("shrink-0", className)}
      role="img"
      aria-label={`Avatar ${AVATAR_STYLE_LABELS[style] ?? "Drôle"}`}
    >
      <circle cx="48" cy="48" r="46" fill={palette.soft} />
      <path d="M48 20V11" stroke={palette.dark} strokeWidth="4" strokeLinecap="round" />
      <circle cx="48" cy="9" r="4" fill={palette.accent} />
      <rect x="20" y="22" width="56" height="54" rx="18" fill={palette.main} stroke={palette.dark} strokeWidth="3" />
      <rect x="27" y="31" width="42" height="34" rx="12" fill="white" opacity="0.94" />

      {style === "serious" ? (
        <>
          <path d="M35 43h7M54 43h7" stroke={palette.dark} strokeWidth="3" strokeLinecap="round" />
          <path d="M40 57h16" stroke={palette.dark} strokeWidth="3" strokeLinecap="round" />
        </>
      ) : style === "silly" ? (
        <>
          <circle cx="37" cy="43" r="4" fill={palette.dark} />
          <circle cx="59" cy="43" r="2" fill={palette.dark} />
          <path d="M36 55q12 8 24 0" fill="none" stroke={palette.dark} strokeWidth="3" strokeLinecap="round" />
          <path d="M44 60q4 10 8 0" fill="#fb7185" />
        </>
      ) : (
        <>
          <circle cx="38" cy="43" r="3" fill={palette.dark} />
          <circle cx="58" cy="43" r="3" fill={palette.dark} />
          <path d="M35 54q13 14 26 0" fill="none" stroke={palette.dark} strokeWidth="3" strokeLinecap="round" />
        </>
      )}

      {accessory === "glasses" && (
        <g fill="none" stroke={palette.dark} strokeWidth="2.5">
          <rect x="31" y="37" width="14" height="12" rx="5" />
          <rect x="51" y="37" width="14" height="12" rx="5" />
          <path d="M45 42h6M31 41l-6-3M65 41l6-3" />
        </g>
      )}
      {accessory === "hat" && (
        <>
          <path d="M29 25h38L58 10H38z" fill={palette.accent} stroke={palette.dark} strokeWidth="2" />
          <rect x="25" y="23" width="46" height="6" rx="3" fill={palette.dark} />
        </>
      )}
      {accessory === "headphones" && (
        <>
          <path d="M22 48v-6a26 26 0 0 1 52 0v6" fill="none" stroke={palette.dark} strokeWidth="5" />
          <rect x="17" y="43" width="9" height="18" rx="4" fill={palette.accent} stroke={palette.dark} strokeWidth="2" />
          <rect x="70" y="43" width="9" height="18" rx="4" fill={palette.accent} stroke={palette.dark} strokeWidth="2" />
        </>
      )}
    </svg>
  );
}
