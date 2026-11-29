# Resultados de la prueba reservada (etapa 7)

Fecha: 29/11/2026. Evaluación única, según docs/protocolo_prueba.md, con el modelo fijado en el commit 44a1249 (huellas verificadas: las tres coinciden). Resultados en reports/prueba_resultados.csv y reports/prueba_predicciones.csv; código en notebooks/09_prueba.ipynb.
Prueba: 783 pares mezcla-edad, 420 mezclas y 33 estudios con resistencia (de 453 mezclas y 34 estudios de la partición; los restantes no tienen resistencia). Sin pares excluidos por vacíos.
Intervalos: 95 % por remuestreo de estudios con reemplazo (2000 remuestreos, semilla 2026, percentiles 2.5 y 97.5). Solo se calculan con 3 o más estudios.

## Resultados principales (RMSE y MAE en MPa)
| | XGBoost | Línea base | Diferencia de RMSE (base menos XGBoost) |
|---|---|---|---|
| RMSE, todas las edades | 25.34 [18.02, 31.83] | 30.11 [23.06, 36.93] | 4.78 [2.59, 7.10] |
| R2, todas las edades | 0.57 [0.34, 0.73] | 0.39 [0.08, 0.57] | |
| MAE, todas las edades | 19.13 [14.09, 24.41] | 23.11 [17.95, 28.60] | |
| RMSE, 28 días | 29.86 [17.69, 36.89] | 34.74 [22.90, 42.39] | 4.87 [1.96, 7.83] |
| R2, 28 días | 0.21 [-0.25, 0.54] | -0.07 [-0.68, 0.32] | |
| MAE, 28 días | 22.77 [13.78, 29.48] | 26.90 [17.92, 33.56] | |

## Subconjuntos informativos (no se decidió nada con ellos)
| Subconjunto | Pares | Estudios | RMSE XGBoost | R2 XGBoost | RMSE base | Diferencia |
|---|---|---|---|---|---|---|
| Estudios no marcados | 759 | 32 | 25.60 [18.17, 32.29] | 0.56 | 30.36 | 4.76 [2.59, 7.05] |
| Estudios marcados (Ref-88) | 24 | 1 | 14.65 | 0.79 | 20.90 | 6.25 |
| Con arena | 735 | 32 | 25.56 [18.16, 32.30] | 0.56 | 30.46 | 4.90 [2.69, 7.12] |
| Sin arena | 48 | 4 | 21.68 [15.35, 36.48] | 0.61 [-0.09, 0.80] | 24.16 | 2.48 [-3.43, 8.53] |
| Dosificación nueva | 755 | 31 | 25.74 [18.04, 32.52] | 0.56 | 30.48 | 4.74 [2.48, 7.28] |
| Dosificación presente en el entrenamiento | 28 | 2 | 9.38 | 0.89 | 17.71 | 8.34 |
| Fibra de vidrio | 24 | 1 | 16.30 | -0.01 | 18.81 | 2.51 |

## Expectativas escritas antes de ver los resultados
1. RMSE entre 20.9 y 29.2 MPa: se cumple (25.34).
2. Intervalo de al menos 3 MPa de semiamplitud: se cumple (6.9).
3. Gana a la línea base, pero el intervalo de la diferencia podría incluir 0: gana y el intervalo no incluye 0.
4. R2 a 28 días entre 0.2 y 0.6: se cumple al límite (0.21), con intervalo que incluye valores negativos.
5. RMSE mayor en sin arena y en vidrio que el global: no se cumple (21.68 y 16.30). En esos grupos la resistencia varía menos; el R2 es la medida comparable (vidrio: -0.01).
6. Sin pares excluidos por vacíos: se cumple.

## Lectura
- El XGBoost reduce el RMSE de la línea base un 16 %, con intervalo que excluye 0 en todas las edades y a 28 días.
- Coincide con el desarrollo: la estimación anidada era 23.22 (todas las edades) y 24.44 (28 días) frente a 25.34 y 29.86 en la prueba; ambos valores caen dentro de los intervalos de la prueba.
- Para un estudio nuevo el error típico es de unos 25 a 30 MPa, cerca del 20 % de una resistencia típica de 145 MPa. A 28 días el R2 es 0.21 y su intervalo llega a valores negativos: no se puede descartar que el modelo explique muy poco de la variación entre estudios.
- La fuga de dosificación es pequeña: solo 28 de 783 pares (3.6 %) tienen dosificación presente en el entrenamiento, y en las 755 restantes el RMSE es 25.74.
- Concentración del error: Ref-85 (64 pares, resistencia media 173 MPa, RMSE 49.1; línea base 56.2) aporta el 30.6 % de la suma de errores cuadráticos, y Ref-48 (72 pares, 188 MPa, RMSE 38.8; línea base 40.7) el 21.6 %. Juntos son el 17 % de los pares y el 52 % del error. La línea base también falla en ellos.
- A posteriori, cálculo aproximado hecho a mano sin ellos: RMSE de unos 19 MPa (línea base unos 24.5). No se usa como cifra principal. Hipótesis sin comprobar: el modelo subestima las resistencias altas porque los árboles no extrapolan.

## Límites
- Solo 33 estudios: los intervalos son amplios y dependen de pocos estudios (Ref-85 y Ref-48 aportan el 30 % de las mezclas de la prueba).
- Los subconjuntos de uno a cuatro estudios (marcados, sin arena, vidrio, dosificación del entrenamiento) no permiten conclusiones; los de un solo estudio no tienen intervalo.
- La prueba casi no contiene masa atípica y contiene las 6 mezclas con vidrio, clase ausente en el entrenamiento.
- Resultado de una evaluación única; no se ha vuelto a ejecutar con otra configuración.