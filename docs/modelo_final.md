# Modelo final (etapa 7)

Fecha: 28/11/2026. Fijado antes de abrir la prueba reservada. Código: src/validacion.py (ajustar_modelo_final), notebooks/08_modelo_final.ipynb.
Archivos: models/xgb_final.json, models/xgb_final_meta.json, models/baseline_fisico.json. Huellas SHA256 en docs/hashes_modelo_final.txt.

## Procedimiento
Optuna (40 intentos, 5 pliegues internos por estudio, semilla 0) con todo el entrenamiento (3132 pares, 133 estudios) y reentrenamiento con los mejores hiperparámetros. Duración: 45 segundos. El RMSE interno es 22.74 MPa; está calculado sobre los mismos datos que eligieron los hiperparámetros, por lo que es optimista. La estimación honesta es la anidada: 23.22 MPa por estudio.

## Hiperparámetros de XGBoost (26 columnas de entrada)
| Parámetro | Valor | Rango de búsqueda |
|---|---|---|
| n_estimators | 200 | 200-800 |
| learning_rate | 0.0361 | 0.02-0.2 |
| max_depth | 6 | 3-8 |
| min_child_weight | 18 | 1-20 |
| subsample | 0.6015 | 0.6-1.0 |
| colsample_bytree | 0.5087 | 0.5-1.0 |
| reg_lambda | 0.1046 | 0.1-20 |

## Expectativas escritas antes de ver los resultados
1. RMSE interno entre 22 y 25 MPa: se cumple (22.74).
2. max_depth de 6 o más: se cumple (6).
3. El archivo guardado reproduce las predicciones del modelo en memoria: se cumple (diferencia máxima 0.0).

## Línea base física (ajustada con todo el entrenamiento)
Coeficientes de ln(fc): a/l -0.72, ln(edad) 0.204, térmico 0.229, autoclave 0.508 (el intercepto está en models/baseline_fisico.json). Los signos son coherentes. En escala de resistencia equivalen, de forma aproximada, a +26 % por curado térmico, +66 % por autoclave, +15 % por duplicar la edad y -7 % por cada +0.1 de a/l.

## Límites
- Cinco de los siete hiperparámetros quedaron en el borde de su rango (subsample, colsample_bytree, reg_lambda y n_estimators en el mínimo; min_child_weight cerca del máximo). El rango limitó la búsqueda. Se mantiene porque es el procedimiento validado; ampliarlo después de ver la prueba sería a posteriori y se declararía.
- No volver a ejecutar las celdas de ajuste y guardado del notebook 08: regenerarían los archivos del modelo y sus huellas.
- La prueba reservada no se ha cargado.