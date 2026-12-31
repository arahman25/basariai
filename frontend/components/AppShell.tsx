"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useApp } from "@/components/AppContext";
import { LANGUAGE_META } from "@/lib/i18n";
import type { Language } from "@/lib/types";

export function LanguageSwitcher() {
  const { language, setLanguage } = useApp();
  const options: Language[] = ["en", "ar-msa", "ar-eg"];
  return (
    <div className="lang-switcher" role="group" aria-label="Language switcher">
      {options.map((lang) => (
        <button
          key={lang}
          type="button"
          className={lang === language ? "lang-btn active" : "lang-btn"}
          onClick={() => setLanguage(lang)}
          aria-pressed={lang === language}
        >
          {LANGUAGE_META[lang].shortLabel}
        </button>
      ))}
    </div>
  );
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const { t, session, profile, signOut } = useApp();
  const pathname = usePathname();
  const router = useRouter();

  const navItems = [
    { href: "/dashboard", label: t.nav.dashboard },
    { href: "/generate", label: t.nav.generate },
    { href: "/brands", label: t.nav.brands },
    { href: "/history", label: t.nav.history },
    { href: "/settings", label: t.nav.settings },
    ...(profile?.role === "super_admin" ? [{ href: "/admin", label: t.nav.admin }] : []),
  ];

  async function handleSignOut() {
    await signOut();
    router.push("/");
  }

  return (
    <div className="shell">
      <header className="topbar">
        <div className="topbar-inner">
          <Link href={session ? "/dashboard" : "/"} className="brand-link">
            <span className="brand-mark" aria-hidden="true">
              B
            </span>
            <span className="brand-name">{t.appName}</span>
          </Link>

          {session && (
            <nav className="nav-links" aria-label="Primary navigation">
              {navItems.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className={pathname === item.href ? "nav-link active" : "nav-link"}
                >
                  {item.label}
                </Link>
              ))}
            </nav>
          )}

          <div className="topbar-actions">
            <LanguageSwitcher />
            {session ? (
              <button type="button" className="btn btn-ghost" onClick={handleSignOut}>
                {t.signOut}
              </button>
            ) : (
              <Link href="/auth" className="btn btn-primary btn-sm">
                {t.signIn}
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="main-container">{children}</main>
    </div>
  );
}
