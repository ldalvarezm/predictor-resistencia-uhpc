# Modelo de la app y equivalencia con el entrenamiento (etapa 9, paso 1)

Fecha: 30/11/2026. Código: src/app_core.py y notebooks/14_modelo_app.ipynb. Archivos: models/xgb_app.json, models/xgb_app_meta.json; huellas en docs/hashes_modelo_app.txt.

## Modelo de la app
- Mismos hiperparámetros que models/xgb_final.json, sin nuevo ajuste, entrenado con entrenamiento y prueba juntos: 3915 pares, 166 estudios (3132 y 783 pares; 133 y 33 estudios). 26 columnas de entrada.
- No tiene evaluación externa. Las cifras de rendimiento son las de docs/prueba_resultados.md (modelo xgb_final): RMSE 25.34 MPa y R2 0.57 para todas las edades; 29.86 MPa y 0.21 a 28 días.
- No se calcula ninguna métrica de este modelo sobre la prueba (la ha visto en el entrenamiento).

## Equivalencia con el entrenamiento
- La función entradas_a_matriz recibe las entradas del usuario y llama a la misma agregar_variables y a la misma matriz de modelo que el entrenamiento.
- Con los 3915 pares reales (entradas reconstruidas desde la tabla limpia agrupando puzolanas y finos): diferencia máxima de la matriz 0.0 (3915 x 26), mismas posiciones de vacío, ninguna columna distinta.
- Predicciones con xgb_final por las dos rutas: diferencia máxima 0.0 MPa; 0 de 3915 pares con diferencia mayor que 1e-6.
- Modelo guardado y recargado: diferencia 0.0.
- Mezcla inventada de demostración (a/l 0.180, fibra/ligante 0.156): predicción de 151.9 MPa. Con tipo "sin fibra", los datos de fibra escritos se ignoran (diferencia 0.0).

## Expectativas escritas antes de ver los resultados
1. Matriz idéntica: se cumple.
2. Predicciones idénticas: se cumple (no hizo falta la hipótesis del redondeo).
3. 3915 pares y 166 estudios: se cumple.
4. Archivo recargado idéntico: se cumple.
5. Ejemplo con a/l 0.180, fibra/ligante 0.156 y predicción entre 140 y 190 MPa: se cumple.

## Límites
- La prueba reconstruye las entradas desde la tabla limpia: verifica el cálculo, no las unidades que escriba un usuario.
- No volver a ejecutar las celdas de entrenamiento y huellas del notebook 14: regenerarían el modelo y cambiarían las huellas.