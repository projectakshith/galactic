import Link from "next/link";
import { GalaxyClassifier } from "../../components/galaxy-classifier";

export default function ClassifyPage() {
  return (
    <div className="page">
      <header className="site-header">
        <Link href="/" className="brand">
          <span className="orbit" aria-hidden="true" />
          <span>galactic</span>
        </Link>
        <nav className="nav-actions" aria-label="Primary">
          <Link href="/" className="nav-link">Overview</Link>
        </nav>
      </header>
      <main className="app-main">
        <GalaxyClassifier />
      </main>
    </div>
  );
}
