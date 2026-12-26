"use client";

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";

import {
  apiRequest,
  clearStoredToken,
  getStoredToken,
  setStoredToken,
} from "@/lib/api";
import type { AuthContext, AuthTokenResponse } from "@/types/api";

interface AuthProviderValue {
  context: AuthContext | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: {
    full_name: string;
    email: string;
    password: string;
    organization_name: string;
    industry?: string;
  }) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
}

const AuthReactContext = createContext<AuthProviderValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [context, setContext] = useState<AuthContext | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setContext(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiRequest<AuthContext>("/auth/me");
      setContext(me);
    } catch {
      clearStoredToken();
      setContext(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const login = useCallback(async (email: string, password: string) => {
    const res = await apiRequest<AuthTokenResponse>("/auth/login", {
      method: "POST",
      auth: false,
      body: { email, password },
    });
    setStoredToken(res.access_token);
    setContext({
      user: res.user,
      organization: res.organization,
      role: res.role,
      memberships: res.memberships,
    });
  }, []);

  const register = useCallback(
    async (payload: {
      full_name: string;
      email: string;
      password: string;
      organization_name: string;
      industry?: string;
    }) => {
      const res = await apiRequest<AuthTokenResponse>("/auth/register", {
        method: "POST",
        auth: false,
        body: payload,
      });
      setStoredToken(res.access_token);
      setContext({
        user: res.user,
        organization: res.organization,
        role: res.role,
        memberships: res.memberships,
      });
    },
    []
  );

  const logout = useCallback(async () => {
    try {
      if (getStoredToken()) {
        await apiRequest("/auth/logout", { method: "POST" });
      }
    } catch {
      // Clear local session regardless of server response
    } finally {
      clearStoredToken();
      setContext(null);
    }
  }, []);

  return (
    <AuthReactContext.Provider
      value={{ context, loading, login, register, logout, refresh }}
    >
      {children}
    </AuthReactContext.Provider>
  );
}

export function useAuth(): AuthProviderValue {
  const ctx = useContext(AuthReactContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}
