"""Compact residual CNN with a single merger logit."""

import torch
from torch import nn
from torch.nn import functional as F


def conv(in_channels: int, out_channels: int, stride: int = 1) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv2d(in_channels, out_channels, 3, stride, padding=1, bias=False),
        nn.BatchNorm2d(out_channels),
    )


class ResidualBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int):
        super().__init__()
        self.main = nn.Sequential(
            conv(in_channels, out_channels, stride=2),
            nn.SiLU(),
            conv(out_channels, out_channels),
        )
        self.skip = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, 1, stride=2, bias=False),
            nn.BatchNorm2d(out_channels),
        )

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        return F.silu(self.main(images) + self.skip(images))


class GalaxyCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            conv(3, 24, stride=2),
            nn.SiLU(),
            ResidualBlock(24, 48),
            ResidualBlock(48, 96),
            ResidualBlock(96, 128),
        )
        self.classifier = nn.Sequential(nn.Dropout(0.2), nn.Linear(128, 1))

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        return self.classifier(self.features(images).mean(dim=(2, 3))).squeeze(1)


def rotation_average(model: GalaxyCNN, images: torch.Tensor) -> torch.Tensor:
    return torch.stack([model(images.rot90(turn, (-2, -1))) for turn in range(4)]).mean(0)
