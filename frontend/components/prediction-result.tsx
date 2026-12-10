import type { Prediction } from "../lib/classifier";

function formatScore(score: number) {
  if (score > 0.999) return ">99.9%";
  if (score < 0.001) return "<0.1%";
  return (score * 100).toFixed(1) + "%";
}

export function PredictionResult({ prediction }: { prediction: Prediction | null }) {
  return (
    <div className="result" role="status" aria-atomic="true">
      <h2>Prediction</h2>
      {prediction && <p className="prediction-label">{prediction.label}</p>}
      {!prediction ? (
        <p className="muted">Run the classifier to see the result.</p>
      ) : "mergerScore" in prediction ? (
        <>
          <div className="score">
            <label htmlFor="merger-score">Merger score</label>
            <span>{formatScore(prediction.mergerScore)}</span>
          </div>
          <meter id="merger-score" min={0} max={1} value={prediction.mergerScore} />
        </>
      ) : (
        <>
          <p className="hint score-caption">Top model scores</p>
          <ol className="matches" aria-label="Top three model scores">
            {prediction.matches.map(({ label, score }) => (
              <li className="score" key={label}>
                {label} <span>{formatScore(score)}</span>
              </li>
            ))}
          </ol>
        </>
      )}
    </div>
  );
}
