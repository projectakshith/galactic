import { GalaxyClassifier } from "../components/galaxy-classifier";

export default function Home() {
  return (
    <div className="page">
      <header className="site-header">
        <span className="orbit" aria-hidden="true" />
        <span>Galactic</span>
      </header>
      <main>
        <h1>Galaxy classifier</h1>
        <p className="intro">Identify a galaxy’s shape or check for a merger. Upload a telescope image or try an example.</p>
        <GalaxyClassifier />
      </main>
    </div>
  );
}
