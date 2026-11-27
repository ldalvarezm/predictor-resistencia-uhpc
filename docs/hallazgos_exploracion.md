# Hallazgos de la exploración (etapa 4)

Fecha: 27/11/2026. Solo conjunto de entrenamiento (1735 mezclas, 134 estudios). La prueba no se ha tocado.
Código: notebooks/05_exploracion_entrenamiento.ipynb. Figura: reports/figures/explor_01_resistencia_y_agua_ligante.png.
La razón agua/ligante de esta exploración es provisional: ligante = cemento + humo de sílice, ceniza, escoria, metacaolín, cascarilla de arroz, vidrio y nanosílice. Cuarzo, caliza y relleno se tratan como inertes (criterio, no dato). La definición final se fija en la etapa 5.

## Resistencia a 28 días (1653 mezclas con dato, 132 estudios; faltan 82)
- Media 149.3 MPa, mediana 144, rango 80 a 298, percentiles 5 y 95: 95 y 216.8.
- Por tramos: menos de 100 MPa, 113 mezclas; 100-120, 226; 120-150, 580; 150-180, 431; más de 180, 303 (295 estrictamente mayores).
- El 20.5 % está por debajo de 120 MPa. La cola alta (más de 180 MPa) viene de 48 estudios; los 5 mayores aportan el 40 %.

## Agua/ligante
- Mediana 0.170; percentiles 5 y 95: 0.129 y 0.246; máximo 0.75. 47 mezclas superan 0.30 (10 estudios; 40 de ellas en 5).
- Spearman con la resistencia: -0.161 global; -0.21 de mediana dentro del estudio (negativo en 38 de 51 estudios con variación).
- Por tramos la mediana no es monótona: menos de 0.14, 172 MPa (143 mezclas); 0.14-0.16, 142; 0.16-0.18, 144; 0.18-0.20, 150; 0.20-0.25, 139; desde 0.25, 121. El gráfico muestra columnas verticales: con el mismo a/l hay resistencias de 80 a 220 MPa.
- El tramo de menos de 0.14 contiene 21 estudios (5 aportan el 69 %) y un 21 % de autoclave, que solo es el 4.4 % del total: parte de su resistencia alta es de autoclave, no de agua.
- Consecuencia: una línea base solo con Abrams sería muy pobre.

## Efectos dentro del estudio (mediana de la diferencia entre medianas por estudio)
| Comparación | Estudios | Diferencia (MPa) | Estudios con diferencia positiva |
|---|---|---|---|
| Acero menos sin fibra | 43 | +32.0 | 39 |
| Térmico menos ambiente | 24 | +35.2 | 24 |
| Autoclave menos ambiente | 5 | +62.5 | 5 |
| Autoclave menos térmico | 4 | +23.8 | 4 |
| Sintética menos sin fibra | 4 | +10.3 | 3 |
- Entre estudios la fibra sintética parecía dañina (mediana 106 MPa contra 130.7 sin fibra); dentro del estudio sube. Con 4 estudios no se concluye más.
- Autoclave estaba sobrestimado entre estudios (230 contra 131); dentro del estudio la ventaja es menor. Depende de 7 estudios.
- Limitación: dentro de un estudio las mezclas pueden diferir en más cosas que la fibra o el curado, y la mediana de medianas no pondera por tamaño.

## Curado y fibra (28 días, mediana y estudios)
- Ambiente 131 MPa (956 mezclas, 108 estudios); térmico 162 (624, 46); autoclave 230 (73, 7).
- Acero 155 (1009, 100); sin fibra 130.7 (528, 61); sintética 106.2 (114, 20); carbono 2 mezclas de 1 estudio.
- No hay fibra de vidrio en el entrenamiento (las 6 mezclas están en la prueba).

## Humo de sílice
- Fracción sobre el ligante: mediana 0.176; 142 mezclas sin humo de sílice.
- Spearman +0.313 global, pero mediana 0.03 dentro del estudio (positivo en 24 de 48): parece explicar resistencia entre estudios, no dentro de ellos. Por tramos hay una meseta desde 0.15 (mediana 150-152 MPa). No se concluye causalidad.

