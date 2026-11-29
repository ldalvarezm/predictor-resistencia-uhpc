# Resultados de SHAP del modelo final (etapa 8, paso 1)

Fecha: 29/11/2026. Solo el entrenamiento (3132 pares, 133 estudios). Modelo: models/xgb_final.json. Código: notebooks/11_shap.ipynb. Figura: reports/figures/shap_01_resumen.png.
Los valores SHAP de árbol salen de pred_contribs de XGBoost, en MPa. Aditividad comprobada: la diferencia máxima entre (valor base + suma de contribuciones) y la predicción es 0.0002 MPa; el valor base es 133.1 (igual a la predicción media).
SHAP describe lo que el modelo aprendió (asociaciones): no es causalidad, no mide generalización y las variables correlacionadas se reparten el crédito.

## Importancia por grupo (media del valor absoluto, MPa; % sobre el total de grupos, 55.0 MPa)
| Grupo | MPa | % |
|---|---|---|
| Edad | 16.72 | 30.4 |
| Curado (familia, temperatura, humedad, presión) | 11.68 | 21.2 |
| Fibra | 9.60 | 17.5 |
| Probeta (control) | 3.66 | 6.7 |
| Otras adiciones y finos | 3.62 | 6.6 |
| Agua/ligante | 3.40 | 6.2 |
| Humo de sílice | 3.16 | 5.8 |
| Aditivo | 1.70 | 3.1 |
| Arena | 1.46 | 2.7 |
Los grupos suman las contribuciones antes de tomar el valor absoluto, por eso su total (55.0) es menor que el de las 26 variables por separado (61.4).

## Variables individuales (% del total de variables)
edad_d 27.2; curado_T_C 9.8; fibra_lig 8.8; a_l 5.5; curado_familia_ambiente 5.2; f_humo_silice 5.2; probeta_h_mm 4.3; fibra_aspecto 3.3; f_ceniza 3.3; sp_pct_ligante 2.8. Las diez primeras suman el 75.3 %.

## Signo de cada efecto (Spearman entre el valor de la variable y su SHAP)
a_l -0.92; edad_d +0.92; fibra_lig +0.91; f_humo_silice +0.62; curado_T_C +0.51; arena_lig +0.22; f_escoria -0.31; f_ceniza -0.48; sp_pct_ligante -0.67; probeta_a_mm -0.83.

## Expectativas escritas antes de ver los resultados
1. Edad y a/l entre las 5 primeras variables, con la edad primera: se cumple (edad 1.ª, a/l 4.ª).
2. El curado entre los 3 primeros grupos: se cumple (2.º, 21.2 %).
3. La probeta entre el 3 % y el 15 %: se cumple (6.7 %).
4. Signos esperados (a/l negativo, edad, temperatura de curado y fibra positivos): se cumple.
5. Fibra y humo de sílice pesan menos que edad, a/l y curado: no se cumple del todo. La fibra (17.5 %) pesa casi tres veces más que a/l (6.2 %); el humo de sílice (5.8 %) queda por debajo de a/l (6.2 %) por muy poco.

## Lectura provisional (sin comprobar)
- La edad domina: con ella como variable, el modelo es sobre todo una curva de edad. Para comparar mezclas a 28 días la importancia relativa será distinta (pendiente: SHAP restringido a 28 días).
- a/l pesa poco pese a ser la variable clásica. Coincide con la exploración (Spearman -0.16 y columnas verticales en el gráfico). Explicación posible, sin probar: rango estrecho y confusión con curado y fibra.
- Los signos de edad, a/l, curado, fibra y humo de sílice son coherentes con la física.
- A vigilar: sp_pct_ligante tiene signo negativo (-0.67), que no es un efecto físico esperable de forma directa. Posibles explicaciones sin probar: confusión con el estudio o con la fluidez de la mezcla, o que sea masa de producto y no de sólidos. Es una asociación, no un efecto causal.
- La probeta (probeta_a_mm -0.83; probeta_h_mm 7.ª variable individual) es compatible con un efecto de tamaño o con una etiqueta de estudio; no se distinguen (solo un estudio compara dos tamaños). Se mantiene como control, sin interpretación física.
- f_ceniza y f_escoria con signo negativo: más sustitución, menos resistencia en el entrenamiento. Plausible, sin comprobar.

## Límites
- SHAP con datos de entrenamiento puede reflejar atajos propios de cada estudio.
- La prueba ya se abrió y se usó: cualquier cambio del modelo motivado por estos resultados sería a posteriori y no alteraría las cifras reportadas.

## Pendiente
- Barridos de una variable: edad (comparar con las razones por edad de la exploración, ambiente 0.47, 0.66, 0.80, 0.90, 1.09 y 1.11 a 1, 3, 7, 14, 56 y 90 días respecto de 28 días; térmico 0.92 a 7 días), agua/ligante, fibra y curado.
- SHAP restringido a 28 días.
- Revisar el signo de sp_pct_ligante.