"""Rank galaxy types for a single telescope image."""

from pathlib import Path

import torch

from backend.galaxy.data import MORPHOLOGY_CLASSES
from backend.galaxy.inference import image_batch
from backend.galaxy.model import rotation_average

from .model import MorphologyCNN


class MorphologyClassifier:
    def __init__(self, path: Path):
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        if tuple(checkpoint["classes"]) != MORPHOLOGY_CLASSES:
            raise ValueError("Unexpected galaxy morphology labels in the checkpoint.")
        self.model = MorphologyCNN().eval()
        self.model.load_state_dict(checkpoint["weights"])
        self.image_size = checkpoint["size"]

    @torch.inference_mode()
    def predict(self, content: bytes) -> dict:
        images = image_batch(content, self.image_size)
        scores, indices = rotation_average(self.model, images).softmax(dim=1)[0].topk(3)
        matches = [
            {"label": MORPHOLOGY_CLASSES[index], "score": score}
            for index, score in zip(indices.tolist(), scores.tolist())
        ]
        return {"label": matches[0]["label"], "matches": matches}
