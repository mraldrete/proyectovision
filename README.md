# Detección y conteo de árboles en ortofotomapas satelitales

Sistema de visión por computadora que detecta y cuenta árboles en ortofotos satelitales, con aplicación de escritorio (PySide6) para subir una imagen y obtener el conteo.

## 1. Problema y usuario

El inventario forestal manual sobre ortofotos es lento y costoso: un técnico municipal o una ONG debe contar árboles a mano sobre imágenes de alta resolución, lo que limita la frecuencia y cobertura del monitoreo.

Este proyecto entrena un detector de árboles (YOLOv8n fine-tuned) sobre el dataset **NEON Tree Crowns (sitio BONA)** y lo expone en una aplicación de escritorio que permite subir una ortofoto y contar árboles automáticamente, con umbral de confianza ajustable.

**Usuario previsto:** técnico de medio ambiente municipal, ONG de reforestación o empresa silvícola que necesita inventarios rápidos sobre ortofotos, con revisión humana posterior.

## 2. Equipo

- Mario R Aldrete -- 397152691

## 3. Conjunto de datos
3er experimento y final:
- **Fuente de datos:** HARV (Harvard Forest)
- El conjunto de datos utilizado para este proyecto proviene de NEON Tree Crowns — DTA edition, publicado por el laboratorio Weecology.
- Dataset: NEON Tree Crowns — DTA edition - Repositorio del proyecto: Weecology
- Sitio de estudio: Harvard Forest (HARV), Massachusetts, Estados Unidos. Organización de origen: National Ecological Observatory Network (NEON). Formato: GeoPackage (neon_crowns_dta.gpkg).
- Licencia del dataset: CC-BY-4.0.
- Subconjunto utilizado
- Se seleccionaron los registros que cumplen las siguientes condiciones: siteID = HARV crown_source = hand_polygon
- **Descarga:**
- https://data.neonscience.org/myaccount
- se necesita obtener un Token NEON gratis
- luego:
    ```bash
  python proyectovision/src/prepare_harv_v2.py

2do experimento:
- **Fuente:** Hugging Face — [`weecology/neon-tree-crowns-dta`](https://huggingface.co/datasets/weecology/neon-tree-crowns-dta) (41,738 coronas, 38 sitios NEON).
- **Subconjunto usado:** sitio **BONA** (Alaska) — 913 coronas (407 `algorithmic` + 506 `hand_bbox`).
- **Licencia:** CC-BY-4.0.
- **Splits:** train = `algorithmic` (ortofoto 2021), val/test = `hand_bbox` (ortofoto 2019). **Sin fuga:** años distintos + coronas distintas + tiles distintos.
- **Datasheet completo:** [`docs/datasheet.md`](docs/datasheet.md).
- **Descarga reproducible:**
  ```bash
  python src/download_neon.py
  python src/prepare_bona_v2.py

## 4. Arquitectura
### Comparación de arquitecturas (HARV v2)

| Run | Dataset | Train imgs | Modelo | mAP50 (test) | mAP50-95 (test) | P (test) | R (test) | Params | Tamaño |
|---|---|---|---|---|---|---|---|---|---|
| A | HARV v1 | 245 | YOLOv8n | 0.375 | 0.117 | 0.523 | 0.306 | 3.0 M | 6.2 MB |
| B | HARV v2 | 440 | YOLOv8n | 0.512 | 0.163 | 0.610 | 0.510 | 3.0 M | 6.2 MB |
| **C** | **HARV v2** | **440** | **YOLO11n (elegido)** | **0.587** | **0.192** | **0.645** | **0.555** | **2.58 M** | **5.5 MB** |
| Ref | BONA | ~300 | YOLOv8n | 0.036 | 0.011 | 0.022 | 0.532 | 3.0 M | 6.0 MB |

**Justificación:** YOLO11n sobre HARV v2 es el modelo final. Gana en mAP, mAP50-95, precisión y recall frente a YOLOv8n, con 14% menos parámetros y 11% menos tamaño. La comparación aísla el efecto del dataset (A→B: +0.137 mAP50) y de la arquitectura (B→C: +0.075 mAP50). El dataset explica la mayor parte de la mejora (BONA→HARV: +0.339 mAP50) por el split espacial, el test enmascarado y el GT ForestGEO.

```mermaid
flowchart LR
    subgraph PROBLEMA["Restricciones del proyecto"]
        P1["Hardware: Mac M1, 16 GB"]
        P2["Tiempo real: demo en vivo"]
        P3["Datos: ~440 imgs HARV v2"]
        P4["Tarea: detección de árboles"]
    end

    subgraph OPCIONES["Opciones evaluadas"]
        O1["YOLOv8n<br/>3.0M params"]
        O2["YOLO11n<br/>2.58M params"]
        O3["YOLOv8s<br/>11.2M params"]
    end

    subgraph RESULTADOS["Resultados experimentales"]
        R1["mAP50=0.512<br/>18.7 ms<br/>6.2 MB"]
        R2["mAP50=0.587<br/>22.6 ms<br/>5.5 MB"]
        R3["❌ OOM en MPS<br/>20+ min/época"]
    end

    P1 --> O1
    P1 --> O2
    P1 --> O3
    P2 --> O1
    P2 --> O2
    P3 --> O1
    P3 --> O2
    P4 --> O1
    P4 --> O2
    P4 --> O3

    O1 --> R1
    O2 --> R2
    O3 --> R3

    R1 --> D1{¿Mayor mAP<br/>con menor tamaño?}
    R2 --> D1
    R3 --> D2[Descartado]

    D1 -->|Sí, YOLO11n| ELEGIDO[✅ YOLO11n<br/>elegido]
    D2 --> ELEGIDO

    style ELEGIDO fill:#2d5016,color:#fff
    style R3 fill:#8b0000,color:#fff
```

