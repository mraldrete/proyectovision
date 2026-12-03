# Análisis de costos — Detector de árboles YOLO11n / HARV v2

Este documento estima el **costo computacional, de datos y de desarrollo** del proyecto, y proyecta el **costo de despliegue en producción** si se escalara a un servicio real.

---

## 1. Resumen ejecutivo

| Concepto | Costo |
|---|---|
| **Entrenamiento (Mac M1, MPS)** | $0 (hardware propio) |
| **Datos (NEON HARV)** | $0 (CC-BY-4.0, público) |
| **Desarrollo (horas)** | ~60 h |
| **Despliegue en producción (estimado)** | ~$15–40 USD/mes (cloud pequeño) |
| **Costo por inferencia** | ~$0.00001 USD (despreciable) |

**Conclusión:** el proyecto es **económicamente viable** para un despliegue pequeño (municipio, ONG). El costo dominante es el **desarrollo humano**, no el cómputo.

---

## 2. Costo de datos

| Concepto | Costo | Notas |
|---|---|---|
| Dataset NEON Tree Crowns DTA | **$0** | CC-BY-4.0, Hugging Face |
| Ortofotos NEON (9 tiles HARV 2019) | **$0** | API pública con token gratuito |
| Token NEON | **$0** | Registro gratuito en `data.neonscience.org` |
| Almacenamiento local (2.5 GB tiles + 26 MB gpkg) | **$0** | Disco local |
| **Total datos** | **$0** | |

**Si se quisieran más sitios** (SERC, OSBS, HARV con más parcelas): también $0, solo tiempo de descarga (~1–2 h por sitio).

---

## 3. Costo de cómputo (entrenamiento)

### 3.1 Hardware usado

| Componente | Especificación |
|---|---|
| **Máquina** | MacBook Air Apple Silicon M1 |
| **RAM** | 16 GB |
| **GPU** | MPS (Metal Performance Shaders, 8 núcleos) |
| **Costo del hardware** | ~$1,000 USD (ya propiedad del equipo) |
| **Costo por hora de uso** | ~$0 (electricidad despreciable) |

### 3.2 Tiempos de entrenamiento

| Run | Dataset | Modelo | Épocas | Tiempo | Costo |
|---|---|---|---|---|---|
| v1 BONA | 407 imgs | YOLOv8n | 50 | 50 min | $0 |
| v2 BONA | 127 imgs | YOLOv8n | 27 (early) | 35 min | $0 |
| v3 BONA | 80 imgs | YOLOv8n | 82 (early) | 30 min | $0 |
| v4 BONA | ~300 imgs | YOLOv8n | 47 (early) | 50 min | $0 |
| A HARV v1 | 245 imgs | YOLOv8n | 38 (early) | 14 min | $0 |
| B HARV v2 | 440 imgs | YOLOv8n | 39 (early) | 24 min | $0 |
| C HARV v2 | 440 imgs | YOLO11n | 45 | 29 min | $0 |
| **Total** | | | | **~4 h** | **$0** |

**Costo en cloud (equivalente):** si se hubiera usado una GPU T4 en Colab Pro o AWS g4dn.xlarge:

| Proveedor | Precio/hora | 4 h | Notas |
|---|---|---|---|
| Google Colab Pro | ~$0.10/h | ~$0.40 | T4, 16 GB |
| AWS g4dn.xlarge | ~$0.526/h | ~$2.10 | T4, 16 GB |
| GCP n1-standard-4 + T4 | ~$0.35/h | ~$1.40 | T4 |

**Ahorro por usar Mac M1:** ~$1–2 USD (despreciable, pero el hardware ya se tenía).

### 3.3 Costo de inferencia

| Concepto | Valor |
|---|---|
| Latencia por imagen (MPS) | 22.6 ms |
| Throughput | ~44 imgs/s |
| Costo por inferencia (electricidad Mac) | ~$0.00001 USD |
| Costo por inferencia (cloud T4) | ~$0.000003 USD |

**Conclusión:** el costo por inferencia es **despreciable**. El cuello de botella es el desarrollo, no el cómputo.

---

## 4. Costo de desarrollo (horas hombre)

| Etapa | Horas | Notas |
|---|---|---|
| Selección de dataset (Wroclaw → NEON) | 8 h | Incluye auditoría de Wroclaw (descartado) |
| Pipeline de datos (descarga, parches, splits) | 12 h | Incluye 4 iteraciones de `prepare_bona` |
| Entrenamiento y ajuste (7 runs) | 10 h | Incluye diagnóstico de YOLOv8s (OOM) |
| App PySide6 | 8 h | UI + integración del modelo |
| Evaluación (métricas, robustez, subgrupos) | 6 h | Notebooks de `eval/` |
| Documentación (README, datasheet, model card, ético) | 10 h | |
| Defensa (slides, video, ensayo) | 6 h | |
| **Total** | **~60 h** | |

**Costo estimado (si se pagara):**

| Tarifa | Costo |
|---|---|
| Estudiante (prácticas) | ~$5 USD/h → **$300 USD** |
| Junior ML engineer | ~$25 USD/h → **$1,500 USD** |
| Senior ML engineer | ~$60 USD/h → **$3,600 USD** |

**En el contexto académico:** el costo es **$0** (trabajo del equipo). Pero documenta el valor real del proyecto.

---

## 5. Costo de despliegue en producción (estimado)

