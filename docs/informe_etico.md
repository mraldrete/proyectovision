# Informe ético — Detección y conteo de árboles en ortofotomapas satelitales

**Proyecto:** Sistema de visión por computadora para conteo de árboles en ortofotos satelitales.
**Modelo:** YOLO11n fine-tuned sobre NEON HARV v2.
**Materia:** Deep Learning para Visión por Computadora, Universidad de Guadalajara.
**Integrantes:** [nombres y códigos].
**Fecha:** [fecha de la entrega].

---

## 1. Resumen ejecutivo

Este proyecto entrena un detector de árboles (YOLO11n) sobre ortofotos del sitio NEON HARV (Massachusetts, EE.UU.) y lo despliega en una app de escritorio (PySide6) para contar árboles en imágenes subidas por el usuario.

El sistema **no usa datos personales** (las ortofotos no contienen rostros identificables), **no está diseñado para vigilancia** y **requiere revisión humana** antes de cualquier decisión. Se documentan las limitaciones y sesgos, y se proponen mitigaciones concretas.

---

## 2. Datos y privacidad

### 2.1 Origen de los datos
- **Fuente:** `weecology/neon-tree-crowns-dta` (Hugging Face).
- **Licencia:** CC-BY-4.0.
- **Contenido:** ortofotos satelitales de sitios NEON (EE.UU.) y geometrías de coronas de árboles.
- **Datos personales:** **ninguno**. Las ortofotos son de dosel forestal, no de personas, vehículos ni viviendas identificables.

### 2.2 Consentimiento
- No aplica: no se recolectaron datos de personas.
- Las ortofotos son de acceso público bajo CC-BY-4.0.
- No se publicaron imágenes identificables sin consentimiento (no hay imágenes de personas).

### 2.3 Datos propios
- No se capturaron imágenes propias con cámara. Todo el dataset es público.
- Si en el futuro se capturan imágenes propias (p. ej. dron), se documentará el consentimiento de los propietarios y se evitarán rostros o matrículas.

---

## 3. Sesgos identificados

### 3.1 Sesgo geográfico
- **Descripción:** el modelo se entrenó solo en HARV (Massachusetts, bosque templado). No se validó en Latinoamérica, trópico ni bosque boreal.
- **Riesgo:** el modelo puede fallar en ecosistemas distintos (selva, bosque seco, manglar).
- **Mitigación:** documentar la limitación en el README y la model card; proponer más sitios NEON como trabajo futuro.

### 3.2 Sesgo de resolución
- **Descripción:** entrenado a 0.1 m/px. Imágenes de dron a baja altura (1–5 cm/px) o satélites de baja resolución (10–30 m/px) están fuera de dominio.
- **Riesgo:** falsos negativos o cajas mal dimensionadas.
- **Mitigación:** la app permite ajustar el umbral de confianza; documentar la resolución esperada.

### 3.3 Sesgo estacional
- **Descripción:** solo ortofoto 2019 (verano). No se evaluó nieve, sequía ni otoño extremo.
- **Riesgo:** el modelo puede fallar en imágenes con nieve o sin follaje.
- **Mitigación:** documentar como limitación; no usar en estaciones no validadas.

### 3.4 Sesgo de clase
- **Descripción:** el modelo solo detecta "árbol". No distingue especie, salud ni tamaño.
- **Riesgo:** el conteo puede incluir arbustos o excluir árboles pequeños.
- **Mitigación:** documentar que el conteo es aproximado y requiere revisión humana.

### 3.5 Sesgo de ground truth
- **Descripción:** el 81% del dataset NEON es `algorithmic` (detecciones de DeepForest), no anotación humana. El train de HARV usa `detection_method == 'deepforest'`.
- **Riesgo:** el modelo puede heredar errores de DeepForest (falsos positivos, cajas imprecisas).
- **Mitigación:** usar `hand_polygon` como test (GT humano); documentar la limitación.

### 3.6 Sesgo de test
- **Descripción:** el test de HARV tiene solo 17 imágenes. Alta varianza en mAP (±0.03).
- **Riesgo:** el mAP reportado puede no ser representativo.
- **Mitigación:** documentar la varianza; proponer más imágenes de test como trabajo futuro.

---

## 4. Usos previstos y no previstos

### 4.1 Usos previstos
- Conteo/inventario forestal en bosque templado de resolución ~0.1 m/px.
- Apoyo a inventarios municipales, ONG o empresas silvícolas.
- Demo educativa de detección de objetos.
- **Siempre con revisión humana.**

