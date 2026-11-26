# Comparación de los tres datasets candidatos (etapa 1)

Revisión del 25/11/2026 sobre los archivos originales, sin modificarlos. Código: notebooks/01_comparar_datasets.ipynb.

## Resumen

| | UNSW Canberra | Kashem | Mahjoubi |
|---|---|---|---|
| Filas de datos | 2188 mezclas (aprox. 3900 pares mezcla-edad) | 810 | 379 |
| Columnas | 92 (encabezado de 3 filas) | 14 | 16 variables sin nombre más la resistencia |
| Estudio identificable | Sí: 168 estudios, numerados del 1 al 168 sin saltos | No | No |
| Edad | 8 edades; resistencia a 28 días en 94.7 % de las filas | 1 a 365 días | Solo 28 días |
| Tamaño de probeta | Sí (3.9 % de vacíos) | No | Sin confirmar |
| Fibras | Tipo, cantidad, longitud y diámetro (con vacíos) | Solo cantidad | Sin nombres |
| Duplicados exactos | Sin medir aún | 18 | 2 |
| Resistencias con 3 o más decimales | 2.2 % | 0.1 % | 41.2 % |

## Decisión provisional (se confirma en la etapa 2)

- UNSW Canberra: dataset principal. Es el único con estudio identificable (permite validar por estudio), curado, varias edades y tamaño de probeta.
- Kashem: no se usa como prueba independiente. Tiene 18 filas duplicadas exactas, no trae columna de estudio y el 36.7 % de sus filas coincide con filas de UNSW (etapa 2).
- Mahjoubi: se excluye de la evaluación. El 41.2 % de sus resistencias tiene 3 o más decimales (indicio de valores generados por un modelo), sus variables no tienen nombre y no trae estudio ni edad.

## Límites de lo verificado

- La numeración de estudios de UNSW es ordenada y completa, pero eso no prueba que cada fila esté asignada a su artículo correcto.
- Los decimales son un indicio, no una prueba.
- Los nombres de las columnas de Kashem (C, S, SF...) se interpretaron a partir de la descripción de la página; los archivos no traen diccionario.
- El significado de las variables de Mahjoubi no se pudo confirmar.

## Pendiente para la etapa 2

- Confirmar la asignación de estudios en UNSW revisando algunos bloques a mano.
- Auditar unidades (por ejemplo, la cantidad de fibra no trae unidad).
- Medir duplicados en UNSW.
- Comprobar solapamiento entre UNSW y Kashem.
- Decidir cómo tratar los 0 y los vacíos de cada columna.
