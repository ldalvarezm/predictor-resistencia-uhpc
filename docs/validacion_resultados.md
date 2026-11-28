# Primeros resultados de validación (etapa 6)

Fecha: 28/11/2026. Solo conjunto de entrenamiento (3132 pares mezcla-edad, 133 estudios). Prueba reservada sin tocar.
Código: src/validacion.py, notebooks/07_validacion.ipynb. Resultados: reports/validacion_inicial.csv.
Protocolo fijado antes de ver resultados (docs/protocolo_validacion.md). Random Forest con hiperparámetros fijos (300 árboles, hojas de al menos 2, máx. variables 0.5), sin ajuste.
Variables del RF: razones y fracciones, edad, curado, fibra (grupo, resistencia, aspecto), probeta (control). No entran cantidades absolutas, norma, país, año ni marcas.

## Expectativas escritas antes de ver los resultados
1. El RMSE crece de aleatoria a mezcla y a estudio: se cumple.
2. El RF gana a la línea base en los tres esquemas, con poca ventaja por estudio: se cumple.
3. La brecha aleatoria-estudio es mucho mayor que la del proyecto 1 (alrededor de 1 MPa): se cumple (11.6 MPa), pero casi toda aparece al pasar de mezcla a estudio.

## Resultados (media y desviación de 25 evaluaciones: 5 pliegues por 5 semillas)
| Esquema | Subconjunto | RMSE RF | R2 RF | RMSE base | R2 base |
|---|---|---|---|---|---|
| Aleatoria | todas | 12.20 (0.66) | 0.91 | 27.94 | 0.55 |
| Por mezcla | todas | 13.70 (1.18) | 0.89 | 27.97 | 0.54 |
| Por estudio | todas | 23.82 (3.01) | 0.66 (0.08) | 28.69 | 0.51 |
| Aleatoria | 28 días | 14.21 (0.89) | 0.85 | 30.76 | 0.30 |
| Por mezcla | 28 días | 15.31 (1.29) | 0.82 | 30.78 | 0.30 |
| Por estudio | 28 días | 25.85 (3.97) | 0.50 (0.12) | 31.28 | 0.26 |

- Reducción del RMSE del RF frente a la línea base: 56 % (aleatoria), 51 % (mezcla), 17 % (estudio).
- Por estudio, semilla 0, RMSE por pliegue: RF 23.3, 29.7, 21.1, 23.4, 22.0; base 26.8, 35.6, 25.3, 27.9, 27.0. R2 RF: 0.52, 0.65, 0.60, 0.73, 0.71. El RF gana en los cinco pliegues.
- Con el RF, quitar los pares cuya dosificación exacta aparece en el entrenamiento (unos 32 de 626 por pliegue) cambia el RMSE por estudio de 23.82 a 23.64.

## Lectura
- La cifra para un estudio nuevo es de unos 24 MPa de RMSE (21 a 30 según el pliegue), no los 12 de la validación aleatoria. Es la que irá al README.
- Para 28 días el R2 por estudio es 0.50: el modelo explica la mitad de la varianza. El R2 de todas las edades está inflado por la propia edad.
- La línea base es débil (R2 de 0.26 a 0.30 a 28 días); ganarle no es exigente.
- La línea base casi no cambia entre esquemas; la brecha del RF viene de que aprende patrones propios de cada estudio.
- Hipótesis sin probar: agrupar por dosificación exacta ayuda poco porque, dentro de un estudio, mezclas casi iguales quedan en grupos distintos.

## Límites
- Las desviaciones mezclan variación entre pliegues y entre semillas; las 25 evaluaciones no son independientes y no son intervalos de confianza.
- Los pliegues por estudio son desiguales (resistencia media de 116 a 146 MPa; el pliegue 3 contiene la mayoría de los pares de autoclave).
- No se ha medido todavía el efecto de los estudios marcados ni de las variables de probeta.
- Los resultados son del entrenamiento; la prueba reservada se usará una sola vez, al final.