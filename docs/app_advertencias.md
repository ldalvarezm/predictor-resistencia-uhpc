# Advertencias de rango de la app (etapa 9, paso 2)

Fecha: 30/11/2026. Código: src/app_core.py (calcular_rangos, advertencias) y notebooks/15_advertencias.ipynb. Rangos guardados en models/app_rangos.json, calculados con los 3915 pares (166 estudios) del modelo de la app.

## Rangos
- Agua/ligante: percentiles 2.5 y 97.5 en 0.11 y 0.30. Fibra de acero/ligante: percentil 95 en 0.233 (0.237 solo con el entrenamiento; la diferencia viene de añadir los pares de la prueba). Edad de 1 a 90 días.
- Temperatura de curado: ambiente 20 a 30 °C; térmico 65 a 200 °C; autoclave 85 a 210 °C.
- Estudios por curado y edad (días 1, 3, 7, 14, 21, 28, 56, 90): ambiente 14, 38, 77, 15, 0, 138, 21, 34; térmico 0, 1, 10, 4, 2, 56, 3, 4; autoclave 1, 2, 2, 0, 0, 10, 0, 0.
- Fuera de los 28 días, el curado térmico y el de autoclave se apoyan en muy pocos estudios.

## Reglas (convenciones propias; no salen del dataset)
- a_l_alto: agua/ligante mayor que 0.30; a_l_fuera: fuera del rango entre los percentiles 2.5 y 97.5 (si se cumplen las dos, solo sale la primera).
- fibra_alta: fibra de acero/ligante por encima de su percentil 95.
- masa: masa total fuera de 2000 a 2800 kg/m3 (puede indicar unidades equivocadas o una mezcla atípica).
- edad_fuera y edad_invalida; temperatura_fuera: temperatura fuera del rango observado en su familia de curado.
- curado_edad_pocos (regla corregida): se toman las edades con datos de esa familia. Si la edad cae fuera de su rango, se avisa de extrapolación. Si cae dentro, se miran las dos edades con datos que la rodean y se avisa si la más débil tiene menos de 5 estudios.

## Corrección de una regla propia
La regla original de curado y edad usaba la edad de referencia más cercana. Para 21 días en curado ambiente (0 estudios a 21 días, pero 15 a 14 días y 138 a 28), avisaba de extrapolación cuando el modelo interpola. Se corrigió al ver ese caso, antes de escribir la app. No usa predicciones ni la prueba, y no cambia ninguna cifra medida: todas las edades de los datos reales son edades con datos.

## Resultados con los 3915 pares reales
- Masa total de la app contra la del entrenamiento: diferencia máxima 4.5e-13, sin vacíos.
- Porcentaje de pares con cada advertencia: a_l_alto 3.0; a_l_fuera 2.4; fibra_alta 3.0; masa 9.0; edad_fuera, temperatura_fuera y edad_invalida 0; curado_edad_pocos 2.7. El 17.8 % de los pares tiene alguna.
- Mezcla inventada normal: 0 advertencias. Mezcla extrema (a/l 0.50, fibra/ligante 0.50, masa 3020 kg/m3, 120 días, autoclave): las cinco previstas (a_l_alto, fibra_alta, masa, edad_fuera y curado_edad_pocos).

## Regla corregida de curado y edad: aviso según la edad (mezcla de demostración)
| Edad (días) | Ambiente | Térmico | Autoclave |
|---|---|---|---|
| 1 | no | sí | sí |
| 3 | no | sí | sí |
| 10 | no | sí | sí |
| 21 | no | sí | sí |
| 28 | no | no | no |
| 40 | no | sí | sí |
| 90 | no | sí | sí |

## Expectativas escritas antes de ver los resultados
1. Masa de la app igual a la del entrenamiento: se cumple.
2. a_l_alto más a_l_fuera entre el 4 y el 6 %, y a_l_alto sola entre el 1 y el 5 %: se cumple (5.4 y 3.0 %).
3. fibra_alta entre el 1.5 y el 4.5 %: se cumple (3.0 %).
4. masa entre el 5 y el 12 %: se cumple (9.0 %).
5. edad_fuera, temperatura_fuera y edad_invalida en 0 %: se cumple.
6. curado_edad_pocos por debajo del 5 %: se cumple (2.7 %).
7. Mezcla normal sin avisos y mezcla extrema con exactamente cinco: se cumple.
8. Con la regla corregida, las celdas 3 y 4 dan los mismos resultados, ambiente no avisa a ninguna de las siete edades y térmico y autoclave avisan a todas menos a 28 días: se cumple.

## Límites
- Las advertencias describen la cobertura de los datos; no garantizan que una predicción sin avisos sea precisa (el error típico de un estudio nuevo es de unos 25 MPa).
- El 17.8 % de los pares de los propios datos dispara alguna advertencia.
- Los umbrales son convenciones propias.