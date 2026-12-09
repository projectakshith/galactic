"""Load the two Galaxy10 classes and prepare reproducible, disjoint splits."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlretrieve

import h5py
import numpy as np
import torch
from sklearn.model_selection import train_test_split
from torch.nn import functional as F

SOURCE_URL = "https://zenodo.org/records/10845026/files/Galaxy10_DECals.h5"
SOURCE_SHA256 = "19aefc477c41bb7f77ff07599a6b82a038dc042f889a111b0d4d98bb755c1571"
CLASSES = ("Round smooth", "Merging")
SPLIT_SEED = 2026


def prepare(source: Path, output: Path, size: int = 96) -> None:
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
    with h5py.File(source, "r") as catalog:
        original_labels = catalog["ans"][:]
        for image_id in np.flatnonzero(np.isin(original_labels, [1, 2])):
            image = catalog["images"][image_id]
            label = int(original_labels[image_id] == 1)
            digest = hashlib.sha256(image).digest()
            if digest in seen:
                if seen[digest] != label:
                    raise ValueError(f"Duplicate image with conflicting labels: {image_id}")
                continue
            seen[digest] = label
            images.append(image)
            labels.append(label)
            image_ids.append(image_id)
            # Resize in chunks to keep memory bounded on Colab and local machines.
            if len(images) % 128 == 0:
                images[-128:] = resize(images[-128:], size)
    remainder = len(images) % 128
    if remainder:
        images[-remainder:] = resize(images[-remainder:], size)

    targets = np.array(labels)
    train, holdout = train_test_split(
        np.arange(len(targets)), test_size=0.30, stratify=targets, random_state=SPLIT_SEED
    )
    validation, test = train_test_split(
        holdout, test_size=0.50, stratify=targets[holdout], random_state=SPLIT_SEED
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".tmp")
    with temporary.open("wb") as file:
        np.savez(
            file, images=np.stack(images), labels=targets, ids=image_ids, train=train,
            validation=validation, test=test, source_sha256=fingerprint, size=size,
        )
    temporary.replace(output)
    for name, indices in (("train", train), ("validation", validation), ("test", test)):
        print(f"{name}: {dict(zip(CLASSES, np.bincount(targets[indices]).tolist()))}", flush=True)


def resize(images: list[np.ndarray], size: int) -> np.ndarray:
    batch = torch.from_numpy(np.stack(images)).permute(0, 3, 1, 2).float()
    pixels = F.interpolate(batch, size=(size, size), mode="bilinear", align_corners=False,
                           antialias=True)
    return pixels.round().to(torch.uint8).numpy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/Galaxy10_DECals.h5"))
    parser.add_argument("--output", type=Path, default=Path("data/galaxies.npz"))
    parser.add_argument("--size", type=int, default=96)
    args = parser.parse_args()
    torch.set_num_threads(4)
    prepare(args.source, args.output, args.size)
