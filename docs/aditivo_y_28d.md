# SHAP a 28 días y el signo del aditivo (etapa 8, paso 3)

Fecha: 30/11/2026. Solo el entrenamiento (3132 pares; 1653 a 28 días). Modelo: models/xgb_final.json. Código: notebooks/13_aditivo_y_28d.ipynb. No cambia el modelo ni las cifras de la prueba.
Importancia por grupo: media del valor absoluto de la contribución SHAP del grupo, centrada en la media del subconjunto (por eso los valores de todas las edades difieren ligeramente de docs/shap_resultados.md; esta tabla los sustituye).

## SHAP por grupo
| Grupo | MPa a 28 d | % a 28 d | % todas las edades |
|---|---|---|---|
| Curado | 14.12 | 31.6 | 20.9 |
| Fibra | 10.19 | 22.8 | 17.5 |
| Agua/ligante | 4.06 | 9.1 | 6.2 |
| Probeta (control) | 4.06 | 9.1 | 6.7 |
| Otras adiciones y finos | 3.93 | 8.8 | 6.6 |
| Humo de sílice | 3.58 | 8.0 | 5.8 |
| Aditivo | 1.81 | 4.0 | 3.1 |
| Edad | 1.47 | 3.3 | 30.5 |
| Arena | 1.47 | 3.3 | 2.7 |
- Curado y fibra suman el 54 % a 28 días. La probeta (control) pesa lo mismo que agua/ligante: compatible con que actúe como etiqueta del estudio.
- La edad a 28 días no queda en cero (1.47 MPa): su contribución depende de otras variables.

## Aditivo (sp_pct_ligante)
- Barrido a 28 días (percentiles 2.5 a 97.5 del entrenamiento, de 0.64 a 6.61 % del ligante): 156.6, 151.1, 148.4, 150.8, 148.9, 148.2, 148.1, 147.6, 145.4, 145.8 MPa. Cambio total -10.8 MPa; el 77.8 % de los pasos baja; tres cuartas partes de la caída están entre 0.64 y 1.96.
- Datos crudos a 28 días (1645 pares, 131 estudios): aditivo contra resistencia, Spearman global +0.07, mediana dentro del estudio -0.04 (negativa en 30 de 56). Aditivo contra a/l: global +0.04, mediana dentro del estudio +0.51 (negativa en 19 de 47). a/l contra resistencia: global -0.16, mediana dentro del estudio -0.20 (negativa en 37 de 50).

## Expectativas escritas antes de ver los resultados
1. A 28 días, curado, fibra y a/l entre los cuatro primeros grupos y la edad por debajo del 5 %: se cumple (a/l empata con probeta en el tercer lugar; edad 3.3 %).
2. El barrido del aditivo baja: se cumple (-10.8 MPa).
3. En los datos crudos, correlación global del aditivo con la resistencia menor que -0.1: no se cumple (+0.07).
4. Dentro del estudio, aditivo y a/l con mediana menor que -0.2: no se cumple (+0.51, signo contrario).

## Lectura
- El efecto negativo del aditivo es un efecto parcial aprendido por el modelo; no aparece en los datos crudos (global +0.07, dentro del estudio casi 0). No se interpreta como efecto físico.
- Hipótesis 1 (sin comprobar): sp_pct_ligante y a_l comparten el denominador (ligante); si el ligante cambia dentro de un estudio con agua y aditivo parecidos, las dos razones se correlacionan por construcción.
- Hipótesis 2 (sin comprobar): el aditivo es masa de producto y un producto líquido suele aportar agua que no figura en la columna de agua; más aditivo implicaría un a/l efectivo mayor. El dataset no informa el contenido de sólidos.
- Decisión: el modelo no se modifica. En la app y en el README el aditivo no se presentará como "más aditivo baja la resistencia"; se presenta como variable que el modelo usa, con su advertencia.

## Comprobación de las hipótesis (etapa 8, paso 4)

