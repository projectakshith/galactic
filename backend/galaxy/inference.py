"""Classify an uploaded RGB image with the saved GalaxyCNN."""

from io import BytesIO
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps, UnidentifiedImageError

from .data import resize
from .model import GalaxyCNN, rotation_average

IMAGE_FORMATS = ("JPEG", "PNG", "WEBP")
MAX_IMAGE_PIXELS = 16_000_000


class InvalidImage(ValueError):
    pass


def load_rgb_image(content: bytes) -> Image.Image:
    try:
        with Image.open(BytesIO(content), formats=IMAGE_FORMATS) as image:
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise InvalidImage("Use an image with at most 16 megapixels.")
            if getattr(image, "n_frames", 1) != 1:
                raise InvalidImage("Use a single-frame image.")
            rgb = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise InvalidImage("Choose a valid JPG, PNG, or WebP image.") from error

    gray = np.asarray(rgb.convert("L"), dtype=np.float32)
    median = float(np.median(gray))
    zero_diff = float(np.mean(np.abs(np.diff(gray, axis=1)) == 0))
    if median > 110 or zero_diff > 0.88:
        raise InvalidImage("Upload a dark-sky telescope image rather than a screenshot or graphic.")
    return rgb


def image_batch(content: bytes, image_size: int) -> torch.Tensor:
    rgb = load_rgb_image(content)
    square = ImageOps.fit(rgb, (min(rgb.size),) * 2)
    pixels = resize([np.asarray(square)], image_size)
    return torch.from_numpy(pixels).float().div_(255)


class GalaxyClassifier:
    def __init__(self, checkpoint_path: Path):
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
        self.model = GalaxyCNN().eval()
        self.model.load_state_dict(checkpoint["weights"])
        self.image_size = checkpoint["size"]
        self.classes = checkpoint["classes"]
        self.threshold = checkpoint["threshold"]

    @torch.inference_mode()
    def predict(self, content: bytes) -> dict:
        batch = image_batch(content, self.image_size)
        score = rotation_average(self.model, batch)[0]
        return {
            "label": self.classes[int(score.item() >= self.threshold)],
            "mergerScore": score.sigmoid().item(),
        }
