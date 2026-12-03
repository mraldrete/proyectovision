# Model Card — Detector de árboles en ortofotos satelitales (YOLO11n / HARV v2)

## 1. Detalles del modelo

| Campo | Valor |
|---|---|
| **Arquitectura** | YOLO11n (Ultralytics), fine-tuning desde pesos COCO |
| **Parámetros** | 2.58 M |
| **Tamaño del archivo** | 5.5 MB |
| **GFLOPs** | 6.3 |
| **Entrada** | Imagen RGB 512×512 |
| **Salida** | Bounding boxes con clase `tree` y confianza |
| **Entrenamiento** | 45 épocas, `imgsz=512`, `batch=8`, `cos_lr=True`, `patience=15`, `seed=42` |
| **Dataset** | NEON HARV v2 (440 train / 34 val / 17 test) |
| **Hardware** | MacBook Air M1, 16 GB, MPS (Metal) |
| **Pesos** | `runs_harv/yolo11n_harv_v2/weights/best.pt` |
| **Fecha** | [fecha de la entrega] |

## 2. Uso previsto

- Conteo automático de árboles sobre ortofotomapas de resolución ~0.1 m/px en **bosque templado** (HARV, Massachusetts).
- Apoyo a inventarios forestales municipales, ONG de reforestación o empresas silvícolas.
- Demo educativa en app de escritorio (PySide6) para subir una ortofoto y contar árboles.
- **Siempre con revisión humana** antes de cualquier decisión.

## 3. Uso no previsto

- Vigilancia de personas o vehículos.
- Imágenes de dron a baja altura, nocturnas, con nubes o nieve.
- Selvas tropicales, bosques boreales o zonas áridas (fuera de dominio).
- Decisiones legales o de valoración económica sin revisión humana.
- Producción autónoma sin supervisión.

## 4. Métricas (test set, 17 imágenes)

| Métrica | Valor |
|---|---|
| **mAP@0.5** | **0.587** |
| mAP@0.5:0.95 | 0.192 |
| **Precision** | **0.645** |
| **Recall** | **0.555** |
| F1 (macro) | 0.596 |
| Latencia (MPS) | 22.6 ms/img |

### Comparación de arquitecturas (misma data, mismo test)

| Modelo | Dataset | mAP50 (test) | mAP50-95 (test) | P | R | Params | Tamaño |
|---|---|---|---|---|---|---|---|
| YOLOv8n | HARV v2 | 0.512 | 0.163 | 0.610 | 0.510 | 3.0 M | 6.2 MB |
| **YOLO11n (elegido)** | **HARV v2** | **0.587** | **0.192** | **0.645** | **0.555** | **2.58 M** | **5.5 MB** |
| YOLOv8n | BONA (baseline) | 0.036 | 0.011 | 0.022 | 0.532 | 3.0 M | 6.0 MB |

**Justificación:** YOLO11n da +0.075 mAP50 sobre YOLOv8n con 14% menos parámetros y 11% menos tamaño. YOLOv8s se descartó porque MPS no soporta su memoria (OOM, 20+ min/época).

## 5. Sesgos identificados

- **Geográfico:** entrenado solo en HARV (Massachusetts, bosque templado). No validado en Latinoamérica, trópico ni bosque boreal.
- **De resolución:** sensible a cambios de GSD (ground sample distance). Entrenado a 0.1 m/px.
- **Estacional:** solo ortofoto 2019. No se evaluó nieve, sequía ni otoño extremo.
- **De clase:** no distingue especie ni salud del árbol. Solo detecta "árbol".
- **De GT:** train con `algorithmic` (ForestGEO deepforest), no 100% humano. Puede heredar errores de DeepForest.
- **De test:** 17 imágenes → alta varianza en mAP (±0.03).

## 6. Mitigaciones concretas

- **Umbral de confianza ajustable** en la app (10–90%, default 30%) para que el usuario controle el trade-off precision/recall.
- **Test enmascarado** (gris 114 fuera de parcelas) para reducir falsos positivos por árboles vecinos sin etiqueta.
- **Split espacial** (Oeste train / Este val + 55 m buffer) para evitar fuga.
- **Advertencia en UI** cuando la confianza media del frame cae por debajo de 0.3.
- **Revisión humana obligatoria** antes de cualquier decisión de tala o valoración.

## 7. Limitaciones

- **mAP50 = 0.587** en test. Es usable con revisión humana, no autónomo.
- **Recall = 0.555:** detecta ~55% de los árboles reales. Los falsos negativos se concentran en copas solapadas.
- **Test de 17 imágenes:** alta varianza. Un solo acierto mueve el mAP ±0.03.
- **Un solo sitio** (HARV). No generaliza a otros sitios sin reentrenar.
- **Train con GT algorítmico** (81% del dataset NEON), no 100% humano.
- **No distingue especie ni salud** del árbol.

## 8. Consideraciones éticas

- **No usar para vigilancia** de personas, vehículos o actividades.
- **No usar en producción autónoma** sin revisión humana.
- **Datos:** CC-BY-4.0, sin datos personales (las ortofotos no contienen rostros identificables).
- **Sesgo geográfico:** el modelo no fue validado en Latinoamérica; no asumir que funciona en otros ecosistemas.
- **Transparencia:** se documentan los 4 baselines BONA (v1→v4) y los 3 runs HARV (A, B, C) con sus causas, incluyendo el fracaso de BONA (mAP=0.036).

## 9. Uso de IA generativa y créditos

- **IA generativa:** ChatGPT/Claude usados para redacción de documentación, revisión de código y generación de plantillas de scripts.
- **Código de terceros:**
  - Ultralytics YOLOv8/YOLO11 (AGPL-3.0).
  - PySide6 (LGPL).
  - Hugging Face `datasets`, `geopandas`, `rasterio`, `fiona`.
  - `onnx`, `onnxruntime`, `onnxscript`.
- **Dataset:** Weinstein et al. (2024), *Individual canopy tree species maps for the National Ecological Observatory Network*, PLoS Biology. NEON Tree Crowns DTA (CC-BY-4.0).
- **NEON:** National Ecological Observatory Network (ortofotos y datos VST, CC-BY-4.0).
- **ForestGEO:** Forest Global Earth Observatory (parcelas de entrenamiento).

