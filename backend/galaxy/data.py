"""Load the two Galaxy10 classes and prepare reproducible, disjoint splits."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlretrieve

import h5py
import numpy as np
import torch
from sklearn.cluster import DBSCAN
from sklearn.model_selection import StratifiedGroupKFold
from torch.nn import functional as F

SOURCE_URL = "https://zenodo.org/records/10845026/files/Galaxy10_DECals.h5"
SOURCE_SHA256 = "19aefc477c41bb7f77ff07599a6b82a038dc042f889a111b0d4d98bb755c1571"
CLASSES = ("Round smooth", "Merging")
MORPHOLOGY_CLASSES = (
    "Disturbed", "Merging", "Round smooth", "In-between smooth", "Cigar-shaped smooth",
    "Barred spiral", "Unbarred tight spiral", "Unbarred loose spiral",
    "Edge-on without bulge", "Edge-on with bulge",
)
SPLIT_SEED = 2026


def prepare(source: Path, output: Path, size: int = 96, morphology: bool = False) -> None:
    if not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        partial = source.with_suffix(".download")
        urlretrieve(SOURCE_URL, partial)
    else:
        partial = source
    with partial.open("rb") as file:
        fingerprint = hashlib.file_digest(file, "sha256").hexdigest()
    if fingerprint != SOURCE_SHA256:
        raise ValueError(f"Galaxy10 checksum mismatch for {partial}: {fingerprint}")
    if partial != source:
        partial.replace(source)

    images, labels, image_ids = [], [], []
    seen = {}
    conflicting = set()
    with h5py.File(source, "r") as catalog:
        original_labels = catalog["ans"][:]
        selected_labels = np.ones(len(original_labels), dtype=bool) if morphology else (
            np.isin(original_labels, [1, 2])
        )
        candidate_count = int(selected_labels.sum())
        coordinates = np.column_stack((catalog["dec"][:], catalog["ra"][:]))
        max_scale = float(catalog["pxscale"][:].max())
        cutouts = catalog["images"]
        original_width = cutouts.shape[1]
        block_size = cutouts.chunks[0]
        for start in range(0, len(cutouts), block_size):
            end = min(start + block_size, len(cutouts))
            indices = np.flatnonzero(selected_labels[start:end])
            if not len(indices):
                continue
            # Each compressed chunk holds many galaxies. Read it once for all selected rows.
            block = cutouts[start:end]
            selected = []
            for index in indices:
                image_id = start + index
                image = block[index]
                original_label = int(original_labels[image_id])
                label = original_label if morphology else int(original_label == 1)
                digest = hashlib.sha256(image).digest()
                if digest in seen:
                    first_position, first_label = seen[digest]
                    if first_label != label:
                        conflicting.add(first_position)
                    continue
                seen[digest] = (len(labels), label)
                selected.append(image)
                labels.append(label)
                image_ids.append(image_id)
            if selected:
                images.extend(resize(selected, size))

    keep = np.ones(len(labels), dtype=bool)
    keep[list(conflicting)] = False
    targets = np.array(labels)[keep]
    image_ids = np.array(image_ids)[keep]
    pixels = np.stack(images)[keep]
    # Group overlap candidates using the diagonal of the widest square cutout.
    overlap_radius = np.deg2rad(np.sqrt(2) * original_width * max_scale / 3600)
    groups = DBSCAN(eps=overlap_radius, min_samples=1, metric="haversine").fit_predict(
        np.deg2rad(coordinates[image_ids])
    )
    splitter = StratifiedGroupKFold(n_splits=20, shuffle=True, random_state=SPLIT_SEED)
    folds = [fold for _, fold in splitter.split(targets, targets, groups)]
    train = np.concatenate(folds[6:])
    validation = np.concatenate(folds[3:6])
    test = np.concatenate(folds[:3])
    classes = MORPHOLOGY_CLASSES if morphology else CLASSES
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".tmp")
    with temporary.open("wb") as file:
        np.savez(
            file, images=pixels, labels=targets, ids=image_ids, train=train,
            validation=validation, test=test, groups=groups, source_sha256=fingerprint, size=size,
            candidate_count=candidate_count, conflicting_groups=len(conflicting), classes=classes,
        )
    temporary.replace(output)
    print(f"Excluded {candidate_count - len(targets)} rows from duplicate cutouts "
          f"({len(conflicting)} groups with conflicting labels)", flush=True)
    for name, indices in (("train", train), ("validation", validation), ("test", test)):
        counts = np.bincount(targets[indices], minlength=len(classes))
        print(f"{name}: {dict(zip(classes, counts.tolist()))}", flush=True)


def resize(images: list[np.ndarray], size: int) -> np.ndarray:
    batch = torch.from_numpy(np.stack(images)).permute(0, 3, 1, 2).float()
    pixels = F.interpolate(batch, size=(size, size), mode="bilinear", align_corners=False,
                           antialias=True)
    return pixels.round().to(torch.uint8).numpy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/Galaxy10_DECals.h5"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--size", type=int, default=96)
    parser.add_argument("--morphology", action="store_true", help="Use all ten galaxy types.")
    args = parser.parse_args()
    torch.set_num_threads(4)
    default_output = "data/morphology.npz" if args.morphology else "data/galaxies.npz"
    prepare(args.source, args.output or Path(default_output), args.size, args.morphology)
