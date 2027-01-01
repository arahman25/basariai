"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { apiRequest } from "@/lib/api";
import { LANGUAGE_META } from "@/lib/i18n";
import type { Brand, Generation, GenerationList } from "@/lib/types";

const PAGE_SIZE = 10;

export default function HistoryPage() {
  const { t, accessToken, authLoading } = useApp();
  const [brands, setBrands] = useState<Brand[]>([]);
  const [list, setList] = useState<GenerationList>({
    items: [],
    total: 0,
    limit: PAGE_SIZE,
    offset: 0,
  });
  const [search, setSearch] = useState("");
  const [brandFilter, setBrandFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    if (!accessToken) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setErr(null);
    const params = new URLSearchParams({
      limit: String(PAGE_SIZE),
      offset: String(offset),
    });
    if (brandFilter) params.set("brand_id", brandFilter);
    if (statusFilter) params.set("status", statusFilter);
    if (search.trim()) params.set("q", search.trim());

    try {
      const [brandRows, genList] = await Promise.all([
        apiRequest<Brand[]>("/api/v1/brands", { token: accessToken }),
        apiRequest<GenerationList>(`/api/v1/generations?${params.toString()}`, {
          token: accessToken,
        }),
      ]);
      setBrands(brandRows);
      setList(genList);
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    } finally {
      setLoading(false);
    }
  }, [accessToken, brandFilter, statusFilter, search, offset, t.common.error]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  async function handleRegenerate(id: string) {
    if (!accessToken) return;
    setErr(null);
    try {
      await apiRequest<Generation>(`/api/v1/generations/${id}/regenerate`, {
        method: "POST",
        token: accessToken,
      });
      await loadData();
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
    }
  }

  async function handleDelete(id: string) {
    if (!accessToken) return;
    setErr(null);
    try {
      await apiRequest(`/api/v1/generations/${id}`, {
        method: "DELETE",
        token: accessToken,
      });
      await loadData();
    } catch (error) {
      setErr(error instanceof Error ? error.message : t.common.error);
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
          <h1>{t.history.title}</h1>
          <p className="muted">{t.history.subtitle}</p>
        </div>
      </div>

      {err && <div className="alert alert-error">{err}</div>}

      <div className="filter-bar">
        <input
          className="input"
          type="search"
          placeholder={t.history.searchPlaceholder}
          value={search}
          onChange={(e) => {
            setOffset(0);
            setSearch(e.target.value);
          }}
        />
        <select
          className="select"
          value={brandFilter}
          onChange={(e) => {
            setOffset(0);
            setBrandFilter(e.target.value);
          }}
        >
          <option value="">{t.history.allBrands}</option>
          {brands.map((b) => (
            <option key={b.id} value={b.id}>
              {b.name}
            </option>
          ))}
        </select>
        <select
          className="select"
          value={statusFilter}
          onChange={(e) => {
            setOffset(0);
            setStatusFilter(e.target.value);
          }}
        >
          <option value="">{t.history.allStatuses}</option>
          <option value="succeeded">succeeded</option>
          <option value="failed">failed</option>
        </select>
      </div>

      {loading && <p className="muted">{t.common.loading}</p>}
      {!loading && list.items.length === 0 && (
        <section className="card">
          <p className="muted">{t.history.empty}</p>
        </section>
      )}

      <div className="form-stack">
        {list.items.map((item) => (
          <article key={item.id} className="card">
            <div className="actions-row" style={{ justifyContent: "space-between" }}>
              <div>
                <strong>{item.brand_snapshot.name ?? "Brand"}</strong>
                <span className="muted" style={{ marginInlineStart: "0.6rem", fontSize: "0.86rem" }}>
                  {item.provider} / {item.model} · {LANGUAGE_META[item.language].label}
                </span>
              </div>
              <span
                className={
                  item.status === "succeeded" ? "badge badge-success" : "badge badge-danger"
                }
              >
                {item.status}
              </span>
            </div>

            <p style={{ margin: "0.65rem 0 0.5rem" }}>
              <strong>{item.brief}</strong>
            </p>
            {item.edited_text && <p className="pre-wrap muted">{item.edited_text}</p>}
            {item.error_message_safe && (
              <div className="alert alert-error" style={{ marginTop: "0.75rem" }}>
                {item.error_message_safe}
              </div>
            )}

            <div className="actions-row" style={{ marginTop: "0.9rem" }}>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => handleRegenerate(item.id)}
              >
                {t.history.regenerate}
              </button>
              <button
                type="button"
                className="btn btn-danger btn-sm"
                onClick={() => handleDelete(item.id)}
              >
                {t.history.remove}
              </button>
            </div>
          </article>
        ))}
      </div>

      {list.total > PAGE_SIZE && (
        <div className="actions-row" style={{ marginTop: "1.25rem", justifyContent: "space-between" }}>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
          >
            {t.history.prev}
          </button>
          <span className="muted">
            {offset + 1}–{Math.min(offset + PAGE_SIZE, list.total)} / {list.total}
          </span>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            disabled={offset + PAGE_SIZE >= list.total}
            onClick={() => setOffset(offset + PAGE_SIZE)}
          >
            {t.history.next}
          </button>
        </div>
      )}
    </AppShell>
  );
}
