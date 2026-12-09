"""Train a scratch GalaxyCNN and select its checkpoint using validation only."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import average_precision_score, roc_curve
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, TensorDataset

from .data import CLASSES
from .model import GalaxyCNN, rotation_average


def device_for(name: str) -> torch.device:
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else (
            "mps" if torch.backends.mps.is_available() else "cpu"
        )
    return torch.device(name)


def batches(data, split: str, batch_size: int, shuffle: bool = False) -> DataLoader:
    indices = data[split]
    dataset = TensorDataset(
        torch.from_numpy(data["images"][indices]),
        torch.from_numpy(data["labels"][indices]).float(),
    )
    return DataLoader(dataset, batch_size=batch_size, shuffle=shuffle)


def orient(images: torch.Tensor, angles: torch.Tensor) -> torch.Tensor:
    cos, sin, zero = angles.cos(), angles.sin(), torch.zeros_like(angles)
    matrix = torch.stack((cos, -sin, zero, sin, cos, zero), dim=1).reshape(-1, 2, 3)
    grid = F.affine_grid(matrix, images.shape, align_corners=False)
    return F.grid_sample(images, grid, padding_mode="reflection", align_corners=False)


def augment(images: torch.Tensor) -> torch.Tensor:
    angles = torch.rand(len(images), device=images.device) * (2 * torch.pi)
    flip = torch.rand(len(images), 1, 1, 1, device=images.device) < 0.5
    return orient(torch.where(flip, images.flip(-1), images), angles)


@torch.inference_mode()
def predictions(model, loader, device, angle: int | None = None):
    logits, targets = [], []
    for images, labels in loader:
        images = images.to(device, torch.float32).div_(255)
        if angle is None:
            scores = rotation_average(model, images)
        else:
            angles = images.new_full((len(images),), angle * torch.pi / 180)
            scores = model(orient(images, angles) if angle else images)
        logits.append(scores.cpu())
        targets.append(labels)
    return torch.cat(targets).numpy(), torch.cat(logits).numpy()


def train(args) -> None:
    torch.manual_seed(args.seed)
    torch.set_num_threads(4)
    device = device_for(args.device)
    with np.load(args.data) as archive:
        data = dict(archive)
    args.run.mkdir(parents=True, exist_ok=False)
    training = batches(data, "train", args.batch_size, shuffle=True)
    validation = batches(data, "validation", args.batch_size)
    model = GalaxyCNN().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.01)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, args.epochs, eta_min=0.0001)
    loss_fn = nn.BCEWithLogitsLoss()
    best_score = -1.0
    history = []
    print(f"Training on {device} with {sum(p.numel() for p in model.parameters()):,} parameters", flush=True)
    for epoch in range(1, args.epochs + 1):
        model.train()
        loss_total = torch.zeros((), device=device)
        for images, labels in training:
            images = augment(images.to(device, torch.float32).div_(255))
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(images), labels.to(device))
            loss.backward()
            optimizer.step()
            loss_total += loss.detach() * len(labels)
        schedule.step()
        model.eval()
        targets, scores = predictions(model, validation, device)
        ap = float(average_precision_score(targets, scores))
        record = {"epoch": epoch, "train_loss": loss_total.item() / len(training.dataset),
                  "validation_ap": ap}
        history.append(record)
        print(json.dumps(record), flush=True)
        if ap > best_score:
            best_score = ap
            fpr, tpr, thresholds = roc_curve(targets, scores, drop_intermediate=False)
            best_index = np.argmax((tpr - fpr)[1:]) + 1
            checkpoint = {
                "weights": model.state_dict(), "threshold": float(thresholds[best_index]),
                "epoch": epoch, "validation_ap": ap, "size": int(data["size"]),
                "classes": CLASSES, "test_ids": data["ids"][data["test"]].tolist(),
                "source_sha256": str(data["source_sha256"]), "seed": args.seed,
            }
            temporary = args.run / "best.tmp"
            torch.save(checkpoint, temporary)
            temporary.replace(args.run / "best.pt")
        (args.run / "history.json").write_text(json.dumps(history, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/galaxies.npz"))
    parser.add_argument("--run", type=Path, default=Path("runs/galaxy-cnn"))
    parser.add_argument("--epochs", type=int, default=35)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--device", choices=("auto", "cuda", "mps", "cpu"), default="auto")
    train(parser.parse_args())
