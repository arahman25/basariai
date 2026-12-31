"use client";

import Link from "next/link";
import { useApp } from "@/components/AppContext";
import { AppShell } from "@/components/AppShell";

export default function HomePage() {
  const { t, session } = useApp();

  return (
    <AppShell>
      <section className="hero">
        <span className="badge badge-accent">{t.tagline}</span>
        <h1>{t.heroTitle}</h1>
        <p>{t.heroSubtitle}</p>
        <div className="actions-row">
          <Link href={session ? "/generate" : "/auth"} className="btn btn-primary">
            {t.getStarted}
          </Link>
          {!session && (
            <Link href="/auth" className="btn btn-secondary">
              {t.signIn}
            </Link>
          )}
        </div>
      </section>

      <section className="grid-3" aria-label="Core capabilities">
        <article className="card">
          <h3>{t.features.brandAwareTitle}</h3>
          <p className="muted">{t.features.brandAwareDesc}</p>
        </article>
        <article className="card">
          <h3>{t.features.byokTitle}</h3>
          <p className="muted">{t.features.byokDesc}</p>
        </article>
        <article className="card">
          <h3>{t.features.multilingualTitle}</h3>
          <p className="muted">{t.features.multilingualDesc}</p>
        </article>
      </section>
    </AppShell>
  );
}
