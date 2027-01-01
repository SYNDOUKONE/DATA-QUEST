"use client";

import { useEffect, useRef, useState } from "react";

import { apiFetch } from "@/lib/api";

const GOOGLE_GSI_URL = "https://accounts.google.com/gsi/client";
const BUILD_TIME_GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID?.trim() || null;

interface GoogleAccountsId {
  initialize: (config: {
    client_id: string;
    ux_mode?: "popup" | "redirect";
    callback: (response: { credential?: string }) => void;
  }) => void;
  renderButton: (
    parent: HTMLElement,
    options: {
      theme?: "outline" | "filled_blue" | "filled_black";
      size?: "large" | "medium" | "small";
      text?: "signin_with" | "signup_with" | "continue_with";
      shape?: "rectangular" | "pill";
      width?: number;
      locale?: string;
    },
  ) => void;
}

declare global {
  interface Window {
    google?: {
      accounts?: {
        id?: GoogleAccountsId;
      };
    };
  }
}

export function GoogleAuthButton({
  onCredential,
  onError,
  disabled,
}: {
  onCredential: (credential: string) => Promise<void>;
  onError: (message: string) => void;
  disabled?: boolean;
}) {
  const [clientId, setClientId] = useState<string | null>(BUILD_TIME_GOOGLE_CLIENT_ID);
  const buttonRef = useRef<HTMLDivElement | null>(null);
  const onCredentialRef = useRef(onCredential);
  const onErrorRef = useRef(onError);

  useEffect(() => {
    onCredentialRef.current = onCredential;
    onErrorRef.current = onError;
  }, [onCredential, onError]);

  useEffect(() => {
    if (clientId) return;
    let active = true;
    void apiFetch<{ google_client_id: string | null }>("/auth/config")
      .then((config) => {
        if (active && config.google_client_id) {
          setClientId(config.google_client_id);
        }
      })
      .catch(() => {
        // Ignore silently if auth config cannot be loaded
      });
    return () => {
      active = false;
    };
  }, [clientId]);

  useEffect(() => {
    if (!clientId || !buttonRef.current) return;

    const activeClientId = clientId;
    let active = true;

    function initButton() {
      const id = window.google?.accounts?.id;
      if (!active || !id || !buttonRef.current) return;
      id.initialize({
        client_id: activeClientId,
        ux_mode: "popup",
        callback: (response) => {
          if (!response.credential) {
            onErrorRef.current("Google n'a pas retourné d'identifiant valide.");
            return;
          }
          void onCredentialRef.current(response.credential).catch((error: unknown) => {
            onErrorRef.current(error instanceof Error ? error.message : "Connexion Google impossible.");
          });
        },
      });
      buttonRef.current.innerHTML = "";
      id.renderButton(buttonRef.current, {
        theme: "outline",
        size: "large",
        text: "continue_with",
        shape: "pill",
        width: 320,
        locale: "fr",
      });
    }

    const existing = document.querySelector<HTMLScriptElement>(`script[src="${GOOGLE_GSI_URL}"]`);
    if (existing) {
      if (window.google?.accounts?.id) {
        initButton();
      } else {
        existing.addEventListener("load", initButton, { once: true });
      }
      return () => {
        active = false;
      };
    }

    const script = document.createElement("script");
    script.src = GOOGLE_GSI_URL;
    script.async = true;
    script.defer = true;
    script.onload = initButton;
    script.onerror = () => {
      if (active) onErrorRef.current("Impossible de charger Google Sign-In.");
    };
    document.head.appendChild(script);

    return () => {
      active = false;
    };
  }, [clientId]);

  if (!clientId) return null;

  return (
    <div className={disabled ? "pointer-events-none opacity-60" : undefined}>
      <div className="my-5 flex items-center gap-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
        <span className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
        ou
        <span className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
      </div>
      <div ref={buttonRef} className="flex min-h-[44px] justify-center" aria-label="Continuer avec Google" />
    </div>
  );
}