### 4.2 Usos no previstos (prohibidos)
- **Vigilancia** de personas, vehículos o actividades.
- **Vigilancia fronteriza** o control migratorio.
- **Armas autónomas** o toma de decisiones letales.
- **Producción autónoma** sin supervisión humana.
- **Decisiones legales** (tala, valoración económica) sin revisión.
- **Vigilancia de comunidades** o pueblos indígenas.

---

## 5. Mitigaciones concretas

| Riesgo | Mitigación implementada | Estado |
|---|---|---|
| Falsos positivos | Umbral de confianza ajustable (10–90%) en la app | ✅ Implementado |
| Falsos negativos en copas solapadas | Documentar en model card; NMS ajustable | ✅ Documentado |
| Sesgo geográfico | Documentar en README y model card; proponer más sitios | ✅ Documentado |
| Sesgo de GT algorítmico | Usar `hand_polygon` como test; documentar | ✅ Implementado |
| Varianza de test | Documentar ±0.03; proponer más imágenes | ✅ Documentado |
| Uso para vigilancia | Declarar usos prohibidos en model card | ✅ Documentado |
| Falta de revisión humana | Advertencia en UI y README | ✅ Implementado |

---

## 6. Transparencia

### 6.1 Documentación pública
- **README:** problema, dataset, arquitectura, resultados, limitaciones, créditos.
- **Datasheet:** origen, proceso de etiquetado, distribución, splits.
- **Model card:** usos previstos/no previstos, sesgos, mitigaciones.
- **Análisis de errores:** 4 baselines BONA + 3 runs HARV con causas.
- **Repositorio:** público en GitHub con tag `v1.0-final`.

### 6.2 Reproducibilidad
- Semillas fijas (`seed=42`).
- `requirements.txt` con versiones fijas.
- Scripts de descarga, preparación, entrenamiento y evaluación.
- ≤5 comandos para reproducir el pipeline.

### 6.3 Documentación de fracasos
- **Wroclaw:** descartado por GT desalineado (mAP=0.0005).
- **BONA v1–v4:** mAP=0.036 por fuga espacial y GT ruidoso.
- **YOLOv8s:** descartado por OOM en MPS.
- **YOLOv8n vs YOLO11n:** comparación limpia en HARV v2.

---

## 7. Responsabilidades

### 7.1 Del equipo desarrollador
- Documentar limitaciones y sesgos de forma honesta.
- No desplegar el modelo en producción sin revisión humana.
- No usar el modelo para vigilancia ni fines militares.
- Mantener el repositorio público y reproducible.

### 7.2 Del usuario
- Revisar manualmente las detecciones antes de cualquier decisión.
- No usar el modelo fuera de su dominio (bosque templado, 0.1 m/px).
- Respetar la licencia CC-BY-4.0 del dataset y AGPL-3.0 de Ultralytics.

### 7.3 De la institución (UDG)
- Promover el uso ético de la visión por computadora.
- No usar el proyecto para vigilancia de estudiantes o personal.

---

## 8. Cumplimiento normativo

- **Datos personales:** no aplica (no hay datos personales).
- **Licencias:** CC-BY-4.0 (dataset), AGPL-3.0 (Ultralytics), LGPL (PySide6).
- **Consentimiento:** no aplica (datos públicos).
- **Regulación:** el proyecto es académico, sin fines comerciales.

---

## 9. Conclusiones

El proyecto es **éticamente responsable** porque:
1. **No usa datos personales.**
2. **No está diseñado para vigilancia.**
3. **Documenta limitaciones y sesgos** de forma honesta.
4. **Requiere revisión humana** antes de cualquier decisión.
5. **Es reproducible y transparente** (repo público, tag, docs).

**Limitación principal:** el modelo tiene mAP=0.587 y recall=0.555, por lo que **no es autónomo**. Se requiere revisión humana.

---

## 10. Referencias

- Weinstein, B. G., et al. (2024). *Individual canopy tree species maps for the National Ecological Observatory Network*. PLoS Biology, 22(7), e3002700.
- NEON Tree Crowns DTA: https://huggingface.co/datasets/weecology/neon-tree-crowns-dta
- Ultralytics YOLO: https://docs.ultralytics.com/
- NEON Data Portal: https://data.neonscience.org/
- ForestGEO: https://forestgeo.si.edu/
