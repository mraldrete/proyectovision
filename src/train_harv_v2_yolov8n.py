"""Control: YOLOv8n sobre HARV v2 (aísla efecto arquitectura vs dataset)."""
import random
from pathlib import Path
import numpy as np
import torch
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)

device = "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Device: {device}")

model = YOLO(str(ROOT / "yolov8n.pt"))
results = model.train(
    data=str(ROOT / "data/harv_yolo_v2/data.yaml"),
    epochs=45,
    imgsz=512,
    batch=8,
    patience=15,
    lr0=0.01,
    lrf=0.01,
    cos_lr=True,
    mosaic=1.0,
    mixup=0.1,
    scale=0.5,
    fliplr=0.5,
    flipud=0.5,
    max_det=300,
    seed=SEED,
    device=device,
    project=str(ROOT / "runs_harv"),
    name="yolov8n_harv_v2",
    exist_ok=True,
    plots=True,
)
