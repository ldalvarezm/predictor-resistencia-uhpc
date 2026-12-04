# Predictor de resistencia a compresión de UHPC/UHPFRC

[English version](README.en.md)

Modelo de aprendizaje automático que estima la resistencia a compresión (MPa) del concreto de ultra alto desempeño a partir de la dosificación, el curado, la edad y la probeta de ensayo. Incluye validación por estudio, interpretación con SHAP y una app de Streamlit. Es el segundo proyecto de una serie de ciencia de datos aplicada a la ingeniería civil; el primero, sobre concreto convencional, está en [predictor-resistencia-concreto](https://github.com/ldalvarezm/predictor-resistencia-concreto) y su app en <https://predictor-concreto.streamlit.app/>.

## App en línea

<https://predictor-uhpc.streamlit.app/>

![App de Streamlit con los valores iniciales](reports/figures/app_01_valores_iniciales.png)

Herramienta de apoyo para comparar alternativas de dosificación: avisa cuando una entrada cae fuera de lo que el modelo vio y no sustituye ensayos de laboratorio.

## Resultado en una frase

Para una mezcla de un estudio que el modelo no vio, el error típico es de unos 25 MPa (RMSE 25.3 MPa; R² de 0.57 con todas las edades y de 0.21 a 28 días). Sirve para **comparar alternativas entre sí** (dentro de cada estudio ordena bien las mezclas), no para dar un valor absoluto.

## Por qué la validación importa tanto

Las filas de este tipo de datos no son independientes: la misma dosificación aparece con varios curados y edades, y las mezclas de un mismo artículo comparten materiales y método de ensayo. Con el Random Forest, sobre el conjunto de entrenamiento (5 pliegues y 5 semillas):

| Esquema de validación | RMSE (MPa) | R² |
|---|---|---|
| Aleatoria (por filas) | 12.20 | 0.91 |
| Por mezcla (dosificación exacta) | 13.70 | 0.89 |
| **Por estudio** | **23.82** | **0.66** |

La validación aleatoria da la mitad del error que se obtiene al predecir un estudio nuevo. Casi toda la brecha aparece al pasar de mezcla a estudio. Por eso todas las decisiones del proyecto se tomaron con validación por estudio.

## Resultados en la prueba reservada

Se separaron 34 de los 168 estudios (semilla 2026, antes de explorar o ajustar nada) y se evaluaron **una sola vez**, con el modelo ya fijado y versionado. Entre corchetes, el intervalo al 95 % por remuestreo de estudios.

| | XGBoost | Línea base física |
|---|---|---|
| RMSE, todas las edades | 25.34 MPa [18.02, 31.83] | 30.11 [23.06, 36.93] |
| R², todas las edades | 0.57 [0.34, 0.73] | 0.39 [0.08, 0.57] |
| RMSE, 28 días | 29.86 MPa [17.69, 36.89] | 34.74 [22.90, 42.39] |
| R², 28 días | 0.21 [-0.25, 0.54] | -0.07 [-0.68, 0.32] |

El modelo reduce el RMSE de la línea base (una regresión con agua/ligante, edad y curado) en 4.78 MPa [2.59, 7.10]. A 28 días el intervalo del R² incluye valores negativos: no se puede descartar que explique muy poco de la variación entre estudios.

![Observado contra predicho en la prueba reservada](reports/figures/prueba_01_observado_vs_predicho.png)

**Dónde está el error.** El 60 % del error cuadrático es un desplazamiento propio de cada estudio (el modelo acierta el orden de las mezclas, pero no el nivel de cada estudio), y dos estudios (17 % de los pares) aportan el 52 % del error. Dentro de cada estudio, a 28 días, la correlación de Spearman entre lo observado y lo predicho tiene mediana 0.71 y es positiva en 24 de 26 estudios.

## Qué aprendió el modelo

- **Importancia (SHAP).** A 28 días pesan sobre todo el curado (32 %) y las fibras (23 %). Con todas las edades, la edad domina (30 %).
- **Curvas de una variable (coherentes con la física).** Subir el agua/ligante baja la resistencia (unos 14 MPa por cada +0.1); el curado térmico suma unos 32 MPa y el de autoclave unos 61 MPa frente al curado ambiente; la fibra de acero suma unos 26 MPa hasta 0.15 de fibra/ligante y luego se satura.
- **Una lectura que no se sostuvo.** Se pensó que el error venía de que los árboles no extrapolan. Los datos no lo respaldan como causa principal, y se corrigió por escrito (`docs/diagnostico_prueba.md`).

![Contribuciones SHAP](reports/figures/shap_01_resumen.png)

## Limitaciones

- **Error de unos 25 MPa** para un estudio nuevo (unos 30 a 28 días). La mayor parte es un desplazamiento de estudio que el modelo no puede conocer.
- **Pocos datos fuera de 28 días para el curado térmico y el de autoclave** (de 0 a 10 estudios por edad). Sus predicciones a otras edades son extrapolaciones.
- **El modelo no extrapola:** más fibra de acero que la vista en los datos (fibra/ligante por encima de 0.23) no sube la predicción.
- **El aditivo no está identificado.** El modelo lo usa, pero en los datos no se puede separar su efecto del de otras variables. No debe leerse como "más aditivo, menos resistencia".
- **La probeta (forma y tamaño) se usa como control.** Casi ningún estudio compara dos tamaños, así que no se estima un efecto de tamaño.
- **Fibras de vidrio y de carbono:** solo 6 y 2 mezclas, de un único estudio cada una.
- **Datos heterogéneos.** Los estudios reportan las cantidades con criterios distintos; se asumió kg/m³ y se usan sobre todo razones (agua/ligante y fracciones). Las mezclas con masa atípica se marcaron, no se eliminaron.
- **Prueba pequeña:** 33 estudios con resistencia, de ahí los intervalos amplios.
- **El modelo de la app se reentrenó con todos los datos** (entrenamiento y prueba): no tiene evaluación externa. Las cifras de arriba son las de la prueba del modelo anterior, con los mismos hiperparámetros.
- **Son asociaciones aprendidas de la literatura, no relaciones causales.**
- **La app avisa** cuando una entrada cae fuera de lo que el modelo vio (en el 17.8 % de las mezclas de los propios datos salta al menos un aviso).

## Datos

Se usó el conjunto de Malik et al.:

> Malik, U. J., Lee, C. K., Mohotti, D. y Mo, H. (2025). *Global Dataset of UHPC Mix Designs with Supplementary Cementitious Materials, Nano Additives, and Sustainable Fillers*. Mendeley Data, v2. DOI [10.17632/czb7ww5pkz.2](https://doi.org/10.17632/czb7ww5pkz.2). Licencia CC BY 4.0.

Reúne 2188 mezclas de 168 publicaciones de 27 países; 166 de esas publicaciones aportan resistencia a compresión (3915 pares mezcla-edad). Los archivos originales están en `data/raw/` sin modificar, con sus huellas en `docs/hashes_raw.txt`.

Se descargaron y compararon otros dos conjuntos, y se descartaron (`docs/comparacion_datasets.md`):
- **Mahjoubi y Bao** (Stevens): el 41 % de sus resistencias tiene tres o más decimales (indicio de valores generados por un modelo), sus variables no tienen nombre y no trae estudio ni edad.
- **Kashem et al.**: no trae estudio y el 37 % de sus filas coincide con filas del conjunto principal.

Según la página de Mendeley Data de cada uno, los tres tienen licencia CC BY 4.0 (`docs/licencias.md`).

## Método en resumen

1. **Auditoría de los datos** antes de usarlos: estructura, estudios, duplicados, unidades y masa total por m³.
2. **Limpieza sin imputar:** los vacíos se dejan vacíos y las filas dudosas se marcan en lugar de borrarse.
3. **Partición por estudios**, fijada antes de explorar, y prueba usada una sola vez.
4. **Variables como razones** (agua/ligante, fracciones de adiciones, fibra/ligante).
5. **Validación en tres esquemas** (aleatoria, por mezcla y por estudio), con 5 semillas y 5 pliegues.
6. **Comparación contra una línea base física** y entre tres algoritmos (Random Forest, XGBoost y LightGBM): por estudio dan lo mismo (RMSE de 23.8 a 23.9 MPa).
7. **Ajuste con Optuna y validación anidada por estudio.**
8. **Prueba reservada, diagnóstico del error, SHAP y barridos de una variable.**
9. **App con las mismas funciones de cálculo que el entrenamiento**, probada con los 3915 pares reales.

Cada paso tiene su documento en `docs/` con las expectativas escritas **antes** de ver los resultados y si se cumplieron o no.

## Estructura del repositorio

```
app/            app de Streamlit, sus pruebas y el requirements.txt ligero
data/raw/       archivos originales de los tres conjuntos de datos
data/processed/ partición por estudios (split_estudios.csv)
docs/           un documento por etapa: decisiones, resultados y límites
models/         modelo final, modelo de la app, línea base y metadatos
notebooks/      análisis en orden (01 a 16)
reports/        resultados en CSV y figuras
src/            código: carga, limpieza, variables, validación y app
```

## Cómo ejecutar la app

Para ejecutarla en tu equipo (hay una versión en línea más arriba) hace falta Python 3.13. En PowerShell:

```powershell
git clone https://github.com/ldalvarezm/predictor-resistencia-uhpc.git
cd predictor-resistencia-uhpc
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

Para comprobar la app sin abrir el navegador: `python app/prueba_app.py`.

## Reproducir el análisis

```powershell
pip install -r requirements-lock.txt
```

El registro de versiones corresponde a Windows con Python 3.13.17. Los cuadernos de `notebooks/` se ejecutan en orden. **No vuelvas a ejecutar** las celdas de ajuste y guardado del cuaderno 08 ni las de entrenamiento del 14: regenerarían los modelos y cambiarían sus huellas (`docs/hashes_modelo_final.txt` y `docs/hashes_modelo_app.txt`). Tampoco se debe volver a sortear la partición.

## Licencia

El código se publica con licencia MIT (`LICENSE`). Los datos tienen su propia licencia (CC BY 4.0) y deben citarse como se indica arriba.

## Autor

Luis Daniel Alvarez Medina, ingeniero civil. GitHub: [@ldalvarezm](https://github.com/ldalvarezm). LinkedIn: [luis-daniel-alvarez-medina](https://www.linkedin.com/in/luis-daniel-alvarez-medina-10a0ab2a2/).

