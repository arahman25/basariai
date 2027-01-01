"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { apiRequest } from "@/lib/api";
import type { AIProvider, CredentialStatusOut, Language } from "@/lib/types";

const PROVIDERS: Array<{ id: AIProvider; label: string; placeholder: string }> = [
  { id: "openai", label: "OpenAI (Default)", placeholder: "sk-..." },
  { id: "gemini", label: "Google Gemini (Optional)", placeholder: "AIza..." },
];

export default function SettingsPage() {
  const { t, accessToken, authLoading, profile, language, setLanguage, refreshProfile } = useApp();
  const [displayName, setDisplayName] = useState("");
  const [preferredLang, setPreferredLang] = useState<Language>(language);
  const [creds, setCreds] = useState<Record<AIProvider, CredentialStatusOut | null>>({
    openai: null,
    gemini: null,
  });
  const [keyInputs, setKeyInputs] = useState<Record<AIProvider, string>>({
    openai: "",
    gemini: "",
  });
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingProvider, setSavingProvider] = useState<AIProvider | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    if (profile) {
      setDisplayName(profile.display_name);
      setPreferredLang(profile.preferred_language);
    }
  }, [profile]);

  useEffect(() => {
    if (!accessToken) return;
    apiRequest<CredentialStatusOut[]>("/api/v1/credentials", { token: accessToken })
      .then((rows) => {
        const next: Record<AIProvider, CredentialStatusOut | null> = { openai: null, gemini: null };
        for (const row of rows) {
          next[row.provider] = row;
        }
        setCreds(next);
      })
      .catch(() => null);
  }, [accessToken]);

  async function handleProfileSave(event: FormEvent) {
    event.preventDefault();
    if (!accessToken) return;
    setSavingProfile(true);
    setMsg(null);
    setErr(null);
    try {
      await apiRequest("/api/v1/profile", {
        method: "PATCH",
        token: accessToken,
        body: { display_name: displayName, preferred_language: preferredLang },
      });
      setLanguage(preferredLang);
      await refreshProfile();
      setMsg(t.settings.profileSaved);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setSavingProfile(false);
    }
  }

  async function handleKeySave(provider: AIProvider, event: FormEvent) {
    event.preventDefault();
    const rawKey = keyInputs[provider].trim();
    if (!accessToken || !rawKey) return;
    setSavingProvider(provider);
    setMsg(null);
    setErr(null);
    try {
      const updated = await apiRequest<CredentialStatusOut>(`/api/v1/credentials/${provider}`, {
        method: "PUT",
        token: accessToken,
        body: { api_key: rawKey },
      });
      setCreds((prev) => ({ ...prev, [provider]: updated }));
      setKeyInputs((prev) => ({ ...prev, [provider]: "" }));
      setMsg(`${provider.toUpperCase()}: ${t.settings.keySaved}`);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setSavingProvider(null);
    }
  }

  async function handleKeyRevoke(provider: AIProvider) {
    if (!accessToken) return;
    setSavingProvider(provider);
    setMsg(null);
    setErr(null);
    try {
      const updated = await apiRequest<CredentialStatusOut>(`/api/v1/credentials/${provider}`, {
        method: "DELETE",
        token: accessToken,
      });
      setCreds((prev) => ({ ...prev, [provider]: updated }));
      setMsg(`${provider.toUpperCase()}: ${t.settings.keyRevoked}`);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setSavingProvider(null);
    }
  }

  if (authLoading) {
    return (
      <AppShell>
        <p className="muted">{t.common.loading}</p>
      </AppShell>
    );
  }

  if (!accessToken) {
    return (
      <AppShell>
        <section className="card">
          <p>{t.common.authRequired}</p>
          <Link href="/auth" className="btn btn-primary btn-sm">
            {t.signIn}
          </Link>
        </section>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="page-header">
        <h1>{t.settings.title}</h1>
      </div>

      {err && <div className="alert alert-error">{err}</div>}
      {msg && <div className="alert alert-success">{msg}</div>}

      <section className="card" style={{ marginBottom: "1.25rem" }}>
        <h2>{t.settings.profileTitle}</h2>
        <form className="grid-2" onSubmit={handleProfileSave}>
          <div className="field">
            <label htmlFor="profileName">{t.settings.displayName}</label>
            <input
              id="profileName"
              className="input"
              type="text"
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              maxLength={120}
            />
          </div>

          <div className="field">
            <label htmlFor="profileLang">{t.settings.preferredLanguage}</label>
            <select
              id="profileLang"
              className="select"
              value={preferredLang}
              onChange={(e) => setPreferredLang(e.target.value as Language)}
            >
              <option value="en">English (LTR)</option>
              <option value="ar-msa">العربية الفصحى (RTL)</option>
              <option value="ar-eg">العامية المصرية (RTL)</option>
            </select>
          </div>

          <div>
            <button type="submit" className="btn btn-primary" disabled={savingProfile}>
              {savingProfile ? t.common.loading : t.settings.saveProfile}
            </button>
          </div>
        </form>
      </section>

      <section className="card">
        <h2>{t.settings.byokTitle}</h2>
        <p className="muted" style={{ marginBottom: "1.25rem" }}>
          {t.settings.byokDesc}
        </p>

        <div className="grid-2">
          {PROVIDERS.map(({ id, label, placeholder }) => {
            const cred = creds[id];
            const hasKey = Boolean(cred?.configured && cred.status === "valid");
            const busy = savingProvider === id;
            return (
              <article key={id} className="variation-card">
                <h3>{label}</h3>
                <div className={hasKey ? "alert alert-success" : "alert alert-warn"}>
                  {hasKey
                    ? `${t.settings.keyStatusValid} ••••${cred?.key_last4}`
                    : t.settings.keyStatusMissing}
                </div>
                <form className="form-stack" onSubmit={(e) => handleKeySave(id, e)}>
                  <div className="field">
                    <label htmlFor={`key-${id}`}>{t.settings.keyInputLabel}</label>
                    <input
                      id={`key-${id}`}
                      className="input"
                      type="password"
                      autoComplete="off"
                      placeholder={placeholder}
                      value={keyInputs[id]}
                      onChange={(e) =>
                        setKeyInputs((prev) => ({ ...prev, [id]: e.target.value }))
                      }
                      required
                    />
                  </div>
                  <div className="actions-row">
                    <button type="submit" className="btn btn-primary btn-sm" disabled={busy}>
                      {busy ? t.common.loading : t.settings.validateAndSave}
                    </button>
                    {hasKey && (
                      <button
                        type="button"
                        className="btn btn-danger btn-sm"
                        disabled={busy}
                        onClick={() => handleKeyRevoke(id)}
                      >
                        {t.settings.revokeKey}
                      </button>
                    )}
                  </div>
                </form>
              </article>
            );
          })}
        </div>
      </section>
    </AppShell>
  );
}
