import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import { AuthProvider } from "@/components/auth-provider";
import { PwaRegister } from "@/components/pwa-register";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "DATA QUEST — Learn Data. Build Intelligence. Level Up.",
    template: "%s · DATA QUEST",
  },
  description: "L’académie interactive et gamifiée pour apprendre la Data, la Data Science et l’Intelligence Artificielle.",
  manifest: "/manifest.webmanifest",
  appleWebApp: {
    capable: true,
    title: "DATA QUEST",
    statusBarStyle: "default",
  },
  icons: {
    icon: ["/favicon.svg", "/icons/icon-192.png"],
    apple: "/icons/icon-192.png",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
  themeColor: "#7c3aed",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="fr" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `try{if(localStorage.getItem("dataquest_theme")==="dark"||(!localStorage.getItem("dataquest_theme")&&window.matchMedia("(prefers-color-scheme: dark)").matches)){document.documentElement.classList.add("dark")}}catch{}`,
          }}
        />
      </head>
      <body>
        <PwaRegister />
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
