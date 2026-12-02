"""
Entrenamiento baseline YOLOv8n sobre HARV v1 (Opción A: imgsz=512, 50 épocas).
Conserva intactos los experimentos anteriores en runs_bona/.

Uso:
    .venv_yolo/bin/python src/train_harv_v1.py
"""
import random
from pathlib import Path
import numpy as np
import torch
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

device = "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Device: {device}")

weights = ROOT / "yolov8n.pt"
model = YOLO(str(weights) if weights.exists() else "yolov8n.pt")

results = model.train(
    data=str(ROOT / "data/harv_yolo_v1/data.yaml"),
    epochs=50,
    imgsz=512,
    batch=8,
    patience=15,
    lr0=0.01,
    lrf=0.01,
    mosaic=1.0,
    mixup=0.1,
    scale=0.5,
    fliplr=0.5,
    flipud=0.5,
    max_det=300,
    seed=SEED,
    device=device,
    project=str(ROOT / "runs_harv"),
    name="yolov8n_harv_v1",
    exist_ok=True,
    plots=True,
)
