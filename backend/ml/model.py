"""1D CNN + BiLSTM beat classifier (AAMI classes N, S, V, F, Q)."""
import torch
from torch import nn


def _block(c_in: int, c_out: int, k: int) -> nn.Sequential:
    return nn.Sequential(
        nn.Conv1d(c_in, c_out, k, padding=k // 2),
        nn.BatchNorm1d(c_out),
        nn.ReLU(),
        nn.MaxPool1d(2),
    )


class BeatNet(nn.Module):
    def __init__(self, n_classes: int = 5, n_rr: int = 4):
        super().__init__()
        self.cnn = nn.Sequential(_block(1, 32, 7), _block(32, 64, 5), _block(64, 128, 5))
        self.lstm = nn.LSTM(128, 64, batch_first=True, bidirectional=True)
        self.head = nn.Sequential(
            nn.Linear(128 + n_rr, 64), nn.ReLU(), nn.Dropout(0.3), nn.Linear(64, n_classes)
        )

    def forward(self, x: torch.Tensor, rr: torch.Tensor) -> torch.Tensor:
        features = self.cnn(x).transpose(1, 2)          # [batch, time, channels]
        out, _ = self.lstm(features)
        return self.head(torch.cat([out.mean(dim=1), rr], dim=1))
