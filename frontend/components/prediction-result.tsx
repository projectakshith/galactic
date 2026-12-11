"use client";

import { GALAXY_DESCRIPTIONS, type Prediction } from "../lib/classifier";

function formatScore(score: number) {
  if (score > 0.999) return ">99.9%";
  if (score < 0.001) return "<0.1%";
  return (score * 100).toFixed(1) + "%";
}

export function PredictionResult({
  prediction,
  activeId = null,
  onHover,
}: {
  prediction: Prediction | null;
  imageSrc?: string;
  activeId?: number | null;
  onHover?: (id: number | null) => void;
}) {
  return (
    <div className="result" role="status" aria-atomic="true">
      <p className="section-label">Result</p>
      {prediction && "label" in prediction && (
        <>
          <p className="prediction-label">{prediction.label}</p>
          {GALAXY_DESCRIPTIONS[prediction.label] && (
            <p className="hint" style={{ margin: "-6px 0 14px" }}>
              {GALAXY_DESCRIPTIONS[prediction.label]}
            </p>
          )}
        </>
      )}
      {!prediction ? (
        <p className="muted">Select an example or upload an image to classify.</p>
      ) : "detections" in prediction ? (
        prediction.detections.length === 0 ? (
          <p className="muted">No resolved galaxies detected in this frame.</p>
        ) : (
          <>
            <p className="hint" style={{ margin: "0 0 8px" }}>
              Hover a galaxy or row to zoom ({prediction.detections.length} found)
            </p>
            <ol className="matches detections-list" aria-label="Detected galaxies">
              {prediction.detections.map((d) => (
                <li
                  key={d.id}
                  className={`score${activeId === d.id ? " active" : ""}`}
                  onMouseEnter={() => onHover?.(d.id)}
                  onMouseLeave={() => onHover?.(null)}
                >
                  <span>#{d.id} {d.label}</span>
                  <span>{formatScore(d.score)}</span>
                </li>
              ))}
            </ol>
          </>
        )
      ) : "mergerScore" in prediction ? (
        <>
          <div className="score">
            <span>Merger score</span>
            <span>{formatScore(prediction.mergerScore)}</span>
          </div>
          <div className="bar-track" style={{ marginTop: 6 }}>
            <div className="bar-fill" style={{ width: `${Math.round(prediction.mergerScore * 100)}%` }} />
          </div>
        </>
      ) : (
        <ol className="matches" aria-label="Top three model scores">
          {prediction.matches.map(({ label, score }) => (
            <li className="match-item" key={label}>
              <div className="score">
                <span>{label}</span>
                <span>{formatScore(score)}</span>
              </div>
              <div className="bar-track">
                <div className="bar-fill" style={{ width: `${Math.round(score * 100)}%` }} />
              </div>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
