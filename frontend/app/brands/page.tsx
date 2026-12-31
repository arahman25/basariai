"use client";

import Link from "next/link";
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { apiRequest } from "@/lib/api";
import { LANGUAGE_META } from "@/lib/i18n";
import type { Brand, BrandInput, Language } from "@/lib/types";

const EMPTY_FORM: BrandInput = {
  name: "",
  description: "",
  target_audience: "",
  tone_of_voice: "",
  preferred_language: "en",
  guidance: "",
  visual_style_notes: "",
};

export default function BrandsPage() {
  const { t, accessToken, authLoading } = useApp();
  const [brands, setBrands] = useState<Brand[]>([]);
  const [form, setForm] = useState<BrandInput>(EMPTY_FORM);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadBrands = useCallback(async () => {
    if (!accessToken) {
      setLoading(false);
      return;
    }
    setLoading(true);
    try {
      const data = await apiRequest<Brand[]>("/api/v1/brands", { token: accessToken });
      setBrands(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setLoading(false);
    }
  }, [accessToken, t.common.error]);

  useEffect(() => {
    void loadBrands();
  }, [loadBrands]);

  function startEdit(brand: Brand) {
    setEditingId(brand.id);
    setForm({
      name: brand.name,
      description: brand.description,
      target_audience: brand.target_audience,
      tone_of_voice: brand.tone_of_voice,
      preferred_language: brand.preferred_language,
      guidance: brand.guidance,
      visual_style_notes: brand.visual_style_notes,
    });
  }

  function resetForm() {
    setEditingId(null);
    setForm(EMPTY_FORM);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!accessToken) return;
    setSaving(true);
    setError(null);
    try {
      if (editingId) {
        await apiRequest<Brand>(`/api/v1/brands/${editingId}`, {
          method: "PATCH",
          token: accessToken,
          body: form,
        });
      } else {
        await apiRequest<Brand>("/api/v1/brands", {
          method: "POST",
          token: accessToken,
          body: form,
        });
      }
      resetForm();
      await loadBrands();
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(id: string) {
    if (!accessToken) return;
    setError(null);
    try {
      await apiRequest(`/api/v1/brands/${id}`, {
        method: "DELETE",
        token: accessToken,
      });
      if (editingId === id) resetForm();
      await loadBrands();
    } catch (err) {
      setError(err instanceof Error ? err.message : t.common.error);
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
        <div>
          <h1>{t.brands.title}</h1>
          <p className="muted">{t.brands.subtitle}</p>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-2">
        <section className="card">
          <h2>{editingId ? t.brands.editBrand : t.brands.newBrand}</h2>
          <form className="form-stack" onSubmit={handleSubmit}>
            <div className="field">
              <label htmlFor="brandName">{t.brands.name}</label>
              <input
                id="brandName"
                className="input"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                required
                maxLength={120}
              />
            </div>

            <div className="field">
              <label htmlFor="brandDesc">{t.brands.description}</label>
              <textarea
                id="brandDesc"
                className="textarea"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </div>

            <div className="field">
              <label htmlFor="brandAudience">{t.brands.audience}</label>
              <input
                id="brandAudience"
                className="input"
                value={form.target_audience}
                onChange={(e) => setForm({ ...form, target_audience: e.target.value })}
              />
            </div>

            <div className="field">
              <label htmlFor="brandTone">{t.brands.tone}</label>
              <input
                id="brandTone"
                className="input"
                value={form.tone_of_voice}
                onChange={(e) => setForm({ ...form, tone_of_voice: e.target.value })}
              />
            </div>

            <div className="field">
              <label htmlFor="brandLang">{t.brands.language}</label>
              <select
                id="brandLang"
                className="select"
                value={form.preferred_language}
                onChange={(e) =>
                  setForm({ ...form, preferred_language: e.target.value as Language })
                }
              >
                <option value="en">English</option>
                <option value="ar-msa">العربية الفصحى</option>
                <option value="ar-eg">العامية المصرية</option>
              </select>
            </div>

            <div className="field">
              <label htmlFor="brandGuidance">{t.brands.guidance}</label>
              <textarea
                id="brandGuidance"
                className="textarea"
                value={form.guidance}
                onChange={(e) => setForm({ ...form, guidance: e.target.value })}
              />
            </div>

            <div className="field">
              <label htmlFor="brandVisual">{t.brands.visualNotes}</label>
              <input
                id="brandVisual"
                className="input"
                value={form.visual_style_notes}
                onChange={(e) => setForm({ ...form, visual_style_notes: e.target.value })}
              />
            </div>

            <div className="actions-row">
              <button type="submit" className="btn btn-primary" disabled={saving}>
                {saving ? t.common.loading : t.brands.save}
              </button>
              {editingId && (
                <button type="button" className="btn btn-secondary" onClick={resetForm}>
                  {t.brands.cancel}
                </button>
              )}
            </div>
          </form>
        </section>

        <section className="card">
          <h2>{t.brands.title}</h2>
          {loading && <p className="muted">{t.common.loading}</p>}
          {!loading && brands.length === 0 && <p className="muted">{t.brands.empty}</p>}
          <div className="checklist">
            {brands.map((brand) => (
              <article key={brand.id} className="variation-card">
                <div className="actions-row" style={{ justifyContent: "space-between" }}>
                  <strong>{brand.name}</strong>
                  <span className="badge badge-accent">
                    {LANGUAGE_META[brand.preferred_language].label}
                  </span>
                </div>
                {brand.description && (
                  <p className="muted" style={{ marginTop: "0.4rem" }}>
                    {brand.description}
                  </p>
                )}
                {brand.tone_of_voice && (
                  <p className="muted" style={{ fontSize: "0.86rem", marginTop: "0.25rem" }}>
                    {brand.tone_of_voice}
                  </p>
                )}
                <div className="actions-row" style={{ marginTop: "0.75rem" }}>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => startEdit(brand)}
                  >
                    {t.brands.edit}
                  </button>
                  <button
                    type="button"
                    className="btn btn-danger btn-sm"
                    onClick={() => handleDelete(brand.id)}
                  >
                    {t.brands.remove}
                  </button>
                </div>
              </article>
            ))}
          </div>
        </section>
      </div>
    </AppShell>
  );
}
