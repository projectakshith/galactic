import Image from "next/image";
import Link from "next/link";

const stats = [
  { value: "86.3%", label: "Top-1 accuracy" },
  { value: "97.8%", label: "Top-3 accuracy" },
  { value: "83.9%", label: "Macro F1" },
  { value: "2,643", label: "Held-out cutouts" },
];

const gallery = [
  {
    name: "Round smooth",
    image: "/examples/galaxy10-2945.png",
    caption: "Featureless elliptical profile with uniform radial light falloff.",
  },
  {
    name: "Barred spiral",
    image: "/examples/galaxy10-7944.png",
    caption: "Luminous central stellar bar anchoring symmetric spiral arms.",
  },
  {
    name: "Edge-on disk",
    image: "/examples/galaxy10-14450.png",
    caption: "Thin galactic plane viewed side-on without a prominent bulge.",
  },
  {
    name: "Merging pair",
    image: "/examples/ngc2623.jpg",
    caption: "Interacting galaxies with extended tidal tails and disturbed cores.",
  },
];

const pipeline = [
  {
    step: "01",
    title: "Sky-grouped splits",
    body: "Exact cutouts are deduplicated by SHA-256 and clustered by sky coordinates via DBSCAN so overlapping fields never leak across train and test.",
  },
  {
    step: "02",
    title: "4-view rotation averaging",
    body: "Galaxy orientation is arbitrary. Inference averages logits across four 90-degree rotations for orientation-invariant predictions.",
  },
  {
    step: "03",
    title: "Wide-field scan",
    body: "Thresholding and star-core filtering isolate individual galaxies inside deep-field frames, batch-classifying up to 16 targets at once.",
  },
];

export default function Home() {
  return (
    <div className="page">
      <header className="site-header">
        <Link href="/" className="brand">
          <span className="orbit" aria-hidden="true" />
          <span>galactic</span>
        </Link>
        <nav className="nav-links" aria-label="Main">
          <a href="#classes">Classes</a>
          <a href="#metrics">Benchmarks</a>
          <a href="#pipeline">Pipeline</a>
        </nav>
        <div className="nav-actions">
          <Link href="/classify" className="nav-cta">Launch classifier</Link>
        </div>
      </header>

      <main className="landing">
        <section className="landing-hero">
          <h1>
            Galaxy morphology,
            <span>from raw pixels.</span>
          </h1>
          <p className="landing-sub">
            A 1.22M-parameter residual CNN trained from random initialization on Galaxy10 DECaLS telescope cutouts.
          </p>
          <div className="landing-cta-row">
            <Link href="/classify" className="btn-white">Open classifier</Link>
            <a href="#pipeline" className="btn-outline">How it works</a>
          </div>
          <div className="horizon" aria-hidden="true">
            <svg viewBox="0 0 760 170" className="horizon-svg">
              <defs>
                <radialGradient id="crest-glow" cx="50%" cy="100%" r="65%">
                  <stop offset="0%" stopColor="rgba(255,255,255,0.16)" />
                  <stop offset="55%" stopColor="rgba(255,255,255,0.04)" />
                  <stop offset="100%" stopColor="rgba(255,255,255,0)" />
                </radialGradient>
                <linearGradient id="arc-stroke" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stopColor="rgba(255,255,255,0)" />
                  <stop offset="50%" stopColor="rgba(255,255,255,0.45)" />
                  <stop offset="100%" stopColor="rgba(255,255,255,0)" />
                </linearGradient>
              </defs>
              <ellipse cx="380" cy="210" rx="360" ry="155" fill="url(#crest-glow)" />
              <path d="M 40 168 Q 380 28 720 168" fill="none" stroke="url(#arc-stroke)" strokeWidth="1" />
              <path d="M 110 168 Q 380 62 650 168" fill="none" stroke="rgba(255,255,255,0.09)" strokeWidth="1" strokeDasharray="3 6" />
              <circle cx="190" cy="118" r="1.2" fill="rgba(255,255,255,0.55)" />
              <circle cx="265" cy="92" r="1" fill="rgba(255,255,255,0.35)" />
              <circle cx="330" cy="106" r="1.4" fill="rgba(255,255,255,0.7)" />
              <circle cx="380" cy="96" r="1.8" fill="rgba(255,255,255,0.85)" />
              <circle cx="435" cy="109" r="1.1" fill="rgba(255,255,255,0.45)" />
              <circle cx="510" cy="94" r="1.3" fill="rgba(255,255,255,0.6)" />
              <circle cx="585" cy="126" r="1" fill="rgba(255,255,255,0.3)" />
              <circle cx="295" cy="142" r="1.1" fill="rgba(255,255,255,0.4)" />
              <circle cx="465" cy="138" r="1.2" fill="rgba(255,255,255,0.45)" />
            </svg>
          </div>
        </section>

        <section id="metrics" className="stats-section">
          <p className="stats-caption">
            <strong>Evaluated on 2,643 held-out cutouts</strong>{" "}
            <span>across 10 visual morphology classes.</span>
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

        <section id="classes" className="features-section">
          <h2>
            Ten visual classes.
            <span>One compact network.</span>
          </h2>
          <p className="features-sub">
            Trained on 96×96 optical cutouts from the DESI Legacy Imaging Surveys—no pretrained ImageNet backbone.
          </p>
          <div className="cap-grid">
            {gallery.map((item) => (
              <Link href="/classify" className="cap-card" key={item.name}>
                <div className="cap-thumb">
                  <Image src={item.image} alt={item.name} fill unoptimized />
                </div>
                <h3>{item.name}</h3>
                <p>{item.caption}</p>
              </Link>
            ))}
          </div>
        </section>

        <section id="pipeline" className="pipeline-section">
          <div className="pipeline-grid">
            {pipeline.map((p) => (
              <div className="pipeline-cell" key={p.step}>
                <span className="pipeline-step">{p.step}</span>
                <h3>{p.title}</h3>
                <p>{p.body}</p>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
