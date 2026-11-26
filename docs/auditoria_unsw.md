# Auditoría del dataset UNSW (etapa 2)

Revisión del 26/11/2026 sobre el archivo original, sin modificarlo. Código: src/carga_unsw.py y notebooks/02_auditoria_unsw.ipynb.

## Estructura
- 2188 mezclas, 92 columnas, encabezado de 3 filas (grupo, subgrupo, variable). La columna fila_excel permite volver a la fila original.
- 3915 pares mezcla-edad con resistencia; 2073 mezclas tienen resistencia a 28 días.

## Estudios (168, ordenados del 1 al 168 sin saltos)
- La referencia del estudio se rellenó hacia abajo. De 164 bloques de más de una fila, 100 coinciden con una celda combinada del Excel y 64 no tienen respaldo en el archivo.
- Se revisaron a mano 3 bloques (Ref-21, Ref-30, Ref-67): cada uno es una sola serie. Ref-21 son 9 mezclas por 3 curados.
- Límite: la asignación es inferida, no verificada fila por fila.
- Año de publicación: 165 de 168 estudios (faltan Ref-37, Ref-38, Ref-39). Se dejan vacíos.
- Países: 27 tras normalizar mayúsculas y espacios; China tiene 72 estudios (43 %). Sesgo geográfico a declarar.
- Los estudios son muy desiguales: mediana de 8.5 mezclas, máximo 112 (Ref-144).

## Identificación de mezclas
- Mix-ID no es un identificador: 214 vacíos y unos 695 repetidos con valor (la misma mezcla aparece con distintos curados dentro de un estudio).

## Duplicados
- 9 filas sobrantes en 8 grupos de filas idénticas, todos dentro de un mismo estudio; ninguno entre estudios. Solo detecta copias exactas.

## Formato
- Presión de curado: 71 filas, todas en texto (por ejemplo "2 MPa for 8hrs").
- Tamaño máximo de arena: 20 valores no convertibles a número.
- Resistencia a 1, 3, 7, 14 y 21 días: 3 celdas por columna con el texto "EN 196-1" (nombre de una norma).
- Tamaño de probeta: texto con formatos distintos; hay que normalizarlo.
- Cantidades de material: numéricas, sin texto.

## Masa total por m3
- Mediana 2462 kg/m3. 178 filas (8.1 %) fuera de 2000-2800; 10 estudios concentran 148 (83 %).
- El aditivo no explica la mayoría (solo Ref-139 y en parte Ref-103). La razón agua/ligante es normal en esos estudios.
- Sospecha, sin comprobar: la discrepancia está en el agregado (Ref-155 tiene arena de 464 kg/m3 con cemento 580).
- Ref-63 aparece también entre los estudios que más coinciden con Kashem.
- Decisión pendiente (etapa 3): análisis de sensibilidad con y sin estos estudios, con una regla basada solo en variables de entrada.

## Solapamiento con Kashem
- 297 de 810 filas de Kashem (36.7 %) coinciden con filas de UNSW (cemento, humo de sílice, agua, edad y resistencia redondeados a enteros). Criterio aproximado.
- Kashem no es independiente de UNSW y no se usa como prueba externa.

## Pendiente
- Diccionario de variables y reglas de limpieza (etapa 3): faltantes, ceros, textos, unidades, curado, probeta.
- Definir qué se considera UHPC sin filtrar por la resistencia (etapa 4).