"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { getSupabaseClient } from "@/lib/supabase";

type Mode = "signin" | "signup" | "reset";

export default function AuthPage() {
  const { t, supabaseConfigured } = useApp();
  const router = useRouter();
  const [mode, setMode] = useState<Mode>("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setNotice(null);
    const supabase = getSupabaseClient();
    if (!supabase) {
      setError(t.auth.notConfigured);
      return;
    }

    setLoading(true);
    try {
      if (mode === "signin") {
        const { error: err } = await supabase.auth.signInWithPassword({ email, password });
        if (err) throw err;
        router.push("/dashboard");
      } else if (mode === "signup") {
        const { error: err } = await supabase.auth.signUp({
          email,
          password,
          options: { data: { display_name: displayName.trim() } },
        });
        if (err) throw err;
        setNotice(t.auth.checkEmail);
      } else {
        const { error: err } = await supabase.auth.resetPasswordForEmail(email, {
          redirectTo: `${window.location.origin}/auth`,
        });
        if (err) throw err;
        setNotice(t.auth.checkEmail);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <section className="card auth-box">
        <h1>
          {mode === "signin"
            ? t.auth.title
            : mode === "signup"
              ? t.signUp
              : t.resetPassword}
        </h1>

        {!supabaseConfigured && <div className="alert alert-warn">{t.auth.notConfigured}</div>}
        {error && <div className="alert alert-error">{error}</div>}
        {notice && <div className="alert alert-success">{notice}</div>}

        <form className="form-stack" onSubmit={handleSubmit}>
          {mode === "signup" && (
            <div className="field">
              <label htmlFor="displayName">{t.auth.displayName}</label>
              <input
                id="displayName"
                className="input"
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                required
              />
            </div>
          )}

          <div className="field">
            <label htmlFor="email">{t.auth.email}</label>
            <input
              id="email"
              className="input"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          {mode !== "reset" && (
            <div className="field">
              <label htmlFor="password">{t.auth.password}</label>
              <input
                id="password"
                className="input"
                type="password"
                autoComplete={mode === "signin" ? "current-password" : "new-password"}
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
          )}

          <button type="submit" className="btn btn-primary" disabled={loading || !supabaseConfigured}>
            {loading
              ? t.common.loading
              : mode === "signin"
                ? t.auth.submitSignIn
                : mode === "signup"
                  ? t.auth.submitSignUp
                  : t.auth.submitReset}
          </button>
        </form>

        <hr className="divider" />

        <div className="actions-row">
          {mode === "signin" && (
            <>
              <button type="button" className="link-btn" onClick={() => setMode("signup")}>
                {t.auth.needAccount}
              </button>
              <button type="button" className="link-btn" onClick={() => setMode("reset")}>
                {t.auth.forgotPassword}
              </button>
            </>
          )}
          {mode === "signup" && (
            <button type="button" className="link-btn" onClick={() => setMode("signin")}>
              {t.auth.haveAccount}
            </button>
          )}
          {mode === "reset" && (
            <button type="button" className="link-btn" onClick={() => setMode("signin")}>
              {t.auth.backToSignIn}
            </button>
          )}
        </div>
      </section>
    </AppShell>
  );
}
