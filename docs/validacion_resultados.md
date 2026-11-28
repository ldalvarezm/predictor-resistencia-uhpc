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

## Sensibilidad (esquema por estudio, 5 semillas por 5 pliegues, RF con hiperparámetros fijos)

Fecha: 28/11/2026. Resultados: reports/sensibilidad_inicial.csv. Tres configuraciones: RF completo, RF sin las variables de probeta (decisión 5) y RF entrenado sin los estudios marcados por masa (decisión 10). La validación nunca se modifica.

| Configuración | Todas | 28 días | Estudios marcados | Estudios no marcados |
|---|---|---|---|---|
| RF completo | 23.82 | 25.85 | 24.33 (R2 -0.18) | 23.71 (R2 0.67) |
| Sin probeta | 24.32 | 26.36 | 22.83 (R2 -0.03) | 24.47 (R2 0.65) |
| Sin estudios marcados en entrenamiento | 24.19 | 26.59 | 23.78 (R2 -0.10) | 24.18 (R2 0.65) |

RMSE en MPa. Las cifras de estudios marcados salen de 21 evaluaciones (en 4 el pliegue tenía menos de 5 pares de estudios marcados).

Diferencia pareada respecto del RF completo (misma semilla y pliegue; positivo = peor):
| Configuración | Subconjunto | Diferencia media (desv.) | Evaluaciones peores |
|---|---|---|---|
| Sin probeta | todas | +0.49 (0.89) | 18 de 25 |
| Sin probeta | 28 días | +0.52 (1.27) | 19 de 25 |
| Sin probeta | no marcados | +0.77 (0.88) | 21 de 25 |
| Sin probeta | marcados | -1.50 (2.86) | 6 de 21 |
| Sin marcados | todas | +0.37 (0.72) | 17 de 25 |
| Sin marcados | 28 días | +0.74 (0.81) | 21 de 25 |
| Sin marcados | no marcados | +0.47 (0.76) | 17 de 25 |
| Sin marcados | marcados | -0.54 (1.00) | 6 de 21 |

Variabilidad: el RMSE medio por semilla va de 23.39 a 24.66 (todas; desviación 0.52) y de 25.52 a 26.53 (28 días; desviación 0.40). Entre pliegues (semilla 0) la desviación es 3.35 y 4.01.

## Expectativas escritas antes de ver los resultados
1. Error mayor en los estudios marcados: se cumple en el RMSE (24.33 contra 23.71) y el R2 es negativo.
2. Entrenar sin los marcados mejora menos de 1 MPa o nada: sale ligeramente peor (+0.47 sobre los no marcados).
3. Quitar la probeta empeora poco o nada: empeora +0.49 (todas).
4. Diferencias pareadas menores de 1 MPa y de signo consistente: se cumple en tamaño; el signo es consistente en los no marcados y mixto en los marcados.

## Lectura
- Sobre los estudios marcados el modelo no tiene habilidad (R2 negativo). Por el R2, su dispersión de resistencia es menor (unos 22 MPa de desviación contra unos 41; cálculo aproximado a partir de las medias). Esto no prueba que sus datos estén mal.
- Entrenar sin esos estudios no ayuda: se conservan (decisión 10).
- Quitar la probeta empeora un poco: se conserva como control (decisión 5). No se distingue entre efecto físico del tamaño y correlación con prácticas de laboratorio.
- Las diferencias (0.4 a 0.8 MPa) son menores que la variación entre pliegues (3.4 a 4.0) y del orden de la variación entre semillas (0.4 a 0.5); no se interpretan como efectos firmes.

## Límites
- Las 25 evaluaciones no son independientes (mismos datos en todas las semillas); los conteos de evaluaciones peores no son una prueba de significación.
- Con menos columnas, max_features=0.5 elige un número distinto de variables por división, lo que puede explicar parte de la diferencia sin probeta.
- Son resultados del entrenamiento; la prueba sigue sin tocarse.