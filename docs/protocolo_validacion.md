# Protocolo de validación (etapa 6)

Fecha: 28/11/2026. Fijado antes de ajustar ningún modelo. Código: src/validacion.py y notebooks/07_validacion.ipynb.

## Protocolo
1. Objetivo: resistencia a cualquier edad, con la edad como variable. Métricas para todas las edades y aparte para 28 días (53 % de los pares).
2. Unidad: una fila por mezcla y edad (3132 pares en el entrenamiento, 1673 mezclas, 133 estudios).
3. Esquemas con 5 pliegues: aleatoria (por filas), por mezcla (dosificación exacta) y por estudio.
4. Dosificación exacta: misma cantidad (redondeada a 0.1) de cada material, agua, aditivo y fibra, con largo y diámetro de fibra. No incluye curado, edad ni probeta. Mezclas casi idénticas con redondeos distintos quedan en grupos distintos.
5. Repeticiones: 5 semillas por esquema. Se reporta media y desviación, no el mejor número. Se reporta también cada pliegue.
6. Línea base física: ln(fc) = b0 + b1 x (a/l) + b2 x ln(edad) + b3 x térmico + b4 x autoclave, ajustada solo con el entrenamiento de cada pliegue. Las 8 mezclas sin familia de curado entran como ambiente (supuesto declarado).
7. Métricas: RMSE (principal), R2 y MAE.
8. Hiperparámetros: primero fijos y razonables. El ajuste fino se hará después, solo con el entrenamiento y validación por estudio.
9. La prueba reservada no se toca hasta el final, con el modelo ya fijado.
10. Sensibilidad: el efecto de los estudios marcados se mide dentro de la validación por estudio y no se usa para elegir el modelo.

## Fuga de información medida (entrenamiento, 5 pliegues, semilla 0)
| Esquema | Validación con su mezcla en el entrenamiento | Validación con su estudio en el entrenamiento |
|---|---|---|
| Aleatoria | 83.2 % | 99.7 % |
| Por mezcla | 0.0 % | 99.3 % |
| Por estudio | 6.0 % | 0.0 % |

## Límites conocidos
- El esquema por estudio deja pasar un 6.0 % de fuga de mezcla: 41 grupos de dosificación exacta aparecen en más de un estudio. Se medirá la métrica con y sin esos pares.
- Los pliegues por estudio son desiguales (561 a 715 pares; resistencia media de 116 a 146 MPa). El pliegue 3 contiene 53 de los 83 pares de autoclave y el pliegue 4 ninguno. Se reporta por pliegue.
- Estudios del mismo laboratorio o grupo de autores pueden tener referencias distintas y quedar en pliegues distintos.
- La línea base está influida por las 47 mezclas con a/l mayor que 0.30 (hasta 0.75).