# Diagnóstico del error de la prueba (etapa 7, a posteriori)

Fecha: 29/11/2026. Diagnóstico posterior a ver la prueba: no cambia el modelo ni la cifra de docs/prueba_resultados.md. Código: notebooks/10_diagnostico_prueba.ipynb (lee solo reports/prueba_predicciones.csv). Figura: reports/figures/prueba_01_observado_vs_predicho.png.
Convención: error = predicho menos observado (negativo = el modelo subestima).

## Resultados
- El 60.3 % del error cuadrático es el sesgo medio de cada estudio. Sin ese sesgo el RMSE sería 15.96 MPa en lugar de 25.34. Es un diagnóstico (usa las resistencias de la prueba), no una cifra alcanzable.
- Sesgo por estudio (MPa): Ref-85, -43.2 (64 pares, resistencia media 173.2, predicción media 130.1); Ref-48, -30.8 (72 pares, 188.1 y 157.3); Ref-19, -17.0 (76 pares). Ref-85 explica el 39.4 % del componente de sesgo y Ref-48 el 22.5 %; juntos, el 37 % del error cuadrático total.
- No es solo subestimación: 18 de 33 estudios tienen sesgo negativo y los de resistencia baja se sobreestiman: Ref-55 (+31.1), Ref-161 (+53.8, 6 pares), Ref-129 (+49.8, 4 pares) y Ref-81 (+23.6).
- - Dentro de cada estudio, a 28 días, el orden de las mezclas se predice bien: Spearman mediano 0.71, positivo en 24 de 26 estudios con correlación definida (27 estudios con 5 o más mezclas). Ref-85, 0.82; Ref-48, 0.52; Ref-134, -0.27; Ref-19, 0.15. En Ref-78 (5 mezclas) el modelo da la misma predicción a todas y la correlación no está definida; es una inferencia, porque el filtro exigía variación en la resistencia observada y no se verificó la causa.
- Calibración, observado contra predicho: todas las edades, 2.4 + 1.03 x predicho; 28 días, 29.2 + 0.87 x predicho. Rango predicho 56 a 211 MPa; observado 32 a 234 MPa.
- En la figura, Ref-85 y Ref-48 se predicen entre unos 110 y 175 MPa, dentro del rango de predicciones; sus observaciones suben más rápido que las predicciones (lectura visual, no medida).

## Expectativas escritas antes de ver los resultados
1. Más del 40 % del error cuadrático es sesgo por estudio: se cumple (60.3 %).
2. Ref-85 y Ref-48 tienen sesgo negativo: se cumple.
3. Spearman mediano dentro del estudio, a 28 días, mayor que 0.3: se cumple (0.71).
4. Pendiente de observado sobre predicho entre 0.6 y 0.95: a medias (0.87 a 28 días; 1.03 en todas las edades). La expectativa no precisaba el subconjunto.
5. Correlación negativa entre resistencia media del estudio y su sesgo: sale -0.59, pero es casi trivial (el sesgo es predicción media menos resistencia media) y no es evidencia.

## Hipótesis corregida
Antes de este diagnóstico se planteó que el modelo subestimaba las resistencias altas porque los árboles no extrapolan. La evidencia no la sostiene como causa principal: Ref-85 y Ref-48 se predicen en el centro del rango; el 60 % del error es un desplazamiento por estudio; y dentro de Ref-85 el orden se predice bien. Lo consistente con los datos: el modelo acierta el orden relativo, falla el nivel absoluto de cada estudio y comprime la escala. Posible causa, sin comprobar: información de estudio que el modelo no ve (clase de resistencia del cemento, método de ensayo, detalles de curado).

## Implicación para el uso
- El modelo es útil para comparar mezclas entre sí dentro de un mismo conjunto de materiales; el valor absoluto para un estudio nuevo tiene un error típico de 25 a 30 MPa, en gran parte un desplazamiento de estudio.

## Límites
- Diagnóstico a posteriori con 33 estudios; no separa con certeza la causa del desplazamiento.
- Los estudios con 4 a 6 pares (Ref-161, Ref-129) tienen sesgos poco fiables.
- La corrección de sesgo no es aplicable tal cual: necesitaría ensayos propios de cada estudio.