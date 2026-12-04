# Despliegue de la app (etapa 10)

Fecha: 03/12/2026. La app se desplegó el 02/12/2026 (fecha de las primeras capturas). Repositorio: https://github.com/ldalvarezm/predictor-resistencia-uhpc. App: https://predictor-uhpc.streamlit.app/.

## Configuración
- Plataforma: Streamlit Community Cloud. Repositorio ldalvarezm/predictor-resistencia-uhpc, rama main, archivo principal app/streamlit_app.py.
- Subdominio predictor-uhpc (estaba libre).
- Python 3.13, elegido en Advanced settings al desplegar (confirmado por el usuario; no se comprobó en el registro de la app). Según la documentación, la versión de Python no se puede cambiar sin borrar la app y volver a desplegarla.
- Dependencias: app/requirements.txt (streamlit 1.67.0, pandas 3.1.1, numpy 2.5.5, xgboost 3.4.1, scipy 1.18.1). Community Cloud lee primero el archivo del directorio del archivo principal; requirements-lock.txt no se usa. La app no usa secretos.
- Modelo de la app: models/xgb_app.json, sin evaluación externa; las cifras de rendimiento mostradas son las de la prueba del modelo xgb_final.
- Fuentes consultadas el 02/12/2026 (documentación de Streamlit): https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy, https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/upgrade-python y https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies.

## Comprobaciones en la app desplegada (Linux)
Se repitieron a mano tres pruebas automáticas y se compararon con las predicciones locales. La pantalla muestra la predicción redondeada al entero, así que la coincidencia es a ese nivel; la prueba exacta (diferencia 0.0) se hizo en Windows con el entorno ligero (docs/app_dependencias.md).
| Prueba | App desplegada | Valor local |
|---|---|---|
| Valores iniciales | 152 MPa; a/l 0.180; fibra/ligante 0.156; masa 2566; sin advertencias | 151.925 |
| Agua 301 | 135 MPa; una advertencia (a/l 0.301) y nota de poca fiabilidad | 135 |
| Sin fibras | 135 MPa; fibra/ligante 0.000; masa 2410; sin advertencias | 134.670 |
| Mezcla extrema (cemento 600, humo de sílice 0, finos 0, arena 1800, agua 300, aditivo 20, fibra 300 kg/m3, autoclave, 120 días) | 193 MPa; nota de poca fiabilidad; cinco advertencias visibles | 193.178 |
| Referencia y cemento 700 | 154 MPa; diferencia +2 MPa respecto de la referencia (152 MPa) | +2 |

## Comprobaciones en GitHub
40 commits tras la última subida; licencia MIT reconocida; descripción, sitio web y temas configurados; el README se ve con las tres imágenes (app, observado contra predicho y SHAP).

## Expectativas escritas antes de ver los resultados
1. Valores iniciales con 152 MPa, a/l 0.180, fibra/ligante 0.156, masa 2566 y sin advertencias: se cumple.
2. Con agua en 301, advertencia con a/l 0.301 y nota de poca fiabilidad: se cumple.
3. Sin fibras, 135 MPa y fibra/ligante 0.000: se cumple.
4. Mezcla extrema con 193 MPa y cinco advertencias: se cumple en lo visible (la captura termina tras la quinta).
5. Referencia y cemento 700 con +2 MPa: se cumple.
6. Instalación de las dependencias sin errores en Linux: la app arranca y funciona; no se revisó el registro.

## Límites
- La comparación con los valores locales es al entero.
- No se verificó que la mezcla extrema muestre exactamente cinco advertencias (la captura no llega al final).
- No se probó la disponibilidad de la app tras un periodo de inactividad.