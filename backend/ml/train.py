"""Train BeatNet on DS1 and keep the epoch with the best validation macro-F1."""
import argparse
import json

import numpy as np
import torch
from torch import nn

from app.loader import DATA_DIR
from .model import BeatNet
from .predict import MODEL_PATH, SIGNAL_DIR, classify
from .signal import CLASSES, beat_features
from .splits import TRAIN, VALIDATION


def load(records):
    xs, rrs, ys = [], [], []
    for rec in records:
        data = np.load(SIGNAL_DIR / f"{rec}.npz")
        labels = json.loads((DATA_DIR / f"{rec}.json").read_text())["beats"]
        x, rr = beat_features(data["signal"], data["samples"])
        xs.append(x)
        rrs.append(rr)
        ys.append(np.array([CLASSES.index(c) for c in labels]))
    return np.concatenate(xs), np.concatenate(rrs), np.concatenate(ys)


def macro_f1(truth, pred) -> float:
    scores = []
    for c in range(len(CLASSES)):
        support = (truth == c).sum()
        if support:
            tp = ((truth == c) & (pred == c)).sum()
            scores.append(2 * tp / (support + (pred == c).sum()))
    return float(np.mean(scores))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch", type=int, default=256)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    torch.manual_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    x, rr, y = load(TRAIN)
    vx, vrr, vy = load(VALIDATION)
    # Square-root inverse frequency: helps rare classes without swamping N.
    counts = np.bincount(y, minlength=len(CLASSES))
    weights = np.where(counts > 0, np.sqrt(len(y) / np.maximum(counts, 1)), 0)

    model = BeatNet().to(device)
    loss_fn = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32, device=device))
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-4)
    MODEL_PATH.parent.mkdir(exist_ok=True)
    best = -1.0

    for epoch in range(1, args.epochs + 1):
        model.train()
        total = 0.0
        for idx in torch.randperm(len(y)).split(args.batch):
            i = idx.numpy()
            if len(i) < 2:              # BatchNorm needs at least two samples
                continue
            logits = model(torch.from_numpy(x[i]).to(device), torch.from_numpy(rr[i]).to(device))
            loss = loss_fn(logits, torch.from_numpy(y[i]).to(device))
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total += loss.item() * len(i)

        model.cpu().eval()
        pred, _ = classify(model, vx, vrr)
        score = macro_f1(vy, np.array([CLASSES.index(c) for c in pred]))
        print(f"epoch {epoch:2d}  loss {total / len(y):.4f}  val macro-F1 {score:.4f}")
        if score > best:
            best = score
            torch.save(model.state_dict(), MODEL_PATH)
        model.to(device)

    print(f"Best validation macro-F1 {best:.4f}. Saved {MODEL_PATH}")


if __name__ == "__main__":
    main()
