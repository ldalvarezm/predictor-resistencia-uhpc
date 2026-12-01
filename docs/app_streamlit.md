# App de Streamlit (etapa 9, paso 4)

Fecha: 02/12/2026. Archivos: app/streamlit_app.py, app/prueba_app.py y src/app_core.py. Pruebas con AppTest en el entorno ligero (venv-app-prueba: solo las cinco dependencias de app/requirements.txt, Streamlit 1.67.0, Python 3.13.17).

## Qué hace la app
- Entradas en kg por m3: cemento, humo de sílice, ceniza, escoria, otras puzolanas, finos inertes, arena, agua y aditivo; fibra (tipo, cantidad, longitud, diámetro y resistencia opcional); curado, edad y probeta. Valores iniciales: la mezcla de demostración.
- Resultado: la predicción, el agua/ligante, la fibra/ligante y la masa total, con las advertencias de rango de docs/app_advertencias.md.
- Comparar alternativas: guarda una mezcla como referencia y muestra la diferencia con la mezcla actual.
- Cómo leer el resultado: error típico de unos 25 MPa para un estudio nuevo (unos 30 MPa a 28 días), uso para comparar, tabla de rendimiento de la prueba (modelo xgb_final), la cita de los datos y los límites. Avisa de que el modelo de la app no tiene evaluación externa.
- Regla propia de la app: aviso específico para fibra de vidrio (6 mezclas, un estudio) y de carbono (2 mezclas, un estudio).
- No muestra un intervalo por predicción (no está validado) ni enlace al repositorio (aún no existe).

## Pruebas automáticas (prueba_app.py, siete comprobaciones)
1. Valores iniciales: sin excepciones; predicción 151.925003, igual a la directa; cero advertencias y un mensaje de éxito.
2. Sin fibras: predicción 134.669510, igual a la directa; fibra/ligante 0.000.
3. Mezcla extrema (a/l 0.50, fibra/ligante 0.50, 3020 kg/m3, 120 días, autoclave): predicción 193.177719, igual a la directa; exactamente 5 advertencias.
4. Ligante igual a 0: un error y ninguna excepción.
5. Referencia guardada y cemento en 700: diferencia de +2 MPa, igual a la calculada directamente.
6. Masa total 2566 bajo la etiqueta Masa total (kg/m3); sin aviso de poca fiabilidad con los valores iniciales.
7. Agua en 301: una advertencia con a/l 0.301 y aviso de poca fiabilidad.
Resultado: todo correcto. Revisión visual en el navegador con agua en 301: 135 MPa, a/l 0.301, fibra/ligante 0.156, masa 2687, advertencia con tres decimales y nota de poca fiabilidad.

## Defectos encontrados al ver la app y cómo se resolvieron
- La masa total aparecía cortada ("2566 kg..."): la unidad pasó a la etiqueta.
- Las advertencias redondeaban a dos decimales y mostraban "0.30, mayor que 0.3" para 0.301: ahora usan tres decimales en a/l, fibra/ligante y rangos.
- Una mezcla extrema daba un número de UHPC con 5 advertencias: se añadió bajo el valor la nota "Predicción poco fiable" cuando hay alguna advertencia o la fibra es de vidrio o carbono (decisión de presentación propia).
- El encabezado decía 168 publicaciones: el modelo de la app se entrenó con 166 estudios (168 es el total del dataset).

## Observación
En la mezcla inicial, bajar el cemento de 800 a 700 kg/m3 sube la predicción unos 2 MPa. Explicación posible, sin comprobar: el modelo trabaja con razones, y al bajar el cemento suben a la vez el agua/ligante (0.18 a 0.20) y la fibra/ligante (0.156 a 0.173). No significa que menos cemento sea mejor. Está escrito en los límites de la app.

## Expectativas escritas antes de ver los resultados
1. Pruebas 1 a 5 con las mismas predicciones tras los cambios: se cumple.
2. Pasan también la 6 y la 7: se cumple.
3. En el navegador, con agua en 301, aviso con tres decimales y nota de poca fiabilidad, y masa completa: se cumple.

## Límites
- AppTest no ve el diseño visual; se revisó a mano en el navegador.
- Probado en Windows y en un entorno ligero; el despliegue en Community Cloud (Linux) no se ha probado.
- Sin incertidumbre por predicción; las advertencias describen la cobertura de los datos, no garantizan precisión.