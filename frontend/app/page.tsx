export default function HomePage() {
  return (
    <main className="page">
      <section className="card" aria-labelledby="app-title">
        <span className="badge">Foundation ready</span>
        <h1 id="app-title">Basari AI</h1>
        <p>
          Repository and development foundation (Feature 001) is running. Product
          features are intentionally deferred to subsequent approved specifications.
        </p>
        <p className="meta">
          Health probe: <a href="/api/health">/api/health</a>
        </p>
      </section>
    </main>
  );
}
