"use client";

import type { Session } from "@supabase/supabase-js";
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { apiRequest } from "@/lib/api";
import { DICTIONARIES, LANGUAGE_META, type Dictionary } from "@/lib/i18n";
import { getSupabaseClient, isSupabaseConfigured } from "@/lib/supabase";
import type { Language, Profile } from "@/lib/types";

interface AppContextValue {
  language: Language;
  dir: "ltr" | "rtl";
  setLanguage: (lang: Language) => void;
  t: Dictionary;
  session: Session | null;
  accessToken: string | null;
  profile: Profile | null;
  authLoading: boolean;
  supabaseConfigured: boolean;
  refreshProfile: () => Promise<void>;
  signOut: () => Promise<void>;
}

const AppContext = createContext<AppContextValue | null>(null);

const STORAGE_KEY = "basari_lang";

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<Language>("en");
  const [session, setSession] = useState<Session | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [authLoading, setAuthLoading] = useState<boolean>(true);
  const supabaseConfigured = isSupabaseConfigured();

  useEffect(() => {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved === "en" || saved === "ar-msa" || saved === "ar-eg") {
      setLanguageState(saved);
    }
  }, []);

  useEffect(() => {
    const meta = LANGUAGE_META[language];
    document.documentElement.lang = language === "en" ? "en" : "ar";
    document.documentElement.dir = meta.dir;
    window.localStorage.setItem(STORAGE_KEY, language);
  }, [language]);

  const setLanguage = useCallback((lang: Language) => {
    setLanguageState(lang);
  }, []);

  const refreshProfile = useCallback(async () => {
    const token = session?.access_token;
    if (!token) {
      setProfile(null);
      return;
    }
    try {
      const data = await apiRequest<Profile>("/api/v1/profile", { token });
      setProfile(data);
    } catch {
      // Keep UI resilient if API is momentarily unavailable
    }
  }, [session?.access_token]);

  useEffect(() => {
    const supabase = getSupabaseClient();
    if (!supabase) {
      setAuthLoading(false);
      return;
    }

    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session ?? null);
      setAuthLoading(false);
    });

    const { data: subscription } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession ?? null);
    });

    return () => {
      subscription.subscription.unsubscribe();
    };
  }, []);

  useEffect(() => {
    void refreshProfile();
  }, [refreshProfile]);

  const signOut = useCallback(async () => {
    const supabase = getSupabaseClient();
    if (supabase) {
      await supabase.auth.signOut();
    }
    setSession(null);
    setProfile(null);
  }, []);

  const value = useMemo<AppContextValue>(
    () => ({
      language,
      dir: LANGUAGE_META[language].dir,
      setLanguage,
      t: DICTIONARIES[language],
      session,
      accessToken: session?.access_token ?? null,
      profile,
      authLoading,
      supabaseConfigured,
      refreshProfile,
      signOut,
    }),
    [
      language,
      setLanguage,
      session,
      profile,
      authLoading,
      supabaseConfigured,
      refreshProfile,
      signOut,
    ]
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) {
    throw new Error("useApp must be used inside AppProvider");
  }
  return ctx;
}
