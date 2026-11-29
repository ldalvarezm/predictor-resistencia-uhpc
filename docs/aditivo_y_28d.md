# SHAP a 28 días y el signo del aditivo (etapa 8, paso 3)

Fecha: 30/11/2026. Solo el entrenamiento (3132 pares; 1653 a 28 días). Modelo: models/xgb_final.json. Código: notebooks/13_aditivo_y_28d.ipynb. No cambia el modelo ni las cifras de la prueba.
Importancia por grupo: media del valor absoluto de la contribución SHAP del grupo, centrada en la media del subconjunto (por eso los valores de todas las edades difieren ligeramente de docs/shap_resultados.md; esta tabla los sustituye).

## SHAP por grupo
| Grupo | MPa a 28 d | % a 28 d | % todas las edades |
|---|---|---|---|
| Curado | 14.12 | 31.6 | 20.9 |
| Fibra | 10.19 | 22.8 | 17.5 |
| Agua/ligante | 4.06 | 9.1 | 6.2 |
| Probeta (control) | 4.06 | 9.1 | 6.7 |
| Otras adiciones y finos | 3.93 | 8.8 | 6.6 |
| Humo de sílice | 3.58 | 8.0 | 5.8 |
| Aditivo | 1.81 | 4.0 | 3.1 |
| Edad | 1.47 | 3.3 | 30.5 |
| Arena | 1.47 | 3.3 | 2.7 |
- Curado y fibra suman el 54 % a 28 días. La probeta (control) pesa lo mismo que agua/ligante: compatible con que actúe como etiqueta del estudio.
- La edad a 28 días no queda en cero (1.47 MPa): su contribución depende de otras variables.

## Aditivo (sp_pct_ligante)
- Barrido a 28 días (percentiles 2.5 a 97.5 del entrenamiento, de 0.64 a 6.61 % del ligante): 156.6, 151.1, 148.4, 150.8, 148.9, 148.2, 148.1, 147.6, 145.4, 145.8 MPa. Cambio total -10.8 MPa; el 77.8 % de los pasos baja; tres cuartas partes de la caída están entre 0.64 y 1.96.
- Datos crudos a 28 días (1645 pares, 131 estudios): aditivo contra resistencia, Spearman global +0.07, mediana dentro del estudio -0.04 (negativa en 30 de 56). Aditivo contra a/l: global +0.04, mediana dentro del estudio +0.51 (negativa en 19 de 47). a/l contra resistencia: global -0.16, mediana dentro del estudio -0.20 (negativa en 37 de 50).

## Expectativas escritas antes de ver los resultados
1. A 28 días, curado, fibra y a/l entre los cuatro primeros grupos y la edad por debajo del 5 %: se cumple (a/l empata con probeta en el tercer lugar; edad 3.3 %).
2. El barrido del aditivo baja: se cumple (-10.8 MPa).
3. En los datos crudos, correlación global del aditivo con la resistencia menor que -0.1: no se cumple (+0.07).
4. Dentro del estudio, aditivo y a/l con mediana menor que -0.2: no se cumple (+0.51, signo contrario).

## Lectura
- El efecto negativo del aditivo es un efecto parcial aprendido por el modelo; no aparece en los datos crudos (global +0.07, dentro del estudio casi 0). No se interpreta como efecto físico.
- Hipótesis 1 (sin comprobar): sp_pct_ligante y a_l comparten el denominador (ligante); si el ligante cambia dentro de un estudio con agua y aditivo parecidos, las dos razones se correlacionan por construcción.
- Hipótesis 2 (sin comprobar): el aditivo es masa de producto y un producto líquido suele aportar agua que no figura en la columna de agua; más aditivo implicaría un a/l efectivo mayor. El dataset no informa el contenido de sólidos.
- Decisión: el modelo no se modifica. En la app y en el README el aditivo no se presentará como "más aditivo baja la resistencia"; se presenta como variable que el modelo usa, con su advertencia.

## Pendiente
- Comprobar la hipótesis 1 (correlaciones dentro del estudio con el ligante y con las masas) y la hipótesis 2 (regresión con efectos fijos por estudio, con una fracción de agua del aditivo supuesta).