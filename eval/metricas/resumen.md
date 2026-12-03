# Métricas finales — YOLO11n / HARV v2

## Test set (17 imágenes, 290 instancias)

| Métrica | Valor |
|---|---|
| mAP@0.5 | 0.587 |
| mAP@0.5:0.95 | 0.192 |
| Precision | 0.645 |
| Recall | 0.555 |
| F1 (macro) | 0.596 |

## Comparación de arquitecturas

| Modelo | Dataset | mAP50 (test) | P | R | Params | Tamaño |
|---|---|---|---|---|---|---|
| YOLOv8n | HARV v2 | 0.512 | 0.610 | 0.510 | 3.0 M | 6.2 MB |
| **YOLO11n** | **HARV v2** | **0.587** | **0.645** | **0.555** | **2.58 M** | **5.5 MB** |
| YOLOv8n | BONA | 0.036 | 0.022 | 0.532 | 3.0 M | 6.0 MB |

