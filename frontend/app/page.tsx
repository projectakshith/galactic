import Link from "next/link";

const stats = [
  { value: "86.3%", label: "Top-1 accuracy" },
  { value: "97.8%", label: "Top-3 accuracy" },
  { value: "10 classes", label: "Galaxy10 DECaLS" },
  { value: "1.22M", label: "Parameters from scratch" },
];

const capabilities = [
  {
    title: "Single cutout",
    body: "Drop, upload, or paste a telescope image to rank its top three morphological classes.",
    shape: "circle",
  },
  {
    title: "Field scan",
    body: "Detect up to 16 galaxies in a wide-field frame and hover any box to inspect it.",
    shape: "square",
  },
  {
    title: "Rotation averaged",
    body: "Averages logits across four 90-degree views so galaxy orientation never skews results.",
    shape: "triangle",
  },
  {
    title: "Disjoint splits",
    body: "Deduplicated and grouped by sky coordinates so overlapping cutouts never leak across sets.",
    shape: "hex",
  },
] as const;

function ShapeIcon({ shape }: { shape: (typeof capabilities)[number]["shape"] }) {
  return (
    <svg viewBox="0 0 80 80" className="cap-svg" aria-hidden="true">
      {shape === "circle" && <circle cx="40" cy="40" r="24" />}
      {shape === "square" && <rect x="18" y="18" width="44" height="44" />}
      {shape === "triangle" && <polygon points="40,16 66,62 14,62" />}
      {shape === "hex" && <polygon points="40,14 63,27 63,53 40,66 17,53 17,27" />}
    </svg>
  );
}

export default function Home() {
  return (
    <div className="page">
      <header className="site-header">
        <Link href="/" className="brand">
          <span className="orbit" aria-hidden="true" />
          <span>galactic</span>
        </Link>
        <nav className="nav-links" aria-label="Main">
          <a href="#architecture">Architecture</a>
          <a href="#metrics">Metrics</a>
        </nav>
        <div className="nav-actions">
          <Link href="/classify" className="nav-cta">Open classifier</Link>
        </div>
      </header>

      <main className="landing">
        <section className="landing-hero">
          <h1>
            The cosmos is yours.
            <span>Classify every galaxy.</span>
          </h1>
          <p className="landing-sub">
            A compact residual CNN trained from scratch on Galaxy10 DECaLS telescope cutouts.
          </p>
          <div className="landing-cta-row">
            <Link href="/classify" className="btn-white">Get started</Link>
          </div>
          <div className="horizon" aria-hidden="true" />
        </section>

        <section id="metrics" className="stats-section">
          <p className="stats-caption">
            <strong>2,643 held-out telescope cutouts.</strong>{" "}
            <span>Evaluated with disjoint sky-coordinate splits.</span>
          </p>
          <div className="stats-grid">
            {stats.map((s) => (
              <div className="stat-cell" key={s.label}>
                <div className="stat-val">{s.value}</div>
                <div className="stat-lbl">{s.label}</div>
              </div>
            ))}
          </div>
        </section>

        <section id="architecture" className="features-section">
          <h2>
            Everything in one model.
            <span>Nothing in between.</span>
          </h2>
          <p className="features-sub">
            Upload a single galaxy cutout or scan an entire deep-field frame, all in your browser.
          </p>
          <div className="cap-grid">
            {capabilities.map((c) => (
              <div className="cap-card" key={c.title}>
                <div className="cap-visual">
                  <ShapeIcon shape={c.shape} />
                </div>
                <h3>{c.title}</h3>
                <p>{c.body}</p>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
