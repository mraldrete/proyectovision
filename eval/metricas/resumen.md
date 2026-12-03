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

## Robustez (pendiente de llenar con `robustez.ipynb`)

| Perturbación | mAP50 |
|---|---|
| Baseline | 0.587 |
| Brillo 0.5 | ? |
| Brillo 1.5 | ? |
| Blur 2.0 | ? |
| Blur 4.0 | ? |
| Rotación 15° | ? |
| Rotación 30° | ? |
| Ruido 15 | ? |
| Ruido 30 | ? |

## Auditoría de subgrupos (pendiente de llenar con `auditoria_subgrupos.ipynb`)

| Subgrupo | n_imgs | mAP50 |
|---|---|---|
| Densidad baja | ? | ? |
| Densidad media | ? | ? |
| Densidad alta | ? | ? |
| Tamaño pequeño | ? | ? |
| Tamaño mediano | ? | ? |
| Tamaño grande | ? | ? |
