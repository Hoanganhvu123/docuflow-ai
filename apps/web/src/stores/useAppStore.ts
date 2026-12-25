import { create } from "zustand";
import type { AuthSession } from "@docuflow-ai/shared-schemas";

const SESSION_KEY = "docuflow_session";

function loadSession(): AuthSession | null {
  try {
    const raw = localStorage.getItem(SESSION_KEY);
    return raw ? (JSON.parse(raw) as AuthSession) : null;
  } catch {
    return null;
  }
}

interface AppState {
  locale: "en" | "vi";
  notice: string | null;
  error: string | null;
  session: AuthSession | null;
  setLocale: (locale: "en" | "vi") => void;
  toggleLocale: () => void;
  flash: (msg: string) => void;
  setError: (msg: string | null) => void;
  setSession: (session: AuthSession | null) => void;
}

export const useAppStore = create<AppState>((set) => ({
  locale: "en",
  notice: null,
  error: null,
  session: loadSession(),
  setLocale: (locale) => set({ locale }),
  toggleLocale: () => set((s) => ({ locale: s.locale === "en" ? "vi" : "en" })),
  flash: (msg) => {
    set({ notice: msg, error: null });
    window.setTimeout(() => {
      set((s) => (s.notice === msg ? { notice: null } : s));
    }, 3500);
  },
  setError: (msg) => set({ error: msg }),
  setSession: (session) => {
    if (session) localStorage.setItem(SESSION_KEY, JSON.stringify(session));
    else localStorage.removeItem(SESSION_KEY);
    set({ session });
  },
}));
