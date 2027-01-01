"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";
import { apiRequest } from "@/lib/api";
import type { Brand, CredentialStatusOut, GenerationList } from "@/lib/types";

export default function DashboardPage() {
  const { t, accessToken, authLoading, profile } = useApp();
  const [creds, setCreds] = useState<CredentialStatusOut[]>([]);
  const [brands, setBrands] = useState<Brand[]>([]);
  const [totalGens, setTotalGens] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!accessToken) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError(null);
    Promise.all([
      apiRequest<CredentialStatusOut[]>("/api/v1/credentials", { token: accessToken }),
      apiRequest<Brand[]>("/api/v1/brands", { token: accessToken }),
      apiRequest<GenerationList>("/api/v1/generations?limit=1", { token: accessToken }),
    ])
      .then(([credRes, brandRes, genRes]) => {
        setCreds(credRes);
        setBrands(brandRes);
        setTotalGens(genRes.total);
      })
      .catch((err) => setError(err instanceof Error ? err.message : t.common.error))
      .finally(() => setLoading(false));
  }, [accessToken, t.common.error]);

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

  const activeCreds = creds.filter((c) => c.configured && c.status === "valid");
  const hasKey = activeCreds.length > 0;
  const hasBrand = brands.length > 0;
  const hasGen = totalGens > 0;

  return (
    <AppShell>
      <div className="page-header">
        <div>
          <h1>
            {t.dashboard.welcome}
            {profile?.display_name ? `, ${profile.display_name}` : ""}
          </h1>
          <p className="muted">{t.dashboard.subtitle}</p>
        </div>
        <Link href="/generate" className="btn btn-primary">
          {t.nav.generate}
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {loading && <p className="muted">{t.common.loading}</p>}

      <section className="grid-3">
        <article className="card">
          <span className="muted">{t.dashboard.apiKeyStatus}</span>
          <p className="stat-value">
            {hasKey
              ? activeCreds.map((c) => c.provider.toUpperCase()).join(" · ")
              : t.dashboard.missing}
          </p>
        </article>
        <article className="card">
          <span className="muted">{t.dashboard.brandsCount}</span>
          <p className="stat-value">{brands.length}</p>
        </article>
        <article className="card">
          <span className="muted">{t.dashboard.generationsCount}</span>
          <p className="stat-value">{totalGens}</p>
        </article>
      </section>

      <section className="card" style={{ marginTop: "1.5rem" }}>
        <h2>{t.dashboard.checklistTitle}</h2>
        <div className="checklist">
          <Link href="/settings" className="checklist-item">
            <div>
              <strong>{t.dashboard.stepKey}</strong>
              <p className="muted">{t.dashboard.stepKeyDesc}</p>
            </div>
            <span className={hasKey ? "badge badge-success" : "badge badge-warn"}>
              {hasKey ? t.dashboard.done : t.dashboard.todo}
            </span>
          </Link>

          <Link href="/brands" className="checklist-item">
            <div>
              <strong>{t.dashboard.stepBrand}</strong>
              <p className="muted">{t.dashboard.stepBrandDesc}</p>
            </div>
            <span className={hasBrand ? "badge badge-success" : "badge badge-warn"}>
              {hasBrand ? t.dashboard.done : t.dashboard.todo}
            </span>
          </Link>

          <Link href="/generate" className="checklist-item">
            <div>
              <strong>{t.dashboard.stepGenerate}</strong>
              <p className="muted">{t.dashboard.stepGenerateDesc}</p>
            </div>
            <span className={hasGen ? "badge badge-success" : "badge badge-warn"}>
              {hasGen ? t.dashboard.done : t.dashboard.todo}
            </span>
          </Link>
        </div>
      </section>
    </AppShell>
  );
}