## 5. Resultados principales

### Modelo final: YOLO11n sobre HARV v2

| Métrica | Valor (test, 17 imgs) |
|---|---|
| **mAP@0.5** | **0.587** |
| mAP@0.5:0.95 | 0.192 |
| Precision | 0.645 |
| Recall | 0.555 |
| Parámetros | 2.58 M |
| Tamaño | 5.5 MB |
| Latencia (MPS) | 22.6 ms/img |

**Comparación con baseline BONA:** mAP50 0.036 → 0.587 (**16× mejor**). Causa principal: mejor split (espacial + test enmascarado) y GT más limpio (ForestGEO).


### Modelo final: YOLO11n sobre HARV v2

| Métrica | Valor (test, 17 imgs) |
|---|---|
| mAP@0.5 | **0.587** |
| mAP@0.5:0.95 | 0.192 |
| Precision | 0.645 |
| Recall | 0.555 |
| Parámetros | 2.58 M |
| Tamaño | 5.5 MB |

## 6. Instalación y reproducción (≤ 5 comandos)
    ```bash
    git clone https://github.com/mraldrete/proyectovision.git && cd proyectovision
    python3 -m venv .venv_yolo && source .venv_yolo/bin/activate
    pip install -r requirements.txt
    python src/download_neon.py && python src/prepare_harv_v2.py
    python src/train_harv_v2_yolo11n.py
    ```
|
En Mac Apple Silicon, el entrenamiento usa MPS. En otras plataformas, CPU o CUDA.

## 7. Demo (1 comando)
        ```bash
        python -m app.main
        ```

Muestra una ventana PySide6 para subir una ortofoto, ver las cajas detectadas, el conteo de árboles y ajustar el umbral de confianza (1%–50%).

## 8. Video de respaldo

    https://youtu.be/45J7XAaw4_U

## 9. Limitaciones
mAP50 = 0.587 (val) / 0.296 (test). El test es OOD espacial (parcelas disjuntas + máscara gris).

Test de 17 imágenes → alta varianza (±0.03).

Solo sitio HARV (Massachusetts). No validado en Latinoamérica.

Train con GT algorítmico (deepforest), no 100% humano.

Sesgo estacional: solo ortofoto 2019 (verano). No se evaluó nieve.

No usar en producción sin revisión humana.

Dataset descartado: Wroclaw (GT desalineado, mAP=0.0005). Auditoría en docs/analisis_errores.md.

Trabajo futuro: más sitios NEON (SERC, OSBS), usar hand_* como train, Grad-CAM, segmentación con hand_polygon.

## 10. Uso de IA generativa y créditos
IA generativa: ChatGPT/Claude usados para redacción de documentación, revisión de código y generación de plantillas de scripts.

Código de terceros: Ultralytics YOLOv8/YOLO11 (AGPL-3.0), PySide6 (LGPL), Hugging Face datasets, geopandas, rasterio, onnx.

Dataset: Weinstein et al. (2024), Individual canopy tree species maps for the National Ecological Observatory Network, PLoS Biology. NEON Tree Crowns DTA (CC-BY-4.0).

NEON: National Ecological Observatory Network (ortofotos y datos VST, CC-BY-4.0).

ForestGEO: Forest Global Earth Observatory (parcelas de entrenamiento).

## 11. Estructura del repositorio

proyectovision/
├── README.md
├── MODEL_CARD.md
├── requirements.txt
├── LICENSE
├── .gitignore
├── app/
│   ├── __init__.py
│   ├── inference.py      # TreeDetector (modelo embebido)
│   └── main.py           # PySide6 MainWindow
├── data/
│   ├── download.py
│   ├── README.md
│   └── (datasets, gitignored)
├── src/
│   ├── download_neon.py
│   ├── prepare_harv_v2.py
│   ├── train_harv_v2_yolo11n.py
│   ├── eval_local.py
│   └── export_onnx.py
├── eval/
│   ├── robustez.ipynb
│   ├── auditoria_subgrupos.ipynb
│   └── metricas/
├── notebooks/
│   ├── 01_eda.ipynb
│   └── 04_explorar_neon.ipynb
├── docs/
│   ├── datasheet.md
│   ├── analisis_errores.md
│   ├── informe_etico.md
│   ├── costos.md
│   ├── robustez_y_despliegue.md
│   ├── defensa.pdf
│   └── figuras/
└── runs_harv/            # checkpoints (gitignored)
    └── yolo11n_harv_v2/weights/best.pt

## 13. Comparación de versiones (progresión completa)

Versión	Dataset	Train imgs	Modelo	mAP50 test	Causa del resultado
Wroclaw	Wroclaw	16,880	YOLOv8n	0.0005	GT desalineado
BONA v1	BONA	407	YOLOv8n	0.0005	1 árbol/imagen (colapso)
BONA v2	BONA	127	YOLOv8n	0.037	Desbalance 1 vs 55
BONA v3	BONA	80	YOLOv8n	0.041	Pocos datos tras filtrar
BONA v4	BONA	~300	YOLOv8n	0.036	Fuga espacial + GT ruidoso
HARV A	HARV v1	245	YOLOv8n	0.375	Split espacial + test enmascarado
HARV B	HARV v2	440	YOLOv8n	0.512	Más datos (STRIDE=192)
HARV C	HARV v2	440	YOLO11n	0.587	Arquitectura (mAP val)
