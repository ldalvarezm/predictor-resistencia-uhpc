# Dependencias ligeras de la app (etapa 9, paso 3)

Fecha: 01/12/2026. Código: src/matriz.py, src/app_core.py (predecir_booster), app/requirements.txt, app/prueba_entorno_ligero.py y notebooks/16_dependencias_app.ipynb. Referencia: reports/app_referencia.csv (302 pares: uno de cada 13 de los 3915, con sus entradas y la predicción del modelo en el entorno completo).

## Fuentes consultadas el 30/11/2026
- Streamlit 1.67.0, versión más reciente, publicada el 5 de noviembre de 2026: https://docs.streamlit.io/develop/quick-reference/release-notes
- Community Cloud busca el archivo de dependencias primero en el directorio del archivo de entrada y luego en la raíz del repositorio; el del directorio del entrypoint tiene prioridad; la versión de Python se elige al desplegar y conviene desarrollar con la misma: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
- Community Cloud ejecuta la app desde la raíz del repositorio: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization
- pandas, numpy, xgboost y scipy se fijan en las versiones con las que se construyó el modelo (salen de requirements-lock.txt), no en las últimas: decisión de reproducibilidad.

## app/requirements.txt
streamlit==1.67.0, pandas==3.1.1, numpy==2.5.5, xgboost==3.4.1, scipy==1.18.1. Archivo de 77 bytes en UTF-8. Python 3.13.17 en local; el despliegue en Community Cloud usará Python 3.13.

## Cambios
- src/matriz.py copia COLS_NUM, CATEGORIAS, matriz_modelo y columnas_xgb de src/validacion.py para que la app no importe scikit-learn, lightgbm ni optuna. Duplicación de código declarada; la equivalencia se comprueba con los 3915 pares.
- src/app_core.py importa de src/matriz.py (ya no de validacion) y añade predecir_booster, que predice con xgboost.Booster y no necesita scikit-learn.

## Pruebas
- Matriz nueva contra la de validacion (3915 x 26): mismos nombres, orden y vacíos; diferencia máxima 0.0.
- Matriz de la app contra la de referencia: diferencia máxima 0.0, mismos vacíos.
- Booster contra XGBRegressor con el modelo de la app: diferencia máxima 0.0; predecir_booster igual (0.0).
- Entorno completo: 302 pares, diferencia máxima 0.0 MPa; no se importan lightgbm, optuna, shap, matplotlib ni jupyterlab (scikit-learn sí, porque xgboost lo carga si está instalado).
- Entorno limpio (venv-app-prueba, fuera del repositorio, solo las 5 dependencias fijadas): se instalaron 36 paquetes sin conflictos con Python 3.13.17; 302 pares, diferencia máxima 0.0 MPa; scikit-learn no está instalado ni se importa.

## Expectativas escritas antes de ver los resultados
1. src/matriz.py igual que validacion: se cumple (0.0).
2. Matriz de la app igual a la de referencia: se cumple (0.0).
3. Booster igual a XGBRegressor (menos de 1e-5): se cumple (0.0).
4. Sin lightgbm, optuna, shap, matplotlib ni jupyterlab en el entorno completo: se cumple.
5. Entorno limpio sin conflictos y diferencia menor que 1e-5: se cumple. La primera corrida dio 7.5e-6 porque las predicciones de referencia se habían guardado en CSV con la precisión de float32; al guardarlas como float64 la diferencia fue exactamente 0.0 (explicación comprobada con esa prueba).

## Límites
- Las pruebas se hicieron en Windows; Community Cloud corre sobre Linux y las ruedas instaladas allí pueden diferir. No se ha probado todavía el despliegue.