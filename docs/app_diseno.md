# Diseño de la app (etapa 9)

Fecha: 30/11/2026. Confirmado por el usuario antes de escribir la app.

## Decisiones
1. Modelo de la app: mismos hiperparámetros que models/xgb_final.json, sin nuevo ajuste, reentrenado con entrenamiento y prueba juntos (3915 pares); se guarda aparte (models/xgb_app.json). Ese modelo no tiene evaluación externa: las cifras mostradas siguen siendo las de la prueba del modelo xgb_final (RMSE 25.34 MPa y R2 0.57 para todas las edades; 29.86 MPa y 0.21 a 28 días; ver docs/prueba_resultados.md).
2. Entradas, en kg/m3: cemento, humo de sílice, ceniza, escoria, otras puzolanas (metacaolín, cascarilla de arroz, vidrio, nanosílice), finos inertes (cuarzo, caliza, relleno y nano no cementantes), arena, agua y aditivo. Fibra: tipo (sin fibra, acero, sintética, vidrio, carbono), cantidad, largo y diámetro; resistencia de la fibra opcional. Curado: familia, temperatura, humedad y presión (opcionales cuando se desconocen). Edad y probeta (forma y dimensiones).
3. Un solo código de cálculo: src/app_core.py arma las 26 columnas llamando a la misma agregar_variables y a la misma matriz de modelo del entrenamiento. Se demuestra con los 3915 pares reales: la matriz y las predicciones deben coincidir.
4. Advertencias de rango: a/l fuera de los percentiles 2.5 y 97.5; a/l mayor que 0.30; fibra/ligante mayor que 0.237 (donde el modelo satura); masa total fuera de 2000-2800 kg/m3 (señal de unidades equivocadas); combinaciones de curado y edad con pocos datos (se calculan con los datos: pares y estudios por combinación).
5. Incertidumbre: sin intervalo por predicción (no está validado). Se muestra el error típico medido en la prueba (unos 25 MPa para un estudio nuevo, intervalo al 95 % de 18 a 32) y se indica que sirve para comparar alternativas entre sí, no para dar un valor absoluto. Un intervalo calibrado por mezcla queda para una segunda versión.
6. Aditivo: se pide como dato y se avisa de que el modelo no lo trata como efecto causal (docs/aditivo_y_28d.md).

## Precisiones
- Los rangos de advertencia se calculan con los pares con los que se entrenó el modelo de la app (entrenamiento y prueba), no solo con el entrenamiento.
- La app no pide ni guarda datos personales y el repositorio no contiene claves ni tokens.