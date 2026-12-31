"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { apiRequest } from "@/lib/api";
import type { CredentialStatusOut, Language } from "@/lib/types";

export default function SettingsPage() {
  const { t, accessToken, authLoading, profile, language, setLanguage, refreshProfile } = useApp();
  const [displayName, setDisplayName] = useState("");
  const [preferredLang, setPreferredLang] = useState<Language>(language);
  const [cred, setCred] = useState<CredentialStatusOut | null>(null);
  const [apiKeyInput, setApiKeyInput] = useState("");
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingKey, setSavingKey] = useState(false);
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
    apiRequest<CredentialStatusOut>("/api/v1/credentials/gemini", { token: accessToken })
      .then(setCred)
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

  async function handleKeySave(event: FormEvent) {
    event.preventDefault();
    if (!accessToken || !apiKeyInput.trim()) return;
    setSavingKey(true);
    setMsg(null);
    setErr(null);
    try {
      const updated = await apiRequest<CredentialStatusOut>("/api/v1/credentials/gemini", {
        method: "PUT",
        token: accessToken,
        body: { api_key: apiKeyInput.trim() },
      });
      setCred(updated);
      setApiKeyInput("");
      setMsg(t.settings.keySaved);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setSavingKey(false);
    }
  }

  async function handleKeyRevoke() {
    if (!accessToken) return;
    setSavingKey(true);
    setMsg(null);
    setErr(null);
    try {
      const updated = await apiRequest<CredentialStatusOut>("/api/v1/credentials/gemini", {
        method: "DELETE",
        token: accessToken,
      });
      setCred(updated);
      setMsg(t.settings.keyRevoked);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setSavingKey(false);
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

  const hasKey = Boolean(cred?.configured && cred.status === "valid");

  return (
    <AppShell>
      <div className="page-header">
        <h1>{t.settings.title}</h1>
      </div>

      {err && <div className="alert alert-error">{err}</div>}
      {msg && <div className="alert alert-success">{msg}</div>}

      <div className="grid-2">
        <section className="card">
          <h2>{t.settings.profileTitle}</h2>
          <form className="form-stack" onSubmit={handleProfileSave}>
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

            <button type="submit" className="btn btn-primary" disabled={savingProfile}>
              {savingProfile ? t.common.loading : t.settings.saveProfile}
            </button>
          </form>
        </section>

        <section className="card">
          <h2>{t.settings.byokTitle}</h2>
          <p className="muted" style={{ marginBottom: "1rem" }}>
            {t.settings.byokDesc}
          </p>

          <div className={hasKey ? "alert alert-success" : "alert alert-warn"}>
            {hasKey
              ? `${t.settings.keyStatusValid} ••••${cred?.key_last4}`
              : t.settings.keyStatusMissing}
          </div>

          <form className="form-stack" onSubmit={handleKeySave}>
            <div className="field">
              <label htmlFor="geminiKey">{t.settings.keyInputLabel}</label>
              <input
                id="geminiKey"
                className="input"
                type="password"
                autoComplete="off"
                placeholder={t.settings.keyPlaceholder}
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
                required
              />
            </div>
            <div className="actions-row">
              <button type="submit" className="btn btn-primary" disabled={savingKey}>
                {savingKey ? t.common.loading : t.settings.validateAndSave}
              </button>
              {hasKey && (
                <button
                  type="button"
                  className="btn btn-danger"
                  disabled={savingKey}
                  onClick={handleKeyRevoke}
                >
                  {t.settings.revokeKey}
                </button>
              )}
            </div>
          </form>
        </section>
      </div>
    </AppShell>
  );
}
