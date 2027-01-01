"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { apiRequest } from "@/lib/api";
import type {
  AIProvider,
  AllowedModelsResponse,
  Brand,
  CredentialStatusOut,
  Generation,
  GenerationVariation,
  Language,
} from "@/lib/types";

const FALLBACK_MODELS: Record<AIProvider, { default: string; models: string[] }> = {
  openai: { default: "gpt-4o-mini", models: ["gpt-4o-mini", "gpt-4.1-mini", "gpt-4o"] },
  gemini: {
    default: "gemini-3.5-flash",
    models: ["gemini-3.5-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"],
  },
};

export default function GeneratePage() {
  const { t, accessToken, authLoading, language } = useApp();
  const [brands, setBrands] = useState<Brand[]>([]);
  const [creds, setCreds] = useState<Record<AIProvider, CredentialStatusOut | null>>({
    openai: null,
    gemini: null,
  });
  const [catalog, setCatalog] =
    useState<Record<AIProvider, { default: string; models: string[] }>>(FALLBACK_MODELS);
  const [provider, setProvider] = useState<AIProvider>("openai");
  const [brandId, setBrandId] = useState("");
  const [outputLang, setOutputLang] = useState<Language>(language);
  const [tone, setTone] = useState("");
  const [model, setModel] = useState("gpt-4o-mini");
  const [variationCount, setVariationCount] = useState(3);
  const [brief, setBrief] = useState("");
  const [constraints, setConstraints] = useState("");
  const [generating, setGenerating] = useState(false);
  const [result, setResult] = useState<Generation | null>(null);
  const [editedText, setEditedText] = useState("");
  const [savingEdit, setSavingEdit] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    apiRequest<AllowedModelsResponse>("/api/v1/models")
      .then((res) => {
        setCatalog(res.providers);
        setProvider(res.default_provider);
        setModel(res.providers[res.default_provider].default);
      })
      .catch(() => null);
  }, []);

  useEffect(() => {
    if (!accessToken) return;
    Promise.all([
      apiRequest<Brand[]>("/api/v1/brands", { token: accessToken }),
      apiRequest<CredentialStatusOut[]>("/api/v1/credentials", { token: accessToken }),
    ])
      .then(([brandRows, credRows]) => {
        setBrands(brandRows);
        const nextCreds: Record<AIProvider, CredentialStatusOut | null> = {
          openai: null,
          gemini: null,
        };
        for (const c of credRows) {
          nextCreds[c.provider] = c;
        }
        setCreds(nextCreds);
        if (brandRows.length > 0) {
          setBrandId((prev) => prev || brandRows[0].id);
          setOutputLang(brandRows[0].preferred_language);
        }
      })
      .catch((error) => setErr(error instanceof Error ? error.message : t.common.error));
  }, [accessToken, t.common.error]);

  function handleProviderChange(nextProvider: AIProvider) {
    setProvider(nextProvider);
    setModel(catalog[nextProvider].default);
  }

  useEffect(() => {
    if (!accessToken) return;
    const active = creds[provider];
    if (!active?.configured || active.status !== "valid") return;
    apiRequest<{ provider: AIProvider; models: string[]; source: string }>(
      `/api/v1/models/available?provider=${provider}`,
      { token: accessToken }
    )
      .then((res) => {
        if (res.models.length > 0) {
          setCatalog((prev) => ({
            ...prev,
            [provider]: { default: res.models[0], models: res.models },
          }));
          setModel((curr) => (res.models.includes(curr) ? curr : res.models[0]));
        }
      })
      .catch(() => null);
  }, [accessToken, provider, creds]);

  async function handleGenerate(event: FormEvent) {
    event.preventDefault();
    if (!accessToken || !brandId) return;
    setGenerating(true);
    setMsg(null);
    setErr(null);
    setResult(null);
    const idempotencyKey =
      typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID()
        : `${Date.now()}-${Math.random()}`;
    try {
      const gen = await apiRequest<Generation>("/api/v1/generations", {
        method: "POST",
        token: accessToken,
        idempotencyKey,
        body: {
          brand_id: brandId,
          provider,
          language: outputLang,
          tone,
          brief,
          constraints,
          variation_count: variationCount,
          model,
        },
      });
      setResult(gen);
      setEditedText(gen.edited_text ?? "");
      if (gen.status === "failed" && gen.error_message_safe) {
        setErr(gen.error_message_safe);
      }
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setGenerating(false);
    }
  }

  function loadVariation(v: GenerationVariation) {
    const tags = v.hashtags.join(" ");
    setEditedText(tags ? `${v.caption}\n\n${tags}` : v.caption);
  }

  async function handleSaveEdits() {
    if (!accessToken || !result) return;
    setSavingEdit(true);
    setMsg(null);
    setErr(null);
    try {
      const updated = await apiRequest<Generation>(`/api/v1/generations/${result.id}`, {
        method: "PATCH",
        token: accessToken,
        body: { edited_text: editedText },
      });
      setResult(updated);
      setMsg(t.generate.saved);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setSavingEdit(false);
    }
  }

  async function handleCopy() {
    await navigator.clipboard.writeText(editedText);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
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

  const selectedCred = creds[provider];
  const hasKey = Boolean(selectedCred?.configured && selectedCred.status === "valid");

  return (
    <AppShell>
      <div className="page-header">
        <div>
          <h1>{t.generate.title}</h1>
          <p className="muted">{t.generate.subtitle}</p>
        </div>
      </div>

      {!hasKey && (
        <div className="alert alert-warn">
          {t.generate.needKey}{" "}
          <Link href="/settings" style={{ textDecoration: "underline" }}>
            {t.nav.settings}
          </Link>
        </div>
      )}
      {brands.length === 0 && (
        <div className="alert alert-warn">
          {t.generate.needBrand}{" "}
          <Link href="/brands" style={{ textDecoration: "underline" }}>
            {t.nav.brands}
          </Link>
        </div>
      )}
      {err && <div className="alert alert-error">{err}</div>}
      {msg && <div className="alert alert-success">{msg}</div>}

      <div className="grid-2">
        <section className="card">
          <form className="form-stack" onSubmit={handleGenerate}>
            <div className="field">
              <label htmlFor="genBrand">{t.generate.brand}</label>
              <select
                id="genBrand"
                className="select"
                value={brandId}
                onChange={(e) => {
                  const id = e.target.value;
                  setBrandId(id);
                  const chosen = brands.find((b) => b.id === id);
                  if (chosen) setOutputLang(chosen.preferred_language);
                }}
                required
              >
                {brands.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="grid-2">
              <div className="field">
                <label htmlFor="genProvider">Provider</label>
                <select
                  id="genProvider"
                  className="select"
                  value={provider}
                  onChange={(e) => handleProviderChange(e.target.value as AIProvider)}
                >
                  <option value="openai">OpenAI (Default)</option>
                  <option value="gemini">Google Gemini</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="genModel">{t.generate.model}</label>
                <select
                  id="genModel"
                  className="select"
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                >
                  {catalog[provider].models.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="grid-2">
              <div className="field">
                <label htmlFor="genLang">{t.generate.language}</label>
                <select
                  id="genLang"
                  className="select"
                  value={outputLang}
                  onChange={(e) => setOutputLang(e.target.value as Language)}
                >
                  <option value="en">English</option>
                  <option value="ar-msa">العربية الفصحى</option>
                  <option value="ar-eg">العامية المصرية</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="genVars">{t.generate.variations}</label>
                <select
                  id="genVars"
                  className="select"
                  value={variationCount}
                  onChange={(e) => setVariationCount(Number(e.target.value))}
                >
                  {[1, 2, 3, 4, 5].map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="field">
              <label htmlFor="genTone">{t.generate.tone}</label>
              <input
                id="genTone"
                className="input"
                value={tone}
                onChange={(e) => setTone(e.target.value)}
              />
            </div>

            <div className="field">
              <label htmlFor="genBrief">{t.generate.brief}</label>
              <textarea
                id="genBrief"
                className="textarea"
                placeholder={t.generate.briefPlaceholder}
                value={brief}
                onChange={(e) => setBrief(e.target.value)}
                minLength={3}
                required
              />
            </div>

            <div className="field">
              <label htmlFor="genConstraints">{t.generate.constraints}</label>
              <input
                id="genConstraints"
                className="input"
                placeholder={t.generate.constraintsPlaceholder}
                value={constraints}
                onChange={(e) => setConstraints(e.target.value)}
              />
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              disabled={generating || !hasKey || brands.length === 0}
            >
              {generating ? t.generate.generating : t.generate.submit}
            </button>
          </form>
        </section>

        <section className="card">
          <h2>{t.generate.resultsTitle}</h2>
          {result && result.output_variations.length > 0 ? (
            <>
              {result.output_variations.map((v, idx) => (
                <article key={idx} className="variation-card">
                  <p className="pre-wrap">{v.caption}</p>
                  {v.hashtags.length > 0 && <p className="hashtags">{v.hashtags.join(" ")}</p>}
                  <div className="actions-row" style={{ marginTop: "0.75rem" }}>
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => loadVariation(v)}
                    >
                      {t.generate.useVariation}
                    </button>
                  </div>
                </article>
              ))}

              <hr className="divider" />

              <h3>{t.generate.editorTitle}</h3>
              <div className="form-stack">
                <textarea
                  className="textarea"
                  rows={6}
                  value={editedText}
                  onChange={(e) => setEditedText(e.target.value)}
                />
                <div className="actions-row">
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    disabled={savingEdit}
                    onClick={handleSaveEdits}
                  >
                    {savingEdit ? t.common.loading : t.generate.saveEdits}
                  </button>
                  <button type="button" className="btn btn-secondary btn-sm" onClick={handleCopy}>
                    {copied ? t.generate.copied : t.generate.copy}
                  </button>
                </div>
              </div>
            </>
          ) : (
            <p className="muted">{t.generate.briefPlaceholder}</p>
          )}
        </section>
      </div>
    </AppShell>
  );
}