## Edad
- 3132 pares mezcla-edad, 1673 mezclas, 133 estudios. Pares por edad (estudios): 1 d, 119 (13); 3 d, 207 (28); 7 d, 592 (62); 14 d, 114 (15); 21 d, 10 (2); 28 d, 1653 (132); 56 d, 171 (15); 90 d, 266 (24).
- Razón respecto de 28 días (mediana): ambiente 0.47 (1 d), 0.66 (3 d), 0.80 (7 d), 0.90 (14 d), 1.09 (56 d), 1.11 (90 d); térmico 0.92 (7 d), 1.02 (56 d), 1.03 (90 d); autoclave 0.96-0.99 a 3 y 7 d, de un solo estudio.
- Los datos de 1 día son solo de curado ambiente; el térmico a 56 y 90 días sale de 2 estudios. El modelo será sobre todo un modelo de 28 días.
- De 648 mezclas con 2 o más edades, 14 (2.2 %) tienen una caída al aumentar la edad, en 8 estudios (6 en el estudio 90). 13 de las 14 caen menos de 5 %; la mayor es 7.0 % (fila 1137). No se marca ni se elimina nada.

## Probeta
- Solo un estudio compara dos tamaños (cubo de 50 mm contra cubo de 100 mm: +25.4 MPa). Cubo de 50 mm contra 40 mm, cilindro contra cubo y prisma contra cubo no tienen ningún estudio en común.
- El efecto de tamaño no se puede estimar con estos datos. En validación aleatoria la probeta funcionaría como etiqueta del estudio. Se usa solo como control.

## Datos dudosos
- Fibras con diámetro menor que 0.05 mm: 109 mezclas en 21 estudios (106 sintéticas, 2 de carbono, 1 de acero). Dudosas: fila 200 (estudio 16, acero de 0.032 mm) y fila 288 (estudio 22, sintética de 0.0031 mm).
- Estudio 139 (51 mezclas): ligante de 1163 a 2457 y masa total de 2508 a 3585 kg/m3, imposible como kg/m3; el a/l (0.11-0.20) es normal. Las razones son robustas a una escala común; las cantidades absolutas no.
- Regla por estudio (al menos 5 mezclas y más del 50 % con masa fuera de 2000-2800 kg/m3): 9 estudios (139, 50, 3, 155, 63, 103, 14, 156, 126), 169 mezclas (9.7 %). 28 mezclas atípicas quedan fuera de la regla y 31 mezclas no atípicas quedan dentro.

## Decisiones confirmadas
1. No filtrar por resistencia ni por una definición externa de UHPC. El alcance es "mezclas del compendio UNSW" y la app avisará cuando una entrada esté fuera del rango visto.
2. Marcar sin borrar, con reglas basadas solo en variables de entrada: marca_masa_atipica, sin_arena, fibra_inferida, a_l_alto (a/l mayor que 0.30), estudio_masa_atipica (regla de arriba) y fibra_diam_dudosa (acero con diámetro menor que 0.1 mm o cualquier fibra menor que 0.005 mm). Los umbrales son convenciones propias. Su efecto se mide después con un análisis de sensibilidad.
3. La línea base física incluirá a/l, familia de curado y edad, y se fija antes de ver el resultado de la validación.
4. Razones y fracciones en lugar de cantidades absolutas.
5. La probeta se usa como control; el efecto de tamaño no se interpreta.
6. Clase de fibra agrupada en acero, no acero y sin fibra.
7. Sin imputación en la limpieza.

## Límites de esta exploración
- Los resultados son asociaciones dentro de un compendio de estudios heterogéneos, no causalidad.
- Los efectos dentro del estudio de autoclave y de fibra sintética se apoyan en 5 y 4 estudios.
- La prueba casi no contiene masa atípica y contiene las 6 mezclas con vidrio y 37 de las 67 sin arena.

## Pendiente (etapa 5)
- Implementar en src las razones (agua/ligante, fracciones de adiciones, arena/ligante), agrupar adiciones raras y las marcas de la decisión 2.