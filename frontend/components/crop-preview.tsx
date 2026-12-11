"use client";

import { useEffect, useRef } from "react";
import type { FieldDetection } from "../lib/classifier";

export function CropPreview({
  imageSrc,
  detection,
  size = 240,
}: {
  imageSrc: string;
  detection: FieldDetection;
  size?: number;
}) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let cancelled = false;
    const img = new window.Image();
    img.onload = () => {
      if (cancelled) return;
      const [x1, y1, x2, y2] = detection.box;
      const bw = x2 - x1;
      const bh = y2 - y1;
      const side = Math.max(bw, bh) + Math.max(Math.round(Math.max(bw, bh) * 0.35), 14);
      const cx = (x1 + x2) / 2;
      const cy = (y1 + y2) / 2;
      const sx = Math.max(0, Math.min(img.naturalWidth - side, cx - side / 2));
      const sy = Math.max(0, Math.min(img.naturalHeight - side, cy - side / 2));
      const actualSide = Math.min(side, img.naturalWidth - sx, img.naturalHeight - sy);

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, sx, sy, actualSide, actualSide, 0, 0, canvas.width, canvas.height);
    };
    img.src = imageSrc;
    return () => { cancelled = true; };
  }, [imageSrc, detection]);

  return <canvas ref={canvasRef} width={size} height={size} aria-hidden="true" />;
}
