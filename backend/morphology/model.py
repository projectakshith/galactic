"""A residual CNN for the ten Galaxy10 morphology classes."""

import torch
from torch import nn
from torch.nn import functional as F

from backend.galaxy.data import MORPHOLOGY_CLASSES
from backend.galaxy.model import ResidualBlock, conv


class RefinementBlock(nn.Module):
    def __init__(self, channels: int):
        super().__init__()
        self.layers = nn.Sequential(conv(channels, channels), nn.SiLU(), conv(channels, channels))

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        return F.silu(features + self.layers(features))


class MorphologyCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            conv(3, 24, stride=2),
            nn.SiLU(),
            ResidualBlock(24, 48),
            RefinementBlock(48),
            ResidualBlock(48, 96),
            RefinementBlock(96),
            ResidualBlock(96, 160),
            RefinementBlock(160),
        )
        self.classifier = nn.Sequential(nn.Dropout(0.2), nn.Linear(320, len(MORPHOLOGY_CLASSES)))

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        features = self.features(images)
        pooled = torch.cat((features.mean(dim=(2, 3)), features.amax(dim=(2, 3))), dim=1)
        return self.classifier(pooled)
