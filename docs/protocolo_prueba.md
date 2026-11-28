# Protocolo de la prueba reservada (etapa 7)

Fecha: 28/11/2026. Fijado y versionado antes de producir el modelo final y antes de abrir la prueba. Confirmado por el usuario.

## Orden de operaciones
1. Commit de este protocolo.
2. Commit del modelo final (con hash de sus archivos), sin haber cargado la prueba.
3. Una única evaluación de la prueba.

## Protocolo
1. Modelo: XGBoost, con los hiperparámetros que resulten de aplicar ajustar_optuna (40 intentos, 5 pliegues internos por estudio, semilla 0) a todo el entrenamiento, y reentrenado con los 3132 pares.
2. Línea base: la regresión física del protocolo de validación (ln(fc) contra a/l, ln(edad), térmico y autoclave), ajustada con todo el entrenamiento.
3. Una sola evaluación de la prueba (34 estudios, 783 pares mezcla-edad).
4. Métricas: RMSE, R2 y MAE, para todas las edades y aparte para 28 días.
5. Intervalos: 95 % por remuestreo de estudios con reemplazo (2000 remuestreos, semilla 2026, percentiles 2.5 y 97.5). Se calcula también la diferencia de RMSE entre la línea base y el modelo con su intervalo.
6. Subconjuntos informativos, sin decidir nada con ellos: estudios marcados por masa, mezclas sin arena, mezclas cuya dosificación exacta aparece en el entrenamiento (con las claves calculadas sobre entrenamiento y prueba juntos) y las 6 mezclas con fibra de vidrio.
7. No se evalúa ningún otro modelo (ni RF ni LightGBM) en la prueba.
8. Si algo parece raro, se investiga pero no se reajusta. Cualquier cambio posterior a ver la prueba se declara como a posteriori.
9. El modelo de la app se reentrenará con entrenamiento y prueba juntos, con los mismos hiperparámetros, y se declarará que ese modelo no tiene evaluación externa.

## Precisiones fijadas ahora
- Pares con algún valor vacío en las variables de la línea base: se excluyen de la comparación entre modelo y línea base, y se informa cuántos son. El modelo XGBoost admite vacíos.
- Las métricas del modelo se calculan sobre los mismos pares que las de la línea base.
- La cifra de desarrollo del README es la estimación anidada (RMSE 23.22 MPa por estudio); la cifra de prueba se reporta aparte, con su intervalo.

## Limitaciones ya conocidas de la prueba (docs/particion.md)
- Casi no contiene masa atípica (12 mezclas) y concentra 37 de las 67 mezclas sin arena.
- Contiene las 6 mezclas con vidrio, clase ausente en el entrenamiento.
- Depende de pocos estudios: Ref-48 y Ref-85 aportan el 30 % de sus mezclas.
- La regla por estudio marca el estudio 88, que está en la prueba (8 mezclas).