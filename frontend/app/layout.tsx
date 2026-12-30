import type { Metadata } from "next";
import type { ReactNode } from "react";

import { AuthProvider } from "@/components/auth-provider";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "DATA QUEST — Learn Data. Build Intelligence. Level Up.",
    template: "%s · DATA QUEST",
  },
  description: "L’académie interactive et gamifiée pour apprendre la Data, la Data Science et l’Intelligence Artificielle.",
  icons: { icon: "/favicon.svg" },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="fr" suppressHydrationWarning>
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
