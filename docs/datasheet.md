# Datasheet — NEON HARV (Harvard Forest)

## 1. Motivación

- **Propósito:** entrenar un detector de árboles sobre ortofotos satelitales para conteo automático.
- **Usuario previsto:** técnico municipal de medio ambiente, ONG de reforestación o empresa silvícola.
- **Tarea:** detección de objetos (clase única: `tree`).
- **Por qué HARV:** se intentó primero Wroclaw (GT desalineado, descartado) y BONA (fuga espacial, GT ruidoso, mAP=0.036). HARV tiene mejor GT (ForestGEO), más datos y permite split espacial limpio.

## 2. Composición

- **Fuente:** Hugging Face — `weecology/neon-tree-crowns-dta`
- **Licencia:** CC-BY-4.0.
- **Sitio NEON:** HARV (Harvard Forest, Massachusetts, EE.UU.).
- **Año de ortofoto:** 2019 (9 tiles de 1 km).
- **CRS nativo:** EPSG:32618 (UTM zone 18N).
- **Resolución:** 0.1 m/px.
- **Clases:** 1 (`tree`).
- **Anotación original:** polígonos (`geometry`) en WGS84; se convierten a bbox YOLO.

### Distribución de datos

| Split | Región | Imágenes | Cajas | Árboles/imagen |
|---|---|---|---|---|
| **Train** | ForestGEO bloque Oeste `[731600, 732000]` | 440 | ~9,000 | ~20 |
| **Val** | ForestGEO bloque Este `[732055, 732300]` | 34 | 2,212 | ~65 |
| **Test** | 17 parcelas `hand_polygon` disjuntas | 17 | 290 | ~17 |

**Total:** 491 imágenes, ~11,500 cajas.

### Fuentes de GT

| `crown_source` | Uso | Filas |
|---|---|---|
| `algorithmic` (ForestGEO deepforest) | Train + Val | ~9,000 |
| `hand_polygon` (2019) | Test (disjunto de ForestGEO) | ~290 |

## 3. Proceso de etiquetado

- **Origen:** datos GIS públicos de ForestGEO (Forest Global Earth Observatory) y NEON.
- **Anotador:** sistema GIS + DeepForest para `algorithmic`; anotación humana para `hand_polygon`.
- **Verificación:** las parcelas `hand_polygon` fueron dibujadas por humanos sobre la ortofoto, por lo que se usan como test de alta calidad.
- **Conversión a YOLO:**
  - Train/Val: polígonos `algorithmic` → bbox con IoA mínimo 0.40 y tamaño mínimo 6 px.
  - Test: polígonos `hand_polygon` → bbox, con máscara gris (114) fuera de la zona anotada.

## 4. Splits (sin fuga)

### Train: ForestGEO bloque Oeste

- **Región:** `x ∈ [731600, 732000]`, `y ∈ [4713225, 4713725]`.
- **Tamaño de parche:** 512×512 px (51.2×51.2 m).
- **STRIDE:** 192 px (solape ~62%).
- **MIN_TREES:** 10 árboles por parche.
- **Justificación:** parches densos → más señal por imagen → mejor aprendizaje.

### Val: ForestGEO bloque Este

- **Región:** `x ∈ [732055, 732300]`, `y ∈ [4713225, 4713725]`.
- **STRIDE:** 512 px (sin solape).
- **Buffer espacial:** 55 m entre train (Oeste) y val (Este) → evita fuga espacial.

### Test: parcelas `hand_polygon` disjuntas

- **17 parcelas** de 2019 que **no se cruzan** con ForestGEO.
- **Máscara gris (114):** fuera de la zona anotada + 1.5 m de buffer → evita falsos positivos por árboles vecinos sin etiqueta.
- **Justificación:** test OOD espacial + GT humano.

### Por qué es sin fuga

- **Espacial:** train Oeste / val Este / test parcelas disjuntas.
- **Temporal:** todo 2019 (misma ortofoto), pero parcelas distintas.
- **Buffer:** 55 m entre train y val evita que un árbol aparezca en ambos.

## 5. Calidad de etiquetas (revisión manual)

- **Muestras revisadas:** 6 imágenes de test (ver `docs/figuras/check_harv_v2_test.png`).
- **Errores encontrados:** 0/6 visibles (cajas verdes sobre copas, máscara gris correcta).
- **Tipo de error esperado:** falsos negativos en copas solapadas (NMS suprime cajas cercanas).
- **Corrección aplicada:** ninguna; se documenta como limitación.

## 6. Usos previstos y no previstos

### Previsto
- Conteo/inventario forestal en bosque templado de resolución similar (~0.1 m/px).
- Apoyo a inventarios de ForestGEO/NEON.
- Demo educativa de detección de objetos.

### No previsto
- Vigilancia de personas o vehículos.
- Imágenes de dron a baja altura, nocturnas, con nubes o nieve.
- Bosques tropicales, boreales o áridos (fuera de dominio).
- Decisiones legales o de valoración económica sin revisión humana.

