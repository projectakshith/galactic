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
        <p className="intro">Upload a telescope image or try an example to see if it shows a galaxy merger.</p>
        <GalaxyClassifier />
      </main>
    </div>
  );
}
