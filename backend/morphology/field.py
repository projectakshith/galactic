"""Detect and classify multiple galaxies in a wide-field telescope image."""

import numpy as np
import torch
from PIL import Image
from scipy import ndimage

from backend.galaxy.data import MORPHOLOGY_CLASSES, resize
from backend.galaxy.inference import load_rgb_image
from backend.galaxy.model import rotation_average

from .inference import MorphologyClassifier


def _iou(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    if inter == 0:
        return 0.0
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / max(area_a + area_b - inter, 1)


def _crop_square(rgb: np.ndarray, x1: int, y1: int, x2: int, y2: int) -> tuple[np.ndarray, tuple[int, int, int, int]]:
    h, w = rgb.shape[:2]
    bw, bh = x2 - x1, y2 - y1
    side = min(max(bw, bh) + max(int(max(bw, bh) * 0.5), 18), min(w, h))
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    sx1 = max(0, min(w - side, cx - side // 2))
    sy1 = max(0, min(h - side, cy - side // 2))
    sx2, sy2 = sx1 + side, sy1 + side
    return rgb[sy1:sy2, sx1:sx2], (sx1, sy1, sx2, sy2)


def _extract_candidates(rgb: np.ndarray, max_detections: int) -> list[tuple[np.ndarray, tuple[int, int, int, int]]]:
    gray = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    bg_median = float(np.median(gray))
    bg_mad = float(np.median(np.abs(gray - bg_median)))
    noise = max(1.4826 * bg_mad, 2.5)
    smoothed = ndimage.gaussian_filter(gray, sigma=1.6)
    mask = smoothed > (bg_median + max(3.5 * noise, 12.0))
    mask = ndimage.binary_opening(mask, iterations=1)

    labels, num_features = ndimage.label(mask)
    if num_features == 0:
        return []

    slices = ndimage.find_objects(labels)
    scored: list[tuple[float, tuple[int, int, int, int]]] = []
    for idx, sl in enumerate(slices, start=1):
        if sl is None:
            continue
        ys, xs = sl
        y1, y2, x1, x2 = ys.start, ys.stop, xs.start, xs.stop
        bw, bh = x2 - x1, y2 - y1
        if min(bw, bh) < 24 or max(bw, bh) < 28:
            continue
        region = labels[sl] == idx
        area = int(region.sum())
        if area < 360:
            continue
        patch = gray[sl]
        excess = np.maximum(patch - bg_median, 0.0)
        peak = float(patch[region].max())
        # Reject bright stars with steep point-like cores and wide diffraction halos.
        half_max_area = int((excess[region] >= 0.5 * (peak - bg_median)).sum())
        if peak > 235 and (half_max_area < 28 or half_max_area / area < 0.06):
            continue
        flux = float(excess[region].sum())
        scored.append((flux, (x1, y1, x2, y2)))

    scored.sort(key=lambda item: item[0], reverse=True)
    selected: list[tuple[np.ndarray, tuple[int, int, int, int]]] = []
    for _, box in scored:
        if any(_iou(box, existing_box) > 0.25 for _, existing_box in selected):
            continue
        crop, _ = _crop_square(rgb, *box)
        selected.append((crop, box))
        if len(selected) >= max_detections:
            break
    return selected


class FieldScanner:
    def __init__(self, classifier: MorphologyClassifier):
        self.classifier = classifier

    @torch.inference_mode()
    def predict(self, content: bytes, max_detections: int = 16) -> dict:
        rgb_image: Image.Image = load_rgb_image(content)
        rgb = np.asarray(rgb_image)
        height, width = rgb.shape[:2]
        candidates = _extract_candidates(rgb, max_detections=max_detections)
        if not candidates:
            return {"width": width, "height": height, "detections": []}

        crops = [crop for crop, _ in candidates]
        pixels = np.stack([resize([crop], self.classifier.image_size)[0] for crop in crops])
        batch = torch.from_numpy(pixels).float().div_(255)
        probs = rotation_average(self.classifier.model, batch).softmax(dim=1)

        detections = []
        for (_, box), prob_row in zip(candidates, probs):
            scores, indices = prob_row.topk(3)
            matches = [
                {"label": MORPHOLOGY_CLASSES[i], "score": float(s)}
                for i, s in zip(indices.tolist(), scores.tolist())
            ]
            detections.append({
                "box": list(box),
                "label": matches[0]["label"],
                "score": matches[0]["score"],
                "matches": matches,
            })

        detections.sort(key=lambda d: d["score"], reverse=True)
        top_detections = [
            {"id": idx, **det}
            for idx, det in enumerate(detections[:max_detections], start=1)
        ]

        return {"width": width, "height": height, "detections": top_detections}