Fecha: 30/11/2026. 1645 pares a 28 días, 131 estudios (entrenamiento). Código: notebooks/13_aditivo_y_28d.ipynb, celdas 5 a 7.

Correlaciones dentro del estudio (Spearman; estudios con 5 o más mezclas y 3 o más valores distintos de ambas variables):
| Par | Estudios | Mediana | Negativos |
|---|---|---|---|
| Aditivo (% del ligante) contra ligante | 49 | -0.78 | 35 |
| a/l contra ligante | 46 | -0.94 | 39 |
| Aditivo en kg/m3 contra agua | 22 | +0.11 | 10 |
| Aditivo en kg/m3 contra ligante | 29 | +0.70 | 4 |

Regresión con efectos fijos por estudio (variables restadas de su media por estudio; MPa por +0.1 de a/l, de fibra/ligante y de fracción de humo de sílice, y por +1 punto de aditivo; estimaciones lineales descriptivas, sin incertidumbre):
| Modelo | a/l | Aditivo | Fibra | Humo de sílice |
|---|---|---|---|---|
| Solo aditivo | | +0.13 | | |
| a/l y aditivo | -17.64 | +1.08 | | |
| a/l, aditivo, fibra y humo | -24.28 | -0.57 | +16.5 | +7.64 |

Sensibilidad a la fracción k de agua supuesta en el aditivo (a/l efectivo = (agua + k x aditivo) / ligante; modelo completo): coeficiente del aditivo -0.57 (k=0), +0.16 (0.3), +0.65 (0.5), +1.13 (0.7); a/l efectivo -24.28 en las cuatro.

## Expectativas escritas antes de ver los resultados
1. Aditivo contra ligante, mediana menor que -0.3: se cumple (-0.78).
2. Coeficiente de a/l negativo y del aditivo entre -2 y +1 MPa por punto: se cumple en el modelo completo (-24.28 y -0.57); en el de dos variables el aditivo es +1.08.
3. El coeficiente del aditivo sube hacia cero al subir la fracción de agua: se cumple, pero la prueba estaba mal diseñada. El a/l efectivo es a/l mas 0.1 x k x (aditivo en %), así que el coeficiente cambia siempre en 0.1 x k x 24.28 = 2.43 x k. Es una identidad algebraica y no aporta evidencia sobre la hipótesis 2.

## Lectura
- Hipótesis 1 (razones con denominador compartido): respaldada. Dentro del estudio, a/l y el aditivo en porcentaje bajan ambos al subir el ligante (-0.94 y -0.78), por lo que se correlacionan entre sí (+0.51); las masas crudas de aditivo y agua casi no se relacionan (+0.11).
- El coeficiente del aditivo cambia de signo según los controles (+0.13, +1.08, -0.57): no está identificado con estos datos. El -0.57 equivale a unos -3.4 MPa en el rango del barrido (0.64 a 6.61 puntos), más de tres veces menos que los -10.8 MPa del modelo; no se conoce la causa de la diferencia.
- Hipótesis 2 (agua oculta): no se contrasta con este diseño. El punto de equilibrio es k de 0.23: con más de ese 23 % de agua en la masa del aditivo, su efecto interno dejaría de ser negativo. Compatible con la hipótesis, no una prueba; el contenido de agua de los aditivos no está en el dataset.
- Otros efectos parciales de la regresión: fibra +16.5 por +0.1 (unos +24.8 para 0.15, cerca del +26.4 del barrido del modelo y por debajo del +32 observado dentro del estudio); humo de sílice +7.64 por +0.1 (la correlación interna simple era casi nula: 0.03; el efecto aparece al controlar por a/l y fibra).
- Decisión: el modelo no se modifica. En la app y el README el aditivo no se presenta como "más aditivo baja la resistencia".

## Límites
- Regresión lineal descriptiva, sin intervalos, sobre estudios con variación suficiente de las variables.
- a/l y aditivo en porcentaje comparten el denominador y no se pueden separar bien.
- Todo es del entrenamiento; la prueba ya se abrió y no se usa para interpretar.