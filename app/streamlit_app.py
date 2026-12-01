"""App de Streamlit: predictor de resistencia a compresión de UHPC/UHPFRC."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import xgboost as xgb

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.app_core import (COLUMNAS_ENTRADA, advertencias, entradas_a_matriz,  # noqa: E402
                          masa_total, predecir_booster)

st.set_page_config(page_title="Predictor de resistencia de UHPC", layout="wide")

ETQ_FIBRA = {"sin_fibra": "Sin fibras", "acero": "Acero", "sintetica": "Sintética (PE, PVA, PP)",
             "vidrio": "Vidrio", "carbono": "Carbono"}
ETQ_CURADO = {"ambiente": "Ambiente (20 a 30 °C)", "termico": "Térmico (vapor, agua caliente o calor)",
              "autoclave": "Autoclave"}
ETQ_PROBETA = {"cubo": "Cubo", "prisma": "Prisma", "cilindro": "Cilindro"}
INV_FIBRA = {v: k for k, v in ETQ_FIBRA.items()}
INV_CURADO = {v: k for k, v in ETQ_CURADO.items()}
INV_PROBETA = {v: k for k, v in ETQ_PROBETA.items()}

TEMP_INICIAL = {"ambiente": 20.0, "termico": 90.0, "autoclave": 210.0}
FIBRA_INICIAL = {"acero": {"kg": 156.0, "largo": 13.0, "diam": 0.2, "res": 2500.0},
                 "otra": {"kg": 19.4, "largo": 12.0, "diam": 0.025, "res": None}}
MEZCLAS_FIBRA_RARA = {"vidrio": 6, "carbono": 2}


@st.cache_resource
def cargar():
    booster = xgb.Booster()
    booster.load_model(str(RAIZ / "models" / "xgb_app.json"))
    meta = json.loads((RAIZ / "models" / "xgb_app_meta.json").read_text(encoding="utf-8"))
    rangos = json.loads((RAIZ / "models" / "app_rangos.json").read_text(encoding="utf-8"))
    return booster, meta["columnas"], rangos


booster, columnas, rangos = cargar()


def num(etiqueta, valor, clave, minimo=0.0, maximo=None, paso=1.0, formato="%.1f"):
    return float(st.number_input(etiqueta, min_value=float(minimo),
                                 max_value=None if maximo is None else float(maximo),
                                 value=float(valor), step=float(paso), format=formato, key=clave))


st.title("Predictor de resistencia a compresión de UHPC")
st.caption("Proyecto de ciencia de datos aplicada a ingeniería civil. Modelo XGBoost entrenado con "
           "mezclas de 166 publicaciones. Herramienta de apoyo: no sustituye ensayos de laboratorio.")

izq, der = st.columns([3, 2], gap="large")

with izq:
    st.subheader("Mezcla (kg por m³ de concreto)")
    c1, c2 = st.columns(2)
    with c1:
        cemento = num("Cemento", 800.0, "cemento", paso=10.0)
        humo = num("Humo de sílice", 200.0, "humo_silice", paso=10.0)
        ceniza = num("Ceniza volante", 0.0, "ceniza", paso=10.0)
        escoria = num("Escoria (GGBFS)", 0.0, "escoria", paso=10.0)
        otras = num("Otras puzolanas (metacaolín, cascarilla de arroz, vidrio, nanosílice)",
                    0.0, "otras_puzolanas", paso=10.0)
    with c2:
        finos = num("Finos inertes (cuarzo, caliza, relleno)", 200.0, "finos_inertes", paso=10.0)
        arena = num("Arena", 1000.0, "arena", paso=10.0)
        agua = num("Agua", 180.0, "agua", paso=1.0)
        aditivo = num("Aditivo superplastificante (masa de producto)", 30.0, "aditivo", paso=1.0)

    st.subheader("Fibras")
    tipo = INV_FIBRA[st.selectbox("Tipo de fibra", list(ETQ_FIBRA.values()), index=1, key="fibra_tipo")]
    fib = {"kg": np.nan, "largo": np.nan, "diam": np.nan, "res": np.nan}
    if tipo != "sin_fibra":
        ini = FIBRA_INICIAL["acero" if tipo == "acero" else "otra"]
        f1, f2 = st.columns(2)
        with f1:
            fib["kg"] = num("Cantidad de fibra (kg/m³)", ini["kg"], f"fibra_kg_{tipo}", paso=5.0)
            fib["largo"] = num("Longitud (mm)", ini["largo"], f"fibra_largo_{tipo}", paso=1.0)
        with f2:
            fib["diam"] = num("Diámetro (mm)", ini["diam"], f"fibra_diam_{tipo}", paso=0.01, formato="%.3f")
            if st.checkbox("Conozco la resistencia a tracción de la fibra",
                           value=ini["res"] is not None, key=f"fibra_res_ok_{tipo}"):
                fib["res"] = num("Resistencia de la fibra (MPa)", ini["res"] or 2000.0,
                                 f"fibra_res_{tipo}", paso=50.0)
        if tipo != "acero":
            st.caption("Valores iniciales de ejemplo: reemplázalos por los de tu mezcla.")

    st.subheader("Curado y edad")
    fam = INV_CURADO[st.selectbox("Régimen de curado", list(ETQ_CURADO.values()), key="curado_familia")]
    k1, k2 = st.columns(2)
    with k1:
        temp = np.nan
        if st.checkbox("Conozco la temperatura de curado", value=True, key="temp_ok"):
            temp = num("Temperatura de curado (°C)", TEMP_INICIAL[fam], f"temp_{fam}",
                       maximo=300.0, paso=5.0)
        hum = np.nan
        if st.checkbox("Informar humedad relativa", value=False, key="hum_ok"):
            hum = num("Humedad relativa (%)", 95.0, "hum", maximo=100.0, paso=1.0)
    with k2:
        pres = np.nan
        if fam == "autoclave" and st.checkbox("Informar presión de curado", value=True, key="presion_ok"):
            pres = num("Presión de curado (MPa)", 2.0, "presion", paso=0.1)
        edad = num("Edad de ensayo (días)", 28.0, "edad_d", minimo=0.5, maximo=365.0, paso=1.0)

    st.subheader("Probeta de ensayo")
    forma = INV_PROBETA[st.selectbox("Forma", list(ETQ_PROBETA.values()), key="probeta_forma")]
    if forma == "cubo":
        pa = num("Lado (mm)", 50.0, "pa_cubo", minimo=1.0)
        ph = pa
    elif forma == "prisma":
        pa = num("Lado de la sección (mm)", 40.0, "pa_prisma", minimo=1.0)
        ph = num("Longitud (mm)", 160.0, "ph_prisma", minimo=1.0)
    else:
        pa = num("Diámetro (mm)", 100.0, "pa_cilindro", minimo=1.0)
        ph = num("Altura (mm)", 200.0, "ph_cilindro", minimo=1.0)

fila = {"cemento": cemento, "humo_silice": humo, "ceniza": ceniza, "escoria": escoria,
        "otras_puzolanas": otras, "finos_inertes": finos, "arena": arena, "agua": agua,
        "aditivo": aditivo, "fibra_tipo": tipo, "fibra_kg_m3": fib["kg"],
        "fibra_largo_mm": fib["largo"], "fibra_diam_mm": fib["diam"],
        "fibra_resist_MPa": fib["res"], "curado_familia": fam, "curado_T_C": temp,
        "curado_humedad_pct": hum, "curado_presion_MPa": pres, "probeta_forma": forma,
        "probeta_a_mm": pa, "probeta_h_mm": ph, "edad_d": edad}
e = pd.DataFrame([fila])[COLUMNAS_ENTRADA]

with der:
    if cemento + humo + ceniza + escoria + otras <= 0:
        st.error("El ligante (cemento más adiciones) debe ser mayor que 0 kg/m³.")
        st.stop()

    pred = float(predecir_booster(booster, e, columnas)[0])
    X = entradas_a_matriz(e, columnas)
    al, fl = float(X["a_l"].iloc[0]), float(X["fibra_lig"].iloc[0])
    masa = float(masa_total(e).iloc[0])
    avisos = advertencias(e, rangos, columnas)[0]
    st.session_state["_pred"] = pred

    st.subheader("Resultado")
    st.metric("Resistencia a compresión predicha", f"{pred:.0f} MPa")
    if avisos or tipo in MEZCLAS_FIBRA_RARA:
        st.caption("Predicción poco fiable: revisa las advertencias de más abajo antes de usar este valor.")
    st.caption("Error típico para una mezcla de un estudio nuevo: unos 25 MPa (unos 30 MPa a 28 días). "
               "Úsalo sobre todo para comparar alternativas entre sí.")
    m1, m2, m3 = st.columns(3)
    m1.metric("Agua/ligante", f"{al:.3f}")
    m2.metric("Fibra/ligante", f"{fl:.3f}")
    m3.metric("Masa total (kg/m³)", f"{masa:.0f}")

    if tipo in MEZCLAS_FIBRA_RARA:
        st.warning(f"Fibra de {ETQ_FIBRA[tipo].lower()}: en los datos hay solo {MEZCLAS_FIBRA_RARA[tipo]} "
                   "mezclas, de un único estudio, con este tipo; el modelo la trata como una fibra no "
                   "metálica más.")
    for _, mensaje in avisos:
        st.warning(mensaje)
    if not avisos and tipo not in MEZCLAS_FIBRA_RARA:
        st.success("Sin advertencias de rango: la mezcla cae dentro de lo que el modelo vio. "
                   "Eso no garantiza que la predicción sea precisa.")

    st.divider()
    st.markdown("**Comparar alternativas**")
    if st.button("Guardar esta mezcla como referencia", key="guardar_ref"):
        st.session_state["ref"] = {"pred": pred, "edad": edad}
    ref = st.session_state.get("ref")
    if ref:
        st.metric("Diferencia respecto de la referencia", f"{pred - ref['pred']:+.0f} MPa")
        st.caption(f"Referencia: {ref['pred']:.0f} MPa a {ref['edad']:g} días. En la prueba, dentro de cada "
                   "estudio, el modelo ordenó bien las mezclas (correlación de Spearman mediana 0.71 a "
                   "28 días); no hay una medida del error de la diferencia en MPa.")
        if st.button("Borrar la referencia", key="borrar_ref"):
            del st.session_state["ref"]
            st.rerun()

    st.info("**Cómo leer el resultado.** El valor absoluto tiene un error típico de unos 25 MPa para una "
            "mezcla de un estudio que el modelo no vio (prueba con 33 estudios; el intervalo al 95 % del "
            "RMSE va de 18 a 32 MPa). Son asociaciones aprendidas de la literatura, no relaciones causales.")

    with st.expander("Qué hay detrás: rendimiento, datos y límites"):
        st.markdown("""
**Rendimiento medido** (prueba reservada: 33 estudios no vistos en el entrenamiento; modelo xgb_final)

| | Modelo | Línea base física |
|---|---|---|
| RMSE, todas las edades | 25.34 MPa [18.02, 31.83] | 30.11 [23.06, 36.93] |
| R², todas las edades | 0.57 [0.34, 0.73] | 0.39 [0.08, 0.57] |
| RMSE, 28 días | 29.86 MPa [17.69, 36.89] | 34.74 [22.90, 42.39] |
| R², 28 días | 0.21 [-0.25, 0.54] | -0.07 [-0.68, 0.32] |

Entre corchetes, intervalo al 95 % por remuestreo de estudios. El modelo de esta app usa los mismos
hiperparámetros, pero se reentrenó con entrenamiento y prueba juntos (166 estudios): **no tiene evaluación externa**.

**Datos.** Malik, U. J., Lee, C. K., Mohotti, D. y Mo, H. (2025). *Global Dataset of UHPC Mix Designs with
Supplementary Cementitious Materials, Nano Additives, and Sustainable Fillers*. Mendeley Data, v2.
DOI 10.17632/czb7ww5pkz.2. Licencia CC BY 4.0. 2188 mezclas de 168 publicaciones.

**Límites.**
- Fuera de los 28 días, el curado térmico y el de autoclave se apoyan en muy pocos estudios (de 0 a 10).
- El modelo no extrapola: más fibra de acero que la vista en los datos no sube la predicción.
- El aditivo es un dato de entrada, pero su efecto no está identificado: no se interpreta como «más aditivo, menos resistencia».
- Los estudios reportan las cantidades con criterios distintos; por eso el modelo usa sobre todo razones (agua/ligante y fracciones).
- El 17.8 % de las mezclas de los propios datos dispara al menos una advertencia.
- El modelo trabaja con razones: al cambiar un componente sin tocar los demás cambian a la vez el agua/ligante, la fibra/ligante y otras, y el resultado puede ser contraintuitivo (en la mezcla inicial, bajar el cemento de 800 a 700 kg/m³ sube la predicción unos 2 MPa). No significa que menos cemento sea mejor.
""")