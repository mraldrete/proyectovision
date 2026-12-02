"""Entrena YOLOv8s con el mismo dataset para comparar arquitecturas."""
import random, numpy as np, torch
from ultralytics import YOLO

SEED = 42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)

device = "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Device: {device}")

model = YOLO("yolov8s.pt")   # más grande que yolov8n
results = model.train(
    data="data/bona_yolo_v4/data.yaml",
    epochs=50,
    imgsz=640,
    batch=8,
    patience=20,
    lr0=0.01,
    seed=SEED,
    device=device,
    project="runs_bona",
    name="yolov8s_bona",
    exist_ok=True,
    plots=True,
)