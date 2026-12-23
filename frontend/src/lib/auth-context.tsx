"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiFetch, clearTokens, getAccessToken, getRefreshToken, saveTokens } from "./api";

export interface StudentProfile {
  grade_id?: number;
  preferred_textbook: "KNTT" | "CTST" | "CD";
  total_xp: number;
  weekly_xp: number;
  level: number;
  star_balance: number;
  current_streak: number;
  longest_streak: number;
  equipped_hat_key?: string | null;
  equipped_glasses_key?: string | null;
  equipped_outfit_key?: string | null;
  equipped_frame_key?: string | null;
}

export interface AuthUser {
  id: string;
  role: "student" | "parent" | "admin";
  username?: string | null;
  email?: string | null;
  full_name: string;
  avatar_url?: string | null;
  is_active: boolean;
  student_profile?: StudentProfile | null;
}

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  refreshUser: () => Promise<AuthUser | null>;
  login: (identifier: string, password: string) => Promise<AuthUser>;
  registerStudent: (payload: {
    username: string;
    password: string;
    full_name: string;
    preferred_textbook: "KNTT" | "CTST" | "CD";
  }) => Promise<AuthUser>;
  registerParent: (payload: {
    email: string;
    password: string;
    full_name: string;
  }) => Promise<AuthUser>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const token = getAccessToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return null;
    }
    try {
      const me = await apiFetch<AuthUser>("/auth/me");
      setUser(me);
      setLoading(false);
      return me;
    } catch {
      clearTokens();
      setUser(null);
      setLoading(false);
      return null;
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (identifier: string, password: string) => {
    const data = await apiFetch<{ access_token: string; refresh_token: string; user: AuthUser }>(
      "/auth/login",
      {
        method: "POST",
        body: JSON.stringify({ identifier, password }),
      },
      false
    );
    saveTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    return data.user;
  };

  const registerStudent = async (payload: {
    username: string;
    password: string;
    full_name: string;
    preferred_textbook: "KNTT" | "CTST" | "CD";
  }) => {
    const data = await apiFetch<{ access_token: string; refresh_token: string; user: AuthUser }>(
      "/auth/register/student",
      { method: "POST", body: JSON.stringify(payload) },
      false
    );
    saveTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    return data.user;
  };

  const registerParent = async (payload: { email: string; password: string; full_name: string }) => {
    const data = await apiFetch<{ access_token: string; refresh_token: string; user: AuthUser }>(
      "/auth/register/parent",
      { method: "POST", body: JSON.stringify(payload) },
      false
    );
    saveTokens(data.access_token, data.refresh_token);
    setUser(data.user);
    return data.user;
  };

  const logout = async () => {
    const refresh = getRefreshToken();
    if (refresh) {
      await apiFetch("/auth/logout", {
        method: "POST",
        body: JSON.stringify({ refresh_token: refresh }),
      }).catch(() => {});
    }
    clearTokens();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, refreshUser, login, registerStudent, registerParent, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}

export function defaultRouteForRole(role: string): string {
  if (role === "parent") return "/phu-huynh";
  if (role === "admin") return "/admin";
  return "/hoc";
}
