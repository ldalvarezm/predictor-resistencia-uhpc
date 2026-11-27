# Partición entrenamiento y prueba (etapa 4)

Fecha: 27/11/2026. Código: src/particion.py. Archivo: data/processed/split_estudios.csv.

## Regla
- Se reservan estudios completos, no mezclas sueltas.
- Sorteo aleatorio con semilla fija 2026, hasta reunir el 20 % de las mezclas.
- La regla usa solo el número de mezclas de cada estudio. No se miró ninguna resistencia antes de sortear.
- El sorteo se hizo una sola vez y no se repite aunque el resultado no guste. La prueba se usa una sola vez, al final, con el modelo ya fijado.

## Resultado
| | Entrenamiento | Prueba |
|---|---|---|
| Estudios | 134 | 34 |
| Mezclas | 1735 | 453 (20.7 %) |
| Pares mezcla-edad | 3132 | 783 |
| Con fibra | 67.8 % | 65.8 % |
| Curado térmico | 37.8 % | 27.8 % |
| Autoclave | 4.2 % | 3.6 % |
| Masa atípica (marca) | 9.6 % (unas 166 filas) | 2.6 % (unas 12 filas) |
| Sin arena (marca) | 1.7 % (unas 30 filas) | 8.2 % (37 filas) |

## Limitaciones declaradas
- La prueba casi no contiene mezclas con masa atípica: los diez estudios que concentran el 83 % de esas filas quedaron en entrenamiento. La métrica de prueba representa una población más limpia que el conjunto completo y puede ser optimista. El análisis de sensibilidad de esos estudios se hace dentro del entrenamiento, por estudio.
- La prueba concentra las mezclas sin arena (37 de 67, en Ref-134, Ref-69, Ref-48 y Ref-34), donde el modelo tiene pocos ejemplos de entrenamiento.
- La prueba depende de pocos estudios: Ref-48 y Ref-85 aportan el 30 % de sus mezclas, y los cinco mayores el 44 %. La incertidumbre se reporta con intervalos por remuestreo de estudios.
- Estudios del mismo laboratorio o grupo de autores pueden tener números de referencia distintos y quedar uno en cada lado; los datos no permiten detectarlo.
- Los desbalances son de azar y se aceptan sin repetir el sorteo.