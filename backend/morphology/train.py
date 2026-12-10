"""Train the ten-class Galaxy10 CNN and select weights by validation macro F1."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import f1_score
from torch import nn
from torch.optim.swa_utils import AveragedModel, get_ema_multi_avg_fn

from backend.galaxy.data import MORPHOLOGY_CLASSES
from backend.galaxy.model import rotation_average
from backend.galaxy.train import augment, batches, device_for

from .model import MorphologyCNN


def load_split(path: Path) -> dict:
    with np.load(path) as archive:
        if tuple(archive["classes"].tolist()) != MORPHOLOGY_CLASSES:
            raise ValueError("Prepare the ten-class dataset with --morphology first.")
        return dict(archive)


@torch.inference_mode()
def predictions(model, loader, device):
    targets, scores = [], []
    for images, labels in loader:
        images = images.to(device, torch.float32).div_(255)
        scores.append(rotation_average(model, images).cpu())
        targets.append(labels.long())
    return torch.cat(targets), torch.cat(scores)


def train(args) -> None:
    torch.manual_seed(args.seed)
    torch.set_num_threads(4)
    device = device_for(args.device)
    data = load_split(args.data)
    training = batches(data, "train", args.batch_size, shuffle=True)
    validation = batches(data, "validation", args.batch_size)
    model = MorphologyCNN().to(device)
    moving_average = AveragedModel(model, multi_avg_fn=get_ema_multi_avg_fn(0.98), use_buffers=True)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.01)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=0.002, epochs=args.epochs, steps_per_epoch=len(training), pct_start=0.15,
    )
    counts = np.bincount(data["labels"][data["train"]], minlength=len(MORPHOLOGY_CLASSES))
    weights = torch.tensor((counts.mean() / counts) ** 0.35, device=device, dtype=torch.float32)
    loss_fn = nn.CrossEntropyLoss(weight=weights, label_smoothing=0.02)
    args.run.mkdir(parents=True, exist_ok=False)
    best_f1 = -1.0
    history = []

    print(f"Training on {device} with {sum(p.numel() for p in model.parameters()):,} parameters", flush=True)
    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = torch.zeros((), device=device)
        for images, targets in training:
            images = augment(images.to(device, torch.float32).div_(255))
            brightness = images.new_empty((len(images), 1, 1, 1)).uniform_(0.88, 1.12)
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model((images * brightness).clamp_(0, 1)), targets.to(device, torch.long))
            loss.backward()
            optimizer.step()
            schedule.step()
            moving_average.update_parameters(model)
            total_loss += loss.detach() * len(targets)

        moving_average.eval()
        targets, scores = predictions(moving_average.module, validation, device)
        predicted = scores.argmax(1)
        macro_f1 = f1_score(targets, predicted, average="macro", zero_division=0)
        record = {
            "epoch": epoch, "train_loss": total_loss.item() / len(training.dataset),
            "validation_accuracy": float((targets == predicted).float().mean()),
            "validation_macro_f1": macro_f1,
        }
        history.append(record)
        print(json.dumps(record), flush=True)
        if macro_f1 > best_f1:
            best_f1 = macro_f1
            checkpoint = {
                "weights": moving_average.module.state_dict(), "classes": MORPHOLOGY_CLASSES,
                "epoch": epoch, "seed": args.seed, "size": int(data["size"]),
                "test_ids": data["ids"][data["test"]].tolist(),
                "source_sha256": str(data["source_sha256"]), "validation_macro_f1": macro_f1,
            }
            temporary = args.run / "best.tmp"
            torch.save(checkpoint, temporary)
            temporary.replace(args.run / "best.pt")
        (args.run / "history.json").write_text(json.dumps(history, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/morphology.npz"))
    parser.add_argument("--run", type=Path, default=Path("runs/morphology"))
    parser.add_argument("--epochs", type=int, default=45)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--device", choices=("auto", "cuda", "mps", "cpu"), default="auto")
    train(parser.parse_args())
