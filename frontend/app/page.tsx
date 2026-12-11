import { GalaxyClassifier } from "../components/galaxy-classifier";

export default function Home() {
  return (
    <div className="page">
      <header className="site-header">
        <div className="brand">
          <span className="orbit" aria-hidden="true" />
          <span>Galactic</span>
        </div>
        <span className="header-meta">10-CLASS MORPHOLOGY CNN</span>
      </header>
      <main>
        <div className="hero">
          <h1>Galaxy classifier</h1>
          <p className="intro">Classify centered telescope cutouts or scan wide-field images to inspect individual galaxies.</p>
        </div>
        <GalaxyClassifier />
      </main>
    </div>
  );
}
