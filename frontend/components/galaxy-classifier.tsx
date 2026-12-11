"use client";

import Image from "next/image";
import { useEffect, useRef, useState } from "react";
import { classify, IMAGE_TYPES, MAX_IMAGE_BYTES, type Prediction, type Task } from "../lib/classifier";
import { examples, type Example } from "../lib/examples";
import { PredictionResult } from "./prediction-result";

type Selection = Pick<Example, "name" | "image"> & { credit?: Example["credit"]; file?: File };
const task: Task = "morphology";

export function GalaxyClassifier() {
  const input = useRef<HTMLInputElement>(null);
  const [selected, setSelected] = useState<Selection>(examples.morphology[0]);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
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
    setError("");
  }

  function selectFile(file: File) {
    if (!IMAGE_TYPES.includes(file.type) || file.size > MAX_IMAGE_BYTES) {
      setError("Choose a JPG, PNG, or WebP image up to 8 MB.");
      return;
    }
    select({ name: file.name || "Pasted image", image: URL.createObjectURL(file), file });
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
          <p className="hint">JPG, PNG or WebP · Up to 8 MB · Paste with Ctrl+V</p>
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