Si el proyecto se desplegara como servicio real (municipio, ONG), estos son los costos estimados.

### 5.1 Opción A — App de escritorio (modelo local)

| Concepto | Costo |
|---|---|
| Distribución (GitHub Releases + PyInstaller) | $0 |
| Modelo embebido (5.5 MB) | $0 |
| Actualizaciones | $0 (GitHub) |
| **Total** | **$0/mes** |

**Ventaja:** cero costo de servidor. El usuario corre el modelo en su máquina.
**Desventaja:** el usuario necesita una máquina con ≥8 GB RAM y GPU/CPU decente.

### 5.2 Opción B — Servidor cloud pequeño (FastAPI + ONNX)

| Concepto | Costo/mes |
|---|---|
| VM (2 vCPU, 4 GB RAM, AWS t3.medium) | ~$30 USD |
| Almacenamiento (10 GB S3) | ~$0.23 USD |
| Transferencia (100 GB/mes) | ~$9 USD |
| **Total** | **~$40 USD/mes** |

**Ventaja:** accesible desde cualquier navegador.
**Desventaja:** costo mensual fijo.

### 5.3 Opción C — Serverless (AWS Lambda + API Gateway)

| Concepto | Costo/mes (estimado 10k inferencias) |
|---|---|
| Lambda (10k invocaciones × 512 MB × 1 s) | ~$0.02 USD |
| API Gateway | ~$0.035 USD |
| S3 (imágenes temporales) | ~$0.01 USD |
| **Total** | **~$0.07 USD/mes** |

**Ventaja:** pago por uso, escala a cero.
**Desventaja:** latencia de cold start (~2–5 s), complejidad de despliegue.

### 5.4 Comparación de opciones

| Opción | Costo/mes | Latencia | Escalabilidad | Complejidad |
|---|---|---|---|---|
| **A (escritorio)** | **$0** | ~23 ms | Baja (1 usuario) | Baja |
| B (servidor) | $40 | ~100 ms | Media (100 usuarios) | Media |
| C (serverless) | $0.07 | ~2–5 s (cold start) | Alta (10k+ usuarios) | Alta |

**Recomendación:** para un municipio/ONG pequeño, **Opción A** (escritorio) es la más económica y suficiente. Para escalar, **Opción C** (serverless).

---

## 6. Costo de datos a futuro (si se escala)

| Concepto | Costo estimado |
|---|---|
| Más sitios NEON (10 sitios) | $0 (datos públicos) |
| Anotación humana de 10k imágenes | ~$5,000–15,000 USD (crowdsourcing) |
| Ortofotos de dron (si se capturan) | ~$1,000–5,000 USD (equipo + vuelo) |
| **Total** | **~$6,000–20,000 USD** |

**Conclusión:** el **dataset NEON es gratis**, pero si se quiere GT 100% humano o imágenes propias, el costo se dispara. Eso justifica usar NEON (aunque el GT algorítmico tenga ruido).

---

## 7. Costo de mantenimiento

| Concepto | Costo/año |
|---|---|
| Reentrenamiento (nuevos datos) | ~$0 (Mac M1) |
| Actualización de dependencias | ~4 h/año (~$100 USD) |
| Soporte a usuarios | ~20 h/año (~$500 USD) |
| **Total** | **~$600 USD/año** |

**Si se usa cloud (Opción B):** +$480 USD/año (servidor).

---

## 8. Comparación con alternativas comerciales

| Alternativa | Costo | mAP | Notas |
|---|---|---|---|
| **Este proyecto** | $0 (académico) | 0.587 (val) / 0.296 (test) | Open source, CC-BY-4.0 |
| DeepForest (preentrenado) | $0 (AGPL-3.0) | ~0.6 (NEON) | Modelo genérico, no fine-tuned |
| Servicios comerciales (p. ej. Descartes Labs) | ~$1,000+/mes | ~0.8 | Requiere contrato |
| Anotación manual (1 técnico) | ~$3,000/mes | 1.0 (humano) | Lento, caro |

**Conclusión:** el proyecto ofrece un **buen balance costo/calidad** para uso académico o municipal pequeño.

---

## 9. Conclusiones

1. **Costo de cómputo:** $0 (Mac M1 propio) o ~$2 USD (cloud equivalente).
2. **Costo de datos:** $0 (NEON público, CC-BY-4.0).
3. **Costo de desarrollo:** ~60 h (~$300–3,600 USD si se pagara).
4. **Costo de despliegue:** $0 (escritorio) a ~$40 USD/mes (servidor).
5. **Costo de mantenimiento:** ~$600 USD/año.

**El proyecto es económicamente viable** para un despliegue pequeño. El costo dominante es el **desarrollo humano**, no el cómputo.

**Recomendación para producción:**
- **Corto plazo:** Opción A (app de escritorio, $0/mes).
- **Mediano plazo:** Opción C (serverless, ~$0.07/mes) si se necesita acceso web.
- **Largo plazo:** Opción B (servidor, ~$40/mes) si hay >100 usuarios concurrentes.

---

## 10. Referencias

- AWS Pricing: https://aws.amazon.com/pricing/
- Google Colab Pro: https://colab.research.google.com/signup
- NEON Data Portal (gratuito): https://data.neonscience.org/
- Hugging Face Datasets (gratuito): https://huggingface.co/datasets
- Ultralytics YOLO (AGPL-3.0): https://github.com/ultralytics/ultralytics
