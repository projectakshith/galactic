"""Evaluate a frozen checkpoint on the held-out Galaxy10 images."""

import argparse
import json
from math import sqrt
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import (
    accuracy_score, average_precision_score, balanced_accuracy_score,
    classification_report, confusion_matrix, roc_auc_score,
)

from .data import CLASSES
from .model import GalaxyCNN
from .train import batches, device_for, predictions


def wilson(accuracy: float, total: int) -> list[float]:
    z = 1.96
    center = accuracy + z**2 / (2 * total)
    radius = z * sqrt(accuracy * (1 - accuracy) / total + z**2 / (4 * total**2))
    scale = 1 + z**2 / total
    return [(center - radius) / scale, (center + radius) / scale]


def evaluate(args) -> None:
    device = device_for(args.device)
    torch.set_num_threads(4)
    checkpoint = torch.load(args.checkpoint, map_location=device, weights_only=True)
    with np.load(args.data) as archive:
        data = dict(archive)
    if (data["ids"][data["test"]].tolist() != checkpoint["test_ids"]
            or int(data["size"]) != checkpoint["size"]
            or str(data["source_sha256"]) != checkpoint["source_sha256"]):
        raise ValueError("Evaluation data does not match the checkpoint")
    model = GalaxyCNN().to(device)
    model.load_state_dict(checkpoint["weights"])
    model.eval()
    test = batches(data, "test", args.batch_size)
    targets, scores = predictions(model, test, device)
    threshold = checkpoint["threshold"]
    predicted = scores >= threshold
    accuracy = accuracy_score(targets, predicted)
    majority_class = int(np.mean(data["labels"][data["train"]]) >= 0.5)
    result = {
        "checkpoint_epoch": checkpoint["epoch"],
        "seed": checkpoint["seed"],
        "validation_ap": checkpoint["validation_ap"],
        "test_size": len(targets),
        "class_order": CLASSES,
        "accuracy": accuracy,
        "accuracy_95_percent_wilson_interval": wilson(accuracy, len(targets)),
        "majority_class_accuracy": float(np.mean(targets == majority_class)),
        "balanced_accuracy": balanced_accuracy_score(targets, predicted),
        "average_precision": average_precision_score(targets, scores),
        "roc_auc": roc_auc_score(targets, scores),
        "confusion_matrix": confusion_matrix(targets, predicted, labels=[0, 1]).tolist(),
        "classification_report": classification_report(
            targets, predicted, labels=[0, 1], target_names=CLASSES,
            output_dict=True, zero_division=0,
        ),
        "single_view": {},
    }
    reference = None
    for angle in (0, 45, 90, 135, 180):
        _, rotated = predictions(model, test, device, angle=angle)
        labels = rotated >= threshold
        if reference is None:
            reference = labels
        result["single_view"][angle] = {
            "accuracy": accuracy_score(targets, labels),
            "changed_fraction": float(np.mean(labels != reference)),
        }
    report = json.dumps(result, indent=2) + "\n"
    args.checkpoint.with_name("test.json").write_text(report)
    np.savez(args.checkpoint.with_name("test_predictions.npz"),
             ids=data["ids"][data["test"]], targets=targets, logits=scores, labels=predicted)
    print(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/galaxies.npz"))
    parser.add_argument("--checkpoint", type=Path, default=Path("runs/galaxy-cnn/best.pt"))
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--device", choices=("auto", "cuda", "mps", "cpu"), default="auto")
    evaluate(parser.parse_args())
