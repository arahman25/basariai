"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { ApiError, apiRequest } from "@/lib/api";
import type { AdminAnalytics } from "@/lib/types";

export default function AdminPage() {
  const { t, accessToken, authLoading } = useApp();
  const [data, setData] = useState<AdminAnalytics | null>(null);
  const [forbidden, setForbidden] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!accessToken) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setForbidden(false);
    setErr(null);
    apiRequest<AdminAnalytics>("/api/v1/admin/analytics", { token: accessToken })
      .then(setData)
      .catch((error) => {
        if (error instanceof ApiError && error.status === 403) {
          setForbidden(true);
        } else {
          setErr(error instanceof Error ? error.message : t.common.error);
        }
      })
      .finally(() => setLoading(false));
  }, [accessToken, t.common.error]);

  if (authLoading || loading) {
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

  if (forbidden) {
    return (
      <AppShell>
        <section className="card">
          <div className="alert alert-error">{t.admin.forbidden}</div>
        </section>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="page-header">
        <div>
          <h1>{t.admin.title}</h1>
          <p className="muted">{t.admin.subtitle}</p>
        </div>
      </div>

      {err && <div className="alert alert-error">{err}</div>}

      {data && (
        <>
          <section className="grid-3">
            <article className="card">
              <span className="muted">{t.admin.totalUsers}</span>
              <p className="stat-value">{data.total_users}</p>
            </article>
            <article className="card">
              <span className="muted">{t.admin.totalBrands}</span>
              <p className="stat-value">{data.total_brands}</p>
            </article>
            <article className="card">
              <span className="muted">{t.admin.activeKeys}</span>
              <p className="stat-value">{data.active_credentials}</p>
            </article>
            <article className="card">
              <span className="muted">{t.admin.totalGenerations}</span>
              <p className="stat-value">{data.total_generations}</p>
            </article>
            <article className="card">
              <span className="muted">{t.admin.successRate}</span>
              <p className="stat-value">{data.success_rate}%</p>
            </article>
            <article className="card">
              <span className="muted">{t.admin.failed}</span>
              <p className="stat-value">{data.failed_generations}</p>
            </article>
          </section>

          <section className="grid-3" style={{ marginTop: "1.25rem" }}>
            <article className="card">
              <h2>By provider</h2>
              <div className="table-list">
                {Object.entries(data.generations_by_provider).map(([prov, count]) => (
                  <div key={prov} className="kv-row">
                    <span>{prov}</span>
                    <strong>{count}</strong>
                  </div>
                ))}
              </div>
            </article>
            <article className="card">
              <h2>{t.admin.byModel}</h2>
              <div className="table-list">
                {Object.entries(data.generations_by_model).map(([model, count]) => (
                  <div key={model} className="kv-row">
                    <span>{model}</span>
                    <strong>{count}</strong>
                  </div>
                ))}
              </div>
            </article>
            <article className="card">
              <h2>{t.admin.byLanguage}</h2>
              <div className="table-list">
                {Object.entries(data.generations_by_language).map(([lang, count]) => (
                  <div key={lang} className="kv-row">
                    <span>{lang}</span>
                    <strong>{count}</strong>
                  </div>
                ))}
              </div>
            </article>
          </section>
        </>
      )}
    </AppShell>
  );
}