## 7. Limitaciones conocidas

- **Un solo sitio** (HARV, Massachusetts). No validado en Latinoamérica.
- **Test de 17 imágenes** → alta varianza en mAP (±0.03).
- **Train con GT algorítmico** (`deepforest`), no 100% humano.
- **Máscara gris** fuera de parcelas: reduce falsos positivos, pero elimina contexto que el modelo podría usar.
- **Bosque templado:** no se evaluó en selva tropical ni bosque boreal.
- **Estacional:** solo ortofoto 2019; no se evaluó nieve, sequía ni otoño extremo.

## 8. Métricas del modelo entrenado

Modelo final: **YOLO11n** fine-tuned sobre HARV v2.

| Métrica | Valor (test, 17 imgs) |
|---|---|
| mAP@0.5 | **0.587** |
| mAP@0.5:0.95 | 0.192 |
| Precision | 0.645 |
| Recall | 0.555 |
| Parámetros | 2.58 M |
| Tamaño | 5.5 MB |
| Latencia (MPS) | 22.6 ms/img |

## 9. Mantenimiento

- **Responsable:** [tu nombre].
- **Contacto:** [tu correo institucional].
- **Versión:** v1.0-final.
- **Fecha:** [fecha de la entrega].

## 10. Referencias

- Weinstein, B. G., et al. (2024). *Individual canopy tree species maps for the National Ecological Observatory Network*. PLoS Biology, 22(7), e3002700.
- NEON Tree Crowns DTA: https://huggingface.co/datasets/weecology/neon-tree-crowns-dta
- ForestGEO: https://forestgeo.si.edu/
- National Ecological Observatory Network: https://data.neonscience.org/

  
# Datasheet — Satellite Trees Wroclaw 2024

## 1. Motivación
- **Propósito:** entrenar un detector de árboles sobre ortofotomapas satelitales para conteo automático.
- **Usuario previsto:** técnico municipal de medio ambiente, ONG de reforestación o empresa silvícola que hoy cuenta árboles manualmente sobre ortofotos.
- **Tarea:** detección de objetos (clase única: `tree`).

## 2. Composición
- **Fuente:** Hugging Face — `Filipstrozik/satellite_trees_wroclaw_2024`
- **Licencia:** [PEGAR la licencia exacta de la tarjeta de HF]
- **Número de tiles:** 16,880 imágenes de 1024×1024 px.
- **Clases:** 1 (`tree`).
- **Anotación original:** punto (x, y) + radio en píxeles (`transformed_trees`).
- **Conversión:** `radius` → bbox `[x-r, y-r, x+r, y+r]` (ver `src/prepare_yolo.py`).
- **Árboles totales:** [N del EDA].
- **Árboles por tile:** min=[ ], max=[ ], media=[ ], mediana=[ ].
- **Tiles sin árboles:** [N] ([%]%).
- **Radios (px):** min=[ ], p50=[ ], p95=[ ], max=[ ].

## 3. Proceso de etiquetado
- **Origen:** datos GIS públicos del municipio de Wroclaw, Polonia (2024).
- **Anotador:** sistema GIS municipal (no crowdsourcing).
- **Supuesto:** se confía en el ground truth del GIS; la revisión manual (sección 5) valida esta suposición.

## 4. Distribución y particiones
- **Split:** 70/15/15 **por tile** (no por árbol) → sin fuga de información.
- **Semilla:** 42.
- **Train:** [N] tiles / [N] árboles.
- **Val:** [N] tiles / [N] árboles.
- **Test:** [N] tiles / [N] árboles.
- **Justificación:** árboles del mismo tile comparten contexto visual; partirlos por árbol filtraría información entre train y test.

## 5. Calidad de etiquetas (revisión manual)
- **Mmuestras revisadas:** 20 tiles aleatorios de train.
- **Errores encontrados:** [N]/20 = [%]%.
- **Tipo de error:** [describir: p. ej. árboles faltantes en zonas densas, radios sobredimensionados].
- **Corrección aplicada:** [describir o "ninguna; se documenta como limitación"].
- **Figura:** `docs/figuras/revision_20_muestras.png`.

## 6. Usos previstos y no previstos
- **Previsto:** conteo/inventario forestal urbano y periurbano en imágenes aéreas de resolución similar (~10 cm/px).
- **No previsto:** vigilancia de personas, imágenes de very-high-resolution de dron a baja altura, selvas tropicales (dominio distinto), imágenes nocturnas o con nubes.

## 7. Limitaciones conocidas
- **Dominio:** solo Wroclaw (Polonia), clima templado, zona urbana.
- **Resolución:** ortofoto 1024×1024 a ~10 cm/px.
- **Clase única:** no distingue especie ni estado de salud.
- **Sesgo geográfico:** no validado fuera de Europa central.

## 8. **Versión:** v1.0-final.
