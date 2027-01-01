"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { ApiError, apiFetch } from "@/lib/api";
import type { LoginResponse, RegisterCredentials, User, UserCredentials } from "@/types";

const TOKEN_KEY = "dataquest_token";

type AuthContextValue = {
  user: User | null;
  token: string | null;
  loading: boolean;
  login: (credentials: UserCredentials) => Promise<void>;
  loginWithGoogle: (credential: string) => Promise<void>;
  register: (credentials: RegisterCredentials) => Promise<void>;
  logout: () => void;
  updateUser: (user: User) => void;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const logout = useCallback(() => {
    window.localStorage.removeItem(TOKEN_KEY);
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      await Promise.resolve();
      if (!active) return;

      const storedToken = window.localStorage.getItem(TOKEN_KEY);
      if (!storedToken) {
        setLoading(false);
        return;
      }

      try {
        const currentUser = await apiFetch<User>("/auth/me", { token: storedToken });
        if (!active) return;
        setToken(storedToken);
        setUser(currentUser);
      } catch (error) {
        if (active && error instanceof ApiError && (error.status === 401 || error.status === 403)) {
          logout();
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    void restoreSession();
    return () => {
      active = false;
    };
  }, [logout]);

  const login = useCallback(async (credentials: UserCredentials) => {
    const response = await apiFetch<LoginResponse>("/auth/login", {
      method: "POST",
      body: credentials,
    });
    window.localStorage.setItem(TOKEN_KEY, response.access_token);
    setToken(response.access_token);
    setUser(response.user);
  }, []);

  const loginWithGoogle = useCallback(async (credential: string) => {
    const response = await apiFetch<LoginResponse>("/auth/google", {
      method: "POST",
      body: { credential },
    });
    window.localStorage.setItem(TOKEN_KEY, response.access_token);
    setToken(response.access_token);
    setUser(response.user);
  }, []);

  const register = useCallback(
    async (credentials: RegisterCredentials) => {
      await apiFetch<User>("/auth/register", { method: "POST", body: credentials });
      await login({ email: credentials.email, password: credentials.password });
    },
    [login],
  );

  const updateUser = useCallback((nextUser: User) => setUser(nextUser), []);

  const value = useMemo(
    () => ({ user, token, loading, login, loginWithGoogle, register, logout, updateUser }),
    [user, token, loading, login, loginWithGoogle, register, logout, updateUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
