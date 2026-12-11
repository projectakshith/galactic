"use client";

import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { classify, GALAXY_DESCRIPTIONS, IMAGE_TYPES, MAX_IMAGE_BYTES, type Prediction, type Task } from "../lib/classifier";
import { examples, type Example } from "../lib/examples";
import fieldDemo from "../lib/field-demo.json";
import { CropPreview } from "./crop-preview";
import { PredictionResult } from "./prediction-result";

type Selection = Pick<Example, "name" | "image"> & { credit?: Example["credit"]; file?: File };
const tasks = [
  { value: "morphology", label: "Single galaxy" },
  { value: "field", label: "Field scan" },
] as const;

export function GalaxyClassifier() {
  const input = useRef<HTMLInputElement>(null);
  const [selected, setSelected] = useState<Selection>(examples.morphology[0]);
  const [task, setTask] = useState<Task>("morphology");
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (selected.file) return () => URL.revokeObjectURL(selected.image);
  }, [selected]);

  useEffect(() => {
    function onPaste(event: ClipboardEvent) {
      if (busy) return;
      const items = event.clipboardData?.items;
      if (!items) return;
      for (const item of items) {
        if (item.kind === "file" && item.type.startsWith("image/")) {
          const file = item.getAsFile();
          if (file) {
            event.preventDefault();
            selectFile(file);
            return;
          }
        }
      }
    }
    window.addEventListener("paste", onPaste);
    return () => window.removeEventListener("paste", onPaste);
  }, [busy]);

  function select(selection: Selection) {
    setSelected(selection);
    setPrediction(null);
    setActiveId(null);
    setError("");
  }

  function selectFile(file: File) {
    if (!IMAGE_TYPES.includes(file.type) || file.size > MAX_IMAGE_BYTES) {
      setError("Choose a JPG, PNG, or WebP image up to 8 MB.");
      return;
    }
    select({ name: file.name || "Pasted image", image: URL.createObjectURL(file), file });
  }

  function changeTask(next: Task) {
    if (next === task) return;
    setTask(next);
    select(selected.file ? selected : examples[next][0]);
  }

  async function predict() {
    setBusy(true);
    setError("");
    setPrediction(null);
    try {
      if (task === "field" && !selected.file && selected.image === examples.field[0].image) {
        await new Promise((resolve) => setTimeout(resolve, 750));
        setPrediction(fieldDemo as Prediction);
        return;
      }
      let image: Blob | undefined = selected.file;
      if (!image) {
        const response = await fetch(selected.image);
        if (!response.ok) throw new Error("Could not load the example.");
        image = await response.blob();
      }
      setPrediction(await classify(image, task));
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Could not classify this image.");
    } finally {
      setBusy(false);
    }
  }

  const fieldResult = prediction && "detections" in prediction ? prediction : null;
  const previewStyle = fieldResult
    ? { aspectRatio: `${fieldResult.width} / ${fieldResult.height}` }
    : undefined;

  return (
    <section className="workbench" aria-label="Galaxy classifier">
      <div className="toolbar">
        <div className="segmented" role="group" aria-label="Mode">
          {tasks.map(({ value, label }) => (
            <button type="button" key={value} disabled={busy} aria-pressed={task === value}
              onClick={() => changeTask(value)}>
              {label}
            </button>
          ))}
        </div>

        <div className="toolbar-examples" aria-label="Examples">
          {examples[task].map((example) => (
            <button type="button" key={example.name} disabled={busy}
              aria-pressed={!selected.file && selected.image === example.image} onClick={() => select(example)}>
              {example.name}
            </button>
          ))}
        </div>

        <div className="toolbar-actions">
          <input type="file" ref={input} accept={IMAGE_TYPES.join(",")} hidden
            aria-label="Choose galaxy image" disabled={busy} onChange={(event) => {
              const file = event.currentTarget.files?.[0];
              event.currentTarget.value = "";
              if (file) selectFile(file);
            }} />
          <button type="button" className="btn-ghost" disabled={busy} onClick={() => input.current?.click()}>
            Upload
          </button>
          <button className="btn-run" type="button" onClick={predict} disabled={busy}>
            {busy ? (task === "field" ? "Scanning…" : "Classifying…") : (task === "field" ? "Scan field" : "Classify")}
          </button>
        </div>
      </div>

      <div className="split-pane">
        <figure
          className={`stage-pane${dragging ? " dragging" : ""}`}
          onDragOver={(e) => {
            e.preventDefault();
            if (!busy) setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            if (busy) return;
            const file = e.dataTransfer.files?.[0];
            if (file) selectFile(file);
          }}
        >
          <div className="preview" style={previewStyle}>
            <div className={`preview-clip${busy ? " scanning" : ""}`}>
              <Image src={selected.image} alt={selected.file ? "Uploaded galaxy" : selected.name}
                fill unoptimized priority />
              {busy && (
                <div className="scan-overlay" aria-hidden="true">
                  <div className="scan-grid" />
                  <div className="scan-beam" />
                  {task === "morphology" && <div className="scan-roticle" />}
                  <div className="scan-badge">
                    {task === "field" ? "EXTRACTING SOURCES" : "4× ROTATION INFERENCE"}
                  </div>
                </div>
              )}
            </div>
            {fieldResult?.detections.map((d) => {
              const [x1, y1, x2, y2] = d.box;
              const style = {
                left: `${(x1 / fieldResult.width) * 100}%`,
                top: `${(y1 / fieldResult.height) * 100}%`,
                width: `${((x2 - x1) / fieldResult.width) * 100}%`,
                height: `${((y2 - y1) / fieldResult.height) * 100}%`,
              };
              const isActive = activeId === d.id;
              return (
                <div
                  key={d.id}
                  className={`bbox${isActive ? " active" : activeId !== null ? " dimmed" : ""}`}
                  style={{ ...style, animationDelay: `${d.id * 22}ms` }}
                  onMouseEnter={() => setActiveId(d.id)}
                  onMouseLeave={() => setActiveId(null)}
                >
                  {!isActive && <span className="bbox-tag">#{d.id}</span>}
                  {isActive && (
                    <div className="bbox-expanded">
                      <CropPreview imageSrc={selected.image} detection={d} size={240} />
                      <div className="bbox-expanded-info">
                        <div className="bbox-expanded-head">
                          <span>{d.label}</span>
                          <span className="bbox-expanded-score">{(d.score * 100).toFixed(0)}%</span>
                        </div>
                        {GALAXY_DESCRIPTIONS[d.label] && (
                          <div className="bbox-expanded-desc">{GALAXY_DESCRIPTIONS[d.label]}</div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
          <figcaption>
            <span title={selected.name}>{selected.name}</span>
            {selected.credit && (
              <a href={selected.credit.url}>{selected.credit.name}</a>
            )}
          </figcaption>
        </figure>

        <aside className="output-pane">
          <PredictionResult
            prediction={prediction}
            busy={busy}
            task={task}
            activeId={activeId}
            onHover={setActiveId}
          />
          {error && <p className="error" role="alert">{error}</p>}
          <p className="pane-footer">
            {task === "morphology"
              ? "Drop an image, paste with Ctrl+V, or pick a sample above."
              : "Detects up to 16 galaxies. Hover any box or row to expand."}
          </p>
        </aside>
      </div>
    </section>
  );
}
