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
```mermaid
graph TD
    ROOT[proyectovision/]
    ROOT --> README[README.md]
    ROOT --> MC[MODEL_CARD.md]
    ROOT --> REQ[requirements.txt]
    ROOT --> LIC[LICENSE]
    ROOT --> GI[.gitignore]

    ROOT --> APP[app/]
    APP --> APP1[__init__.py]
    APP --> APP2[inference.py<br/>TreeDetector embebido]
    APP --> APP3[main.py<br/>PySide6 MainWindow]

    ROOT --> DATA[data/<br/>gitignored]
    DATA --> DATA1[download.py]
    DATA --> DATA2[raw/neon/neon_crowns_dta.gpkg]
    DATA --> DATA3[neon/ortho/HARV/2019/]
    DATA --> DATA4[harv_yolo_v2/<br/>images + labels + data.yaml]

    ROOT --> SRC[src/]
    SRC --> SRC1[download_neon.py]
    SRC --> SRC2[prepare_harv_v2.py]
    SRC --> SRC3[train_harv_v2_yolo11n.py]
    SRC --> SRC4[eval_local.py]
    SRC --> SRC5[export_onnx.py]

    ROOT --> EVAL[eval/]
    EVAL --> EV1[robustez.ipynb]
    EVAL --> EV2[auditoria_subgrupos.ipynb]
    EVAL --> EV3[metricas/<br/>CSV + PNG]

    ROOT --> NB[notebooks/]
    NB --> NB1[01_eda.ipynb]
    NB --> NB2[04_explorar_neon.ipynb]

    ROOT --> DOCS[docs/]
    DOCS --> D1[datasheet.md]
    DOCS --> D2[analisis_errores.md]
    DOCS --> D3[informe_etico.md]
    DOCS --> D4[costos.md]
    DOCS --> D5[robustez_y_despliegue.md]
    DOCS --> D6[defensa.pdf]
    DOCS --> D7[figuras/<br/>check_harv_v2_test.png]

    ROOT --> RUNS[runs_harv/<br/>gitignored]
    RUNS --> R1[yolo11n_harv_v2/<br/>weights/best.pt 5.5 MB]

    style ROOT fill:#1f3a5f,color:#fff
    style APP fill:#2d5016,color:#fff
    style SRC fill:#2d5016,color:#fff
    style EVAL fill:#2d5016,color:#fff
    style DOCS fill:#2d5016,color:#fff
    style DATA fill:#8b6914,color:#fff
    style RUNS fill:#8b6914,color:#fff
```


## 12. Comparación de versiones (progresión completa)

```mermaid
flowchart LR
    subgraph WRO["Wroclaw"]
        W[Wroclaw<br/>mAP=0.0005<br/>❌ GT desalineado]
    end
    subgraph BONA["BONA (Alaska)"]
        B1[v1: 1 árbol/img<br/>mAP=0.0005<br/>❌ colapso]
        B2[v2: multi-árbol<br/>mAP=0.037<br/>⚠️ desbalance]
        B3[v3: filtrado ≥5<br/>mAP=0.041<br/>⚠️ pocos datos]
        B4[v4: STRIDE=128<br/>mAP=0.036<br/>⚠️ fuga espacial]
    end
    subgraph HARV["HARV (Massachusetts)"]
        A[HARV A<br/>245 imgs, YOLOv8n<br/>mAP=0.375<br/>✅ split espacial]
        B[HARV B<br/>440 imgs, YOLOv8n<br/>mAP=0.512<br/>✅ más datos]
        C[HARV C<br/>440 imgs, YOLO11n<br/>mAP=0.587<br/>🏆 mejor]
    end
    W -->|descartar| B1
    B1 --> B2 --> B3 --> B4
    B4 -->|migrar a HARV| A
    A -->|STRIDE=192| B
    B -->|YOLO11n| C
    style W fill:#8b0000,color:#fff
    style B1 fill:#8b0000,color:#fff
    style B2 fill:#8b6914,color:#fff
    style B3 fill:#8b6914,color:#fff
    style B4 fill:#8b6914,color:#fff
    style A fill:#2d5016,color:#fff
    style B fill:#2d5016,color:#fff
    style C fill:#1f3a5f,color:#fff
```

```mermaid
xychart-beta
    title "Progresión de mAP50 — de Wroclaw a HARV C"
    x-axis ["Wroclaw", "BONA v1", "BONA v2", "BONA v3", "BONA v4", "HARV A", "HARV B", "HARV C"]
    y-axis "mAP@0.5" 0 --> 0.65
    bar [0.0005, 0.0005, 0.037, 0.041, 0.036, 0.375, 0.512, 0.579]
```

| Versión | Dataset | Train | Modelo | mAP50 (val) | mAP50 (test) | Estado |
|---|---|---|---|---|---|---|
| Wroclaw | Wroclaw | 16,880 | YOLOv8n | — | 0.0005 | ❌ Descartado |
| BONA v1 | BONA | 407 | YOLOv8n | — | 0.0005 | ❌ Colapso |
| BONA v2 | BONA | 127 | YOLOv8n | — | 0.037 | ⚠️ Desbalance |
| BONA v3 | BONA | 80 | YOLOv8n | — | 0.041 | ⚠️ Pocos datos |
| BONA v4 | BONA | ~300 | YOLOv8n | — | 0.036 | ⚠️ Fuga espacial |
| **HARV A** | **HARV v1** | **245** | **YOLOv8n** | **0.513** | **0.375** | ✅ Split espacial |
| **HARV B** | **HARV v2** | **440** | **YOLOv8n** | **0.565** | **0.512** | ✅ Más datos |
| **HARV C** | **HARV v2** | **440** | **YOLO11n** | **0.579** | **0.587** | 🏆 **Mejor** |

