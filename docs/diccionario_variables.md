# Diccionario de variables y reglas de limpieza (etapa 3)

Fecha: 26/11/2026. Código: src/limpieza.py (función limpiar_unsw) y notebooks/03_variables_limpieza.ipynb.
Entrada: la tabla cruda de UNSW (2188 mezclas). Salida: 54 columnas, una fila por mezcla, sin borrar filas.

## Principios
1. No se imputa nada en la limpieza. Si hace falta rellenar, se hará dentro de la validación, solo con datos de entrenamiento.
2. Un vacío se deja vacío. Cuando tiene significado (sin fibra, sin arena) se añade una columna indicadora.
3. Las filas dudosas se marcan, no se eliminan. Su efecto se mide después con un análisis de sensibilidad. Las marcas usan solo variables de entrada, nunca la resistencia.
4. El código comprueba la posición y el nombre de cada columna; si el archivo cambia de estructura, falla con un mensaje claro.

## Identificación
| Variable | Regla |
|---|---|
| fila_excel | Fila del Excel original (empieza en 4). Sirve para rastrear. |
| estudio_id | Número extraído de "Ref-N". Rellenado hacia abajo (asignación inferida; 164 bloques de más de una fila, 64 sin celda combinada). Base de la validación por estudio. |
| pais | 27 países tras quitar espacios y unificar mayúsculas. |
| anio | 165 de 168 estudios; faltan Ref-37, Ref-38 y Ref-39 (27 filas). No se rellena. |
| mezcla_etiqueta | Mix-ID tal cual. No es identificador (214 vacíos, unos 695 repetidos). |

## Composición (kg/m3 según el encabezado; unidad supuesta, ver límites)
Variables numéricas: cemento, cemento_grado_MPa, humo_silice, ceniza, caliza, cuarzo, vidrio, cascarilla_arroz, metacaolin, ggbfs, escoria, nano_caco3, nano_al2o3, nano_tio2, nanosilice, filler, arena, agua, sp.
- Un 0 significa "no se usó". Estas columnas no tienen vacíos, salvo sp (8).
- escoria_total = ggbfs + escoria. Nunca coinciden en la misma fila (245 y 112 filas), por lo que no duplican masa.
- Adiciones muy raras: nano_al2o3 (1 mezcla), nano_tio2 (6), cascarilla_arroz (35). Un modelo no aprende su efecto; agrupar en "otras adiciones" en la etapa 5.
- sin_arena (67 filas en 13 estudios): arena = 0. Se conserva el 0; la masa total es normal (mediana 2411), así que no parece un dato perdido.
- arena_max_mm: 20 valores traían un espacio fino invisible; se recuperan al quitarlo.
- sp: cantidad del producto; no se sabe si el agua del aditivo está contada en el agua.
- cemento_grado_MPa: 39.3 % de vacíos.

## Fibras
| Variable | Regla |
|---|---|
| tiene_fibra | 1475 filas. Tipo y cantidad están vacíos en exactamente las mismas 713 filas; se interpreta vacío como "sin fibra" (no probado). |
| fibra_clase | acero 1331, sintética 136, vidrio 6, carbono 2, sin_fibra 713. Se agrupan las grafías (Steel Fiber, Steel Fibre, straight seel fiber...). |
| fibra_inferida | 7 filas (Ref-24, Ref-29, Ref-136) con etiqueta ambigua clasificadas como acero por su resistencia (2400-2500 MPa) y cantidad. Ref-136 no trae resistencia. |
| fibra_kg_m3 | Las cantidades se agrupan en múltiplos de volumen (39, 78, 117, 156 kg/m3 en acero), compatible con kg/m3. Hay 36 filas por encima de 300 (hasta 624), en 8 estudios. |
| fibra_largo_mm, fibra_diam_mm, fibra_resist_MPa | Numéricas. El diámetro mínimo es 0.0031 mm: revisar. La resistencia de la fibra falta en 56.7 %. |
| fibra2_kg_m3 | Segunda fibra (híbridos); 3 filas traen un guion y quedan vacías. Muy pocos casos. |

## Curado
| Variable | Regla |
|---|---|
| curado_familia | ambiente 1311, termico 780, autoclave 89, 8 sin etiqueta. Respaldado por la temperatura (ambiente 20-30 C, térmico 65-200, autoclave 85-210). Steam, heat y hot water no se distinguen por temperatura (mediana 90) y no se separan. |
| curado_T_C | Numérica. 158 filas de ambiente no tienen temperatura; no se les pone 20 C. |
| curado_humedad_pct | 60.5 % de vacíos. |
| curado_presion_MPa | Extraída del texto (2.0: 53 filas, 1.2: 12, 1.7: 6). Solo aparece en autoclave. |

## Probeta y norma
| Variable | Regla |
|---|---|
| probeta_forma | cubo 1296, prisma 552, cilindro 254, 86 vacíos. |
| probeta_a_mm, probeta_h_mm | Lado o diámetro, y altura o largo, en mm. |
| norma_familia | ASTM C109 658, GB 333, EN 196-1 292, ASTM C39 222, BS 1881 76, EN 12390 54, otra 103, 450 vacías. Algunas normas "otra" parecen de otras propiedades (módulo, flexión); es una sospecha sin comprobar. La probeta y la norma pueden delatar al estudio. |

## Resistencia a compresión (MPa)
cs_1d, cs_3d, cs_7d, cs_14d, cs_21d, cs_28d, cs_56d, cs_90d. Formato ancho; pasa a formato largo (mezcla y edad) en la etapa de validación.
- Tres celdas de las filas 580-582 traían el texto "EN 196-1" en las columnas de 1 a 21 días; quedan vacías.
- Con valor: 28 días en 2073 mezclas; unos 3900 pares mezcla-edad en total.

## Marcas
| Variable | Filas | Regla |
|---|---|---|
| masa_total_kg_m3 | | Suma de materiales, incluida la fibra. Mediana 2462. |
| marca_masa_atipica | 178 | Masa total fuera de 2000-2800 kg/m3. Diez estudios concentran el 83 %. Ref-139 es el primero a revisar. |
| duplicado_exacto | 9 | Filas idénticas dentro de un mismo estudio; ninguna entre estudios. |

## Límites
- La asignación de estudios es inferida, no verificada fila por fila.
- Las unidades en kg/m3 son una suposición razonable respaldada por la masa total, no una confirmación.
- La masa atípica de varios estudios no se explica por el aditivo; la sospecha (agregado) no está comprobada.
- Kashem se solapa 36.7 % con UNSW y no se usa como prueba externa.

## Pendiente
- Etapa 4: definir qué se considera UHPC sin filtrar por la resistencia; explorar la cola alta; revisar Ref-139 y el diámetro mínimo de fibra.
- Etapa 5: razones (agua/ligante, fracciones de adiciones, arena/ligante), agrupar adiciones raras.
- Etapa 6: análisis de sensibilidad con y sin estudios marcados.