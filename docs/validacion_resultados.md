# Primeros resultados de validación (etapa 6)

Fecha: 28/11/2026. Solo conjunto de entrenamiento (3132 pares mezcla-edad, 133 estudios). Prueba reservada sin tocar.
Código: src/validacion.py, notebooks/07_validacion.ipynb. Resultados: reports/validacion_inicial.csv.
Protocolo fijado antes de ver resultados (docs/protocolo_validacion.md). Random Forest con hiperparámetros fijos (300 árboles, hojas de al menos 2, máx. variables 0.5), sin ajuste.
Variables del RF: razones y fracciones, edad, curado, fibra (grupo, resistencia, aspecto), probeta (control). No entran cantidades absolutas, norma, país, año ni marcas.

## Expectativas escritas antes de ver los resultados
1. El RMSE crece de aleatoria a mezcla y a estudio: se cumple.
2. El RF gana a la línea base en los tres esquemas, con poca ventaja por estudio: se cumple.
3. La brecha aleatoria-estudio es mucho mayor que la del proyecto 1 (alrededor de 1 MPa): se cumple (11.6 MPa), pero casi toda aparece al pasar de mezcla a estudio.

## Resultados (media y desviación de 25 evaluaciones: 5 pliegues por 5 semillas)
| Esquema | Subconjunto | RMSE RF | R2 RF | RMSE base | R2 base |
|---|---|---|---|---|---|
| Aleatoria | todas | 12.20 (0.66) | 0.91 | 27.94 | 0.55 |
| Por mezcla | todas | 13.70 (1.18) | 0.89 | 27.97 | 0.54 |
| Por estudio | todas | 23.82 (3.01) | 0.66 (0.08) | 28.69 | 0.51 |
| Aleatoria | 28 días | 14.21 (0.89) | 0.85 | 30.76 | 0.30 |
| Por mezcla | 28 días | 15.31 (1.29) | 0.82 | 30.78 | 0.30 |
| Por estudio | 28 días | 25.85 (3.97) | 0.50 (0.12) | 31.28 | 0.26 |

- Reducción del RMSE del RF frente a la línea base: 56 % (aleatoria), 51 % (mezcla), 17 % (estudio).
- Por estudio, semilla 0, RMSE por pliegue: RF 23.3, 29.7, 21.1, 23.4, 22.0; base 26.8, 35.6, 25.3, 27.9, 27.0. R2 RF: 0.52, 0.65, 0.60, 0.73, 0.71. El RF gana en los cinco pliegues.
- Con el RF, quitar los pares cuya dosificación exacta aparece en el entrenamiento (unos 32 de 626 por pliegue) cambia el RMSE por estudio de 23.82 a 23.64.

## Lectura
- La cifra para un estudio nuevo es de unos 24 MPa de RMSE (21 a 30 según el pliegue), no los 12 de la validación aleatoria. Es la que irá al README.
- Para 28 días el R2 por estudio es 0.50: el modelo explica la mitad de la varianza. El R2 de todas las edades está inflado por la propia edad.
- La línea base es débil (R2 de 0.26 a 0.30 a 28 días); ganarle no es exigente.
- La línea base casi no cambia entre esquemas; la brecha del RF viene de que aprende patrones propios de cada estudio.
- Hipótesis sin probar: agrupar por dosificación exacta ayuda poco porque, dentro de un estudio, mezclas casi iguales quedan en grupos distintos.

## Límites
- Las desviaciones mezclan variación entre pliegues y entre semillas; las 25 evaluaciones no son independientes y no son intervalos de confianza.
- Los pliegues por estudio son desiguales (resistencia media de 116 a 146 MPa; el pliegue 3 contiene la mayoría de los pares de autoclave).
- No se ha medido todavía el efecto de los estudios marcados ni de las variables de probeta.
- Los resultados son del entrenamiento; la prueba reservada se usará una sola vez, al final.

## Sensibilidad (esquema por estudio, 5 semillas por 5 pliegues, RF con hiperparámetros fijos)

Fecha: 28/11/2026. Resultados: reports/sensibilidad_inicial.csv. Tres configuraciones: RF completo, RF sin las variables de probeta (decisión 5) y RF entrenado sin los estudios marcados por masa (decisión 10). La validación nunca se modifica.

| Configuración | Todas | 28 días | Estudios marcados | Estudios no marcados |
|---|---|---|---|---|
| RF completo | 23.82 | 25.85 | 24.33 (R2 -0.18) | 23.71 (R2 0.67) |
| Sin probeta | 24.32 | 26.36 | 22.83 (R2 -0.03) | 24.47 (R2 0.65) |
| Sin estudios marcados en entrenamiento | 24.19 | 26.59 | 23.78 (R2 -0.10) | 24.18 (R2 0.65) |

RMSE en MPa. Las cifras de estudios marcados salen de 21 evaluaciones (en 4 el pliegue tenía menos de 5 pares de estudios marcados).

Diferencia pareada respecto del RF completo (misma semilla y pliegue; positivo = peor):
| Configuración | Subconjunto | Diferencia media (desv.) | Evaluaciones peores |
|---|---|---|---|
| Sin probeta | todas | +0.49 (0.89) | 18 de 25 |
| Sin probeta | 28 días | +0.52 (1.27) | 19 de 25 |
| Sin probeta | no marcados | +0.77 (0.88) | 21 de 25 |
| Sin probeta | marcados | -1.50 (2.86) | 6 de 21 |
| Sin marcados | todas | +0.37 (0.72) | 17 de 25 |
| Sin marcados | 28 días | +0.74 (0.81) | 21 de 25 |
| Sin marcados | no marcados | +0.47 (0.76) | 17 de 25 |
| Sin marcados | marcados | -0.54 (1.00) | 6 de 21 |

Variabilidad: el RMSE medio por semilla va de 23.39 a 24.66 (todas; desviación 0.52) y de 25.52 a 26.53 (28 días; desviación 0.40). Entre pliegues (semilla 0) la desviación es 3.35 y 4.01.

## Expectativas escritas antes de ver los resultados
1. Error mayor en los estudios marcados: se cumple en el RMSE (24.33 contra 23.71) y el R2 es negativo.
2. Entrenar sin los marcados mejora menos de 1 MPa o nada: sale ligeramente peor (+0.47 sobre los no marcados).
3. Quitar la probeta empeora poco o nada: empeora +0.49 (todas).
4. Diferencias pareadas menores de 1 MPa y de signo consistente: se cumple en tamaño; el signo es consistente en los no marcados y mixto en los marcados.

## Lectura
- Sobre los estudios marcados el modelo no tiene habilidad (R2 negativo). Por el R2, su dispersión de resistencia es menor (unos 22 MPa de desviación contra unos 41; cálculo aproximado a partir de las medias). Esto no prueba que sus datos estén mal.
- Entrenar sin esos estudios no ayuda: se conservan (decisión 10).
- Quitar la probeta empeora un poco: se conserva como control (decisión 5). No se distingue entre efecto físico del tamaño y correlación con prácticas de laboratorio.
- Las diferencias (0.4 a 0.8 MPa) son menores que la variación entre pliegues (3.4 a 4.0) y del orden de la variación entre semillas (0.4 a 0.5); no se interpretan como efectos firmes.

## Límites
- Las 25 evaluaciones no son independientes (mismos datos en todas las semillas); los conteos de evaluaciones peores no son una prueba de significación.
- Con menos columnas, max_features=0.5 elige un número distinto de variables por división, lo que puede explicar parte de la diferencia sin probeta.
- Son resultados del entrenamiento; la prueba sigue sin tocarse.

## Comparación de modelos (tres esquemas, 5 semillas por 5 pliegues, hiperparámetros fijos)

Fecha: 28/11/2026. Resultados: reports/modelos_iniciales.csv. Código: src/validacion.py (evaluar_modelos). Mismas variables y mismos pliegues para los tres modelos.
Hiperparámetros fijos, sin ajuste. RF: 300 árboles, hojas de al menos 2, máx. variables 0.5. XGBoost: 400 árboles, tasa 0.05, profundidad 5, peso mínimo 3, submuestra 0.8, columnas 0.8, lambda 1. LightGBM: 400 árboles, tasa 0.05, 31 hojas, mínimo 10 por hoja, submuestra 0.8, columnas 0.8, lambda 1.

RMSE medio en MPa (todas las edades) / 28 días:
| Esquema | RF | XGBoost | LightGBM |
|---|---|---|---|
| Aleatoria | 12.20 / 14.21 | 10.84 / 12.67 | 10.19 / 11.82 |
| Por mezcla | 13.70 / 15.31 | 13.22 / 14.71 | 12.70 / 14.06 |
| Por estudio | 23.82 / 25.85 | 23.85 / 25.36 | 23.91 / 25.38 |

R2 por estudio: 0.66 en los tres (todas las edades); 0.50, 0.51 y 0.51 a 28 días.

Diferencia pareada respecto del RF, por estudio (positivo = peor):
| Modelo | Subconjunto | Diferencia media (desv.) | Evaluaciones peores |
|---|---|---|---|
| XGBoost | todas | +0.03 (1.44) | 14 de 25 |
| XGBoost | 28 días | -0.49 (1.43) | 10 de 25 |
| XGBoost | no marcados | +0.24 (1.54) | 17 de 25 |
| XGBoost | marcados | -1.71 (3.65) | 6 de 21 |
| LightGBM | todas | +0.09 (1.45) | 14 de 25 |
| LightGBM | 28 días | -0.46 (1.43) | 11 de 25 |
| LightGBM | no marcados | +0.32 (1.48) | 14 de 25 |
| LightGBM | marcados | -2.57 (4.28) | 5 de 21 |

RMSE por pliegue por estudio (semilla 0, todas las edades): RF 23.3, 29.7, 21.1, 23.4, 22.0; XGBoost 22.0, 30.8, 22.6, 21.3, 21.6; LightGBM 22.7, 30.0, 22.2, 22.0, 21.3.

## Expectativas escritas antes de ver los resultados
1. Por estudio, XGBoost y LightGBM a menos de 1.5 MPa del RF: se cumple (0.03 y 0.09).
2. En validación aleatoria, al menos uno iguala o mejora al RF: se cumple (LightGBM 10.19, XGBoost 10.84).
3. Ningún modelo baja de 20 MPa de RMSE por estudio: se cumple para el promedio (23.8 a 23.9). Las mejores evaluaciones individuales (17.7 a 18.5 de 25) sí bajan; se atribuyen a la composición de los pliegues, sin verificar.

## Lectura
- Con validación por estudio los tres modelos son indistinguibles. El límite está en la información disponible y en cuántos estudios nuevos aparecen, no en el algoritmo.
- La ventaja del boosting sobre el RF es de 16.5 % en validación aleatoria (LightGBM), 7.3 % por mezcla y -0.4 % por estudio. Elegir por validación aleatoria habría sobrestimado la mejora.
- A 28 días la diferencia pareada (-0.5 MPa) es menor que su desviación (1.4); se interpreta como ruido.

## Límites
- Las 25 evaluaciones no son independientes; las diferencias de menos de 1 MPa no se interpretan.
- Los hiperparámetros no se han ajustado: el resultado puede cambiar con ajuste, y se medirá con validación anidada.
- Son resultados del entrenamiento; la prueba sigue sin tocarse.

## Ajuste de hiperparámetros con Optuna (validación anidada por estudio)

Fecha: 28/11/2026. Modelo: XGBoost, elegido por el usuario antes de ajustar (los tres algoritmos empatan por estudio). Resultados: reports/xgb_anidado.csv. Código: src/validacion.py (ajustar_optuna, evaluar_anidado).
Procedimiento: para cada uno de los 5 pliegues externos por estudio (semilla 0), Optuna busca hiperparámetros viendo solo el entrenamiento externo (40 intentos, 5 pliegues internos por estudio) y se evalúa en el pliegue externo. Duración: 260 segundos.
Rangos de búsqueda: n_estimators 200-800, learning_rate 0.02-0.2, max_depth 3-8, min_child_weight 1-20, subsample 0.6-1.0, colsample_bytree 0.5-1.0, reg_lambda 0.1-20.

RMSE en MPa por pliegue externo:
| Pliegue | Fijo | Anidado | Interno | Fijo 28 d | Anidado 28 d |
|---|---|---|---|---|---|
| 0 | 22.03 | 23.02 | 23.98 | 23.68 | 24.50 |
| 1 | 30.80 | 29.15 | 21.39 | 32.75 | 31.06 |
| 2 | 22.56 | 21.72 | 24.25 | 23.71 | 22.73 |
| 3 | 21.31 | 21.34 | 23.83 | 24.15 | 24.07 |
| 4 | 21.62 | 20.89 | 24.75 | 19.98 | 19.84 |
| Media | 23.67 | 23.22 | 23.64 | 24.85 | 24.44 |

Diferencia anidado menos fijo: -0.44 MPa (-0.41 a 28 días), con desviación de unos 1.0 entre pliegues; mejora en 3 de 5 pliegues.

Hiperparámetros elegidos por pliegue (n_estimators; learning_rate; max_depth; min_child_weight; subsample; colsample_bytree; reg_lambda):
| Pliegue | n_est | lr | prof. | mcw | subs. | colsample | lambda |
|---|---|---|---|---|---|---|---|
| 0 | 600 | 0.024 | 7 | 17 | 0.723 | 0.580 | 1.010 |
| 1 | 500 | 0.029 | 7 | 2 | 0.748 | 0.605 | 0.288 |
| 2 | 600 | 0.023 | 7 | 14 | 0.684 | 0.564 | 0.532 |
| 3 | 200 | 0.041 | 4 | 14 | 0.658 | 0.668 | 0.312 |
| 4 | 200 | 0.030 | 7 | 14 | 0.711 | 0.865 | 0.648 |

## Expectativas escritas antes de ver los resultados
1. RMSE anidado a menos de 1 MPa del fijo: se cumple (-0.44).
2. max_depth con al menos tres valores distintos entre pliegues: no se cumple (7, 7, 7, 4, 7).
3. Error interno menor que el externo en general: no se cumple (solo en el pliegue 1; en los otros cuatro el interno es mayor).

## Lectura
- La mejora del ajuste (-0.44 MPa) no se distingue de cero con 5 pliegues y una semilla (desviación entre pliegues de 1.0; entre semillas, unos 0.5).
- Cuatro de cinco pliegues eligen profundidad 7, tasa de aprendizaje baja (0.023 a 0.041) y mucho muestreo (subsample 0.66 a 0.75).
- subsample, colsample_bytree y reg_lambda caen cerca del límite inferior de su rango. El rango no se amplía después de ver el resultado.
- El pliegue externo difícil (el 1) domina más que el sesgo de selección de hiperparámetros.

## Decisión sobre el modelo final (pendiente de confirmación del usuario)
Criterio: el modelo final se produce con el mismo procedimiento que se validó (Optuna, 40 intentos, validación interna por estudio, semilla 0), aplicado a todo el entrenamiento. La evidencia de que ajustar ayude es débil; la elección se basa en la coherencia del procedimiento. La cifra de desarrollo del README es la anidada (23.22 MPa).

## Límites
- Una sola semilla y una sola partición externa.
- El rango de búsqueda pudo limitar el resultado.
- Son resultados del entrenamiento; la prueba sigue sin tocarse.