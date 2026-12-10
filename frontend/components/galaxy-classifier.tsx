"use client";

import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { classify, IMAGE_TYPES, MAX_IMAGE_BYTES, type Prediction, type Task } from "../lib/classifier";
import { examples, type Example } from "../lib/examples";
import { PredictionResult } from "./prediction-result";

type Selection = Pick<Example, "name" | "image"> & { credit?: Example["credit"]; file?: File };
const tasks = [
  { value: "merger", label: "Merger check" },
  { value: "morphology", label: "Galaxy type" },
] as const;

export function GalaxyClassifier() {
  const input = useRef<HTMLInputElement>(null);
  const [selected, setSelected] = useState<Selection>(examples.merger[0]);
  const [task, setTask] = useState<Task>("merger");
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (selected.file) return () => URL.revokeObjectURL(selected.image);
  }, [selected]);

  function select(selection: Selection) {
    setSelected(selection);
    setPrediction(null);
    setError("");
  }

  function selectFile(file: File) {
    if (!IMAGE_TYPES.includes(file.type) || file.size > MAX_IMAGE_BYTES) {
      setError("Choose a JPG, PNG, or WebP image up to 8 MB.");
      return;
    }
    select({ name: file.name, image: URL.createObjectURL(file), file });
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

  return (
    <section className="workspace" aria-label="Galaxy classifier">
      <figure className="observation">
        <div className="preview">
          <Image src={selected.image} alt={selected.file ? "Uploaded galaxy" : selected.name}
            fill unoptimized priority />
        </div>
        <figcaption>
          <span title={selected.name}>{selected.name}</span>
          {selected.credit && (
            <a href={selected.credit.url}>{selected.credit.name}</a>
          )}
        </figcaption>
      </figure>

      <div className="controls">
        <div className="input-controls">
          <h2>Classifier</h2>
          <div className="examples classifiers" role="group" aria-label="Classifier">
            {tasks.map(({ value, label }) => (
              <button type="button" key={value} disabled={busy} aria-pressed={task === value}
                onClick={() => changeTask(value)}>
                {label}
              </button>
            ))}
          </div>
          <h2>Image</h2>
          <input type="file" ref={input} accept={IMAGE_TYPES.join(",")} hidden
            aria-label="Choose galaxy image" disabled={busy} onChange={(event) => {
              const file = event.currentTarget.files?.[0];
              event.currentTarget.value = "";
              if (file) selectFile(file);
            }} />
          <button type="button" className="upload" disabled={busy} onClick={() => input.current?.click()}>
            Upload image
          </button>
          <p className="hint">JPG, PNG or WebP · Up to 8 MB</p>
          {task === "morphology" && <p className="hint">Best with centered Galaxy10-style telescope cutouts.</p>}
          <h3>Examples</h3>
          <div className="examples">
            {examples[task].map((example) => (
              <button type="button" key={example.name} disabled={busy}
                aria-pressed={selected.image === example.image} onClick={() => select(example)}>
                {example.name}
              </button>
            ))}
          </div>
        </div>

        <PredictionResult prediction={prediction} />
        {error && <p className="error" role="alert">{error}</p>}
        <button className="primary" type="button" onClick={predict} disabled={busy}>
          {busy ? "Classifying…" : "Classify galaxy"}
        </button>
      </div>
    </section>
  );
}
