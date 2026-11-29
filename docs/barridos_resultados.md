# Barridos de una variable del modelo final (etapa 8, paso 2)

Fecha: 30/11/2026. Solo el entrenamiento: 1673 mezclas (ambiente 968, térmico 632, autoclave 73; 544 sin fibra, 1129 con fibra). Modelo: models/xgb_final.json. Código: notebooks/12_barridos.ipynb. Figura: reports/figures/barridos_01.png.
Método: se cambia una variable en todas las mezclas y se promedia la predicción, con el resto de la receta de cada mezcla fija. Son contrafactuales: donde faltan datos la curva es una extrapolación del modelo sin observación que la respalde. No cambian el modelo ni las cifras de la prueba.

## Edad: razón respecto de 28 días (modelo; observado en la exploración)
| Edad (días) | Ambiente | Térmico | Autoclave |
|---|---|---|---|
| 1 | 0.49 (0.47) | 0.61 | 0.61 |
| 3 | 0.67 (0.66) | 0.84 | 0.77 (0.96) |
| 7 | 0.77 (0.80) | 0.88 (0.92) | 0.81 (0.99) |
| 14 | 0.89 (0.90) | 0.94 (0.94) | 0.91 |
| 21 | 0.97 | 0.98 (0.96) | 0.98 |
| 56 | 1.07 (1.09) | 1.05 (1.02) | 1.00 |
| 90 | 1.09 (1.11) | 1.06 (1.03) | 1.01 |
- La razón del modelo es media de predicciones a la edad t entre media a 28 días; la observada es la mediana de razones por mezcla. No son idénticas.
- Ambiente sigue de cerca lo observado (diferencia máxima 0.03). Térmico y autoclave a 1 y 3 días no tienen respaldo: las 119 observaciones de 1 día son todas de curado ambiente.
- Autoclave a 3 y 7 días: el modelo da 0.77 y 0.81 frente a 0.96 y 0.99 observados (un solo estudio, 5 pares por edad); probablemente subestima la resistencia temprana del autoclave.
- Monotonía por mezcla: el 6.8 % tiene alguna caída al aumentar la edad (ambiente 4.3 %, térmico 7.8 %, autoclave 30.1 % con 73 mezclas); caída mediana de 1.55 MPa y máxima de 7.59.

## Agua/ligante, a 28 días
- De a/l 0.113 a 0.300 la resistencia media baja de 163.7 a 137.1 MPa (26.6 MPa, unos 14 MPa por cada 0.1). El 90.9 % de los pasos consecutivos baja; en el 100 % de las mezclas subir a/l entre los extremos baja la resistencia.
- La curva es escalonada: casi plana de 0.113 a 0.130 (163.7 a 163.4), cae de 0.130 a 0.164 (a 148.2) y es casi plana de 0.164 a 0.198 (147.1 a 147.6). Forma típica de un modelo de árboles; no se sabe cuánto es física.

## Fibra de acero, a 28 días (aspecto 65, resistencia 2500 MPa; medianas del entrenamiento)
- Fibra/ligante de 0 a 0.30: 135.6, 146.7, 153.2, 162.1, 166.7, 168.4, 168.4 MPa. De 0 a 0.15: +26.4 (todas las mezclas) y +24.5 (solo las originalmente sin fibra); observado dentro del estudio, +32 (no es la misma cantidad).
- Satura en 168.4 desde 0.25; el p95 de fibra/ligante en el entrenamiento es 0.237. Es la no extrapolación de los árboles.

## Curado y temperatura, a 28 días
- Régimen mediano del entrenamiento: ambiente 20 °C y 95 % de humedad; térmico 90 °C y 100 %; autoclave 210 °C y 2.0 MPa.
- Resistencia media con cada régimen aplicado a todas las mezclas: ambiente 140.5, térmico 172.3, autoclave 201.6 MPa. Térmico menos ambiente, +31.8 (observado dentro del estudio, +35.2); autoclave menos ambiente, +61.1 (+62.5); autoclave menos térmico, +29.3 (+23.8). Las observadas son medianas de diferencias por estudio, no la misma cantidad.
- Temperatura del régimen térmico: 60 °C, 160.3; 70, 166.9; 80, 167.0; 90, 172.3; 100, 177.9; 120, 177.9; 150, 178.6; 180, 178.4; 200, 178.4. Sube hasta 100 °C y luego se aplana. La meseta probablemente refleja falta de datos (la auditoría de curado mostró unas 18 mezclas con etiquetas explícitas de 150 a 200 °C en todo el dataset), no física; 60 °C queda por debajo del mínimo del curado térmico (65 °C).

## Expectativas escritas antes de ver los resultados
1. Curvas medias de edad sin decrecer en ambiente y térmico: se cumple (también en autoclave).
2. Ambiente a menos de 0.10 de lo observado de 3 a 90 días y a menos de 0.15 a 1 día: se cumple (máximo 0.03).
3. Térmico entre 0.85 y 1.00 a 7 días y entre 1.00 y 1.10 a 56 y 90 días: se cumple (0.88, 1.05, 1.06).
4. a/l: más del 70 % de pasos que bajan y caída total de 5 a 40 MPa: se cumple (90.9 % y 26.6 MPa).
5. Fibra de 0 a 0.15: +15 a +45 MPa, sin decrecer hasta 0.20: se cumple (+26.4).
6. Térmico menos ambiente de 20 a 50; autoclave menos ambiente de 40 a 90; autoclave menos térmico de 10 a 45: se cumple (31.8, 61.1, 29.3).
7. Temperatura sin decrecer entre 60 y 100 °C: se cumple.
8. Menos del 15 % de las mezclas con alguna caída al aumentar la edad: se cumple (6.8 %).
Las ocho se cumplen, pero eran rangos amplios: no demuestran que el modelo sea físicamente correcto, solo que no contradice lo esperado en estos barridos.

## Límites
- Son contrafactuales sobre el entrenamiento; no se validan con la prueba.
- Las curvas escalonadas y las mesetas son rasgos de un modelo de árboles y de la falta de datos en los extremos.
- Autoclave se apoya en 7 estudios y 73 mezclas.