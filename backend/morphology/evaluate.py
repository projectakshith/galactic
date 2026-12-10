"""Score the selected morphology checkpoint on the held-out sky groups."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import balanced_accuracy_score, classification_report, confusion_matrix

from backend.galaxy.data import MORPHOLOGY_CLASSES
from backend.galaxy.evaluate import wilson
from backend.galaxy.train import batches, device_for

from .model import MorphologyCNN
from .train import load_split, predictions


def evaluate(args) -> None:
    torch.set_num_threads(4)
    device = device_for(args.device)
    data = load_split(args.data)
    checkpoint = torch.load(args.checkpoint, map_location=device, weights_only=True)
    ids = data["ids"][data["test"]]
    if (ids.tolist() != checkpoint["test_ids"]
            or int(data["size"]) != checkpoint["size"]
            or str(data["source_sha256"]) != checkpoint["source_sha256"]
            or tuple(checkpoint["classes"]) != MORPHOLOGY_CLASSES):
        raise ValueError("Evaluation data does not match the checkpoint.")

    model = MorphologyCNN().to(device).eval()
    model.load_state_dict(checkpoint["weights"])
    targets, scores = predictions(model, batches(data, "test", args.batch_size), device)
    top_three = scores.topk(3, dim=1).indices
    predicted = top_three[:, 0]
    accuracy = int((predicted == targets).sum()) / len(targets)
    majority = np.bincount(data["labels"][data["train"]]).argmax()
    report = classification_report(
        targets, predicted, labels=range(len(MORPHOLOGY_CLASSES)),
        target_names=MORPHOLOGY_CLASSES, output_dict=True, zero_division=0,
    )
    result = {
        "class_order": MORPHOLOGY_CLASSES,
        "epoch": checkpoint["epoch"],
        "seed": checkpoint["seed"],
        "validation_macro_f1": checkpoint["validation_macro_f1"],
        "split_sizes": {name: len(data[name]) for name in ("train", "validation", "test")},
        "accuracy": accuracy,
        "accuracy_95_percent_wilson_interval": wilson(accuracy, len(targets)),
        "top_3_accuracy": int((top_three == targets[:, None]).any(dim=1).sum()) / len(targets),
        "macro_f1": report["macro avg"]["f1-score"],
        "balanced_accuracy": balanced_accuracy_score(targets, predicted),
        "majority_class_accuracy": int((targets == majority).sum()) / len(targets),
        "classification_report": report,
        "confusion_matrix": confusion_matrix(targets, predicted, labels=range(len(MORPHOLOGY_CLASSES))).tolist(),
    }
    report_path = args.checkpoint.with_name("test.json")
    report_path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("classification_report", "confusion_matrix")}, indent=2))
    print(f"Full report: {report_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/morphology.npz"))
    parser.add_argument("--checkpoint", type=Path, default=Path("runs/morphology/best.pt"))
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--device", choices=("auto", "cuda", "mps", "cpu"), default="auto")
    evaluate(parser.parse_args())