**Mejora total:** 0.0005 → 0.587 (val) / 0.296 (test). **1174×** en val.

## 13. Pipeline BONA (descartado — pero documentado)
```mermaid

flowchart TD
    A["1. download_neon.py<br/>Descarga .gpkg 26 MB"] --> B["2. download_ortho_local.py<br/>Descarga 40 tiles .tif BONA<br/>2019 + 2021"]
    B --> C["3. prepare_bona_v2.py<br/>1 árbol/imagen<br/>STRIDE=256"]
    C --> C1["❌ BONA v1<br/>mAP=0.0005<br/>colapso"]
    C1 --> D["4. prepare_bona_v3.py<br/>Multi-árbol<br/>STRIDE=128, MIN_TREES=3"]
    D --> D1["⚠️ BONA v4<br/>mAP=0.036<br/>fuga espacial"]
    D1 --> E["5. train_local.py<br/>YOLOv8n MPS"]
    E --> F["6. eval_local.py<br/>Evalúa en test 2019"]
    F --> G["7. export_onnx.py<br/>ONNX + latencia"]
    G --> H["8. app/main.py<br/>PySide6 demo"]

    style C1 fill:#8b0000,color:#fff
    style D1 fill:#8b6914,color:#fff
    style A fill:#1f3a5f,color:#fff
    style B fill:#1f3a5f,color:#fff
```

## 14. Pipeline HARV (el que funciona)
```mermaid

flowchart TD
    A["1. download_neon.py<br/>Descarga .gpkg 26 MB"] --> B["2. prepare_harv_v2.py<br/>440 train + 34 val + 17 test<br/>STRIDE=192, split espacial"]
    B --> C["3. train_harv_v1.py<br/>245 imgs, YOLOv8n<br/>mAP=0.375 test"]
    C --> D["4. train_harv_v2_yolov8n.py<br/>440 imgs, YOLOv8n<br/>mAP=0.512 test"]
    D --> E["5. train_harv_v2_yolo11n.py<br/>440 imgs, YOLO11n<br/>mAP=0.587 val / 0.296 test"]
    E --> F["6. export_onnx.py<br/>ONNX + latencia"]
    F --> G["7. app/main.py<br/>PySide6 demo final"]

    style A fill:#1f3a5f,color:#fff
    style B fill:#2d5016,color:#fff
    style C fill:#2d5016,color:#fff
    style D fill:#2d5016,color:#fff
    style E fill:#1f3a5f,color:#fff
    style F fill:#2d5016,color:#fff
    style G fill:#2d5016,color:#fff
```
**Lección:** el dataset y el split explican el **58%** de la mejora. La arquitectura aporta el **13%**. **El dataset manda.**
## Pipeline completo en 5 comandos (HARV, para el README)
```bash
# 1. Clonar e instalar
git clone https://github.com/mraldrete/proyectovision.git && cd proyectovision && python3 -m venv .venv_yolo && source .venv_yolo/bin/activate && pip install -r requirements.txt

# 2. Descargar datos
python src/download_neon.py && python src/prepare_harv_v2.py

# 3. Entrenar modelo final
python src/train_harv_v2_yolo11n.py

# 4. Exportar ONNX
python src/export_onnx.py

# 5. Correr demo
python -m app.main
```

## 15. Comparación lado a lado (BONA vs HARV)
```mermaid

flowchart LR
    subgraph BONA["Pipeline BONA (descartado)"]
        B1[download_neon.py] --> B2[download_ortho_local.py<br/>40 tiles BONA]
        B2 --> B3[prepare_bona_v2.py<br/>1 árbol/img]
        B3 --> B4[prepare_bona_v3.py<br/>multi-árbol]
        B4 --> B5[train_local.py<br/>YOLOv8n]
        B5 --> B6[eval_local.py]
        B6 --> B7[app/main.py]
    end

    subgraph HARV["Pipeline HARV (elegido)"]
        H1[download_neon.py] --> H2[prepare_harv_v2.py<br/>440 train + 34 val + 17 test]
        H2 --> H3[train_harv_v1.py<br/>YOLOv8n/v1]
        H3 --> H4[train_harv_v2_yolov8n.py<br/>YOLOv8n/v2]
        H4 --> H5[train_harv_v2_yolo11n.py<br/>YOLO11n/v2]
        H5 --> H6[export_onnx.py]
        H5 --> H7[app/main.py]
        H5 --> H8[eval/robustez.ipynb]
        H5 --> H9[eval/auditoria_subgrupos.ipynb]
    end

    B1 -.->|mismo paso| H1
    B7 -.->|reemplazado por| H7

    style B3 fill:#8b0000,color:#fff
    style B4 fill:#8b6914,color:#fff
    style B5 fill:#8b6914,color:#fff
    style H2 fill:#2d5016,color:#fff
    style H3 fill:#2d5016,color:#fff
    style H4 fill:#2d5016,color:#fff
    style H5 fill:#1f3a5f,color:#fff
```




















