import numpy as np
import pandas as pd

from src.variables import agregar_variables
from src.validacion import _columnas_xgb

COLUMNAS_ENTRADA = [
    "cemento", "humo_silice", "ceniza", "escoria", "otras_puzolanas", "finos_inertes",
    "arena", "agua", "aditivo",
    "fibra_tipo", "fibra_kg_m3", "fibra_largo_mm", "fibra_diam_mm", "fibra_resist_MPa",
    "curado_familia", "curado_T_C", "curado_humedad_pct", "curado_presion_MPa",
    "probeta_forma", "probeta_a_mm", "probeta_h_mm", "edad_d"]
TIPOS_FIBRA = ["sin_fibra", "acero", "sintetica", "vidrio", "carbono"]
FAMILIAS_CURADO = ["ambiente", "termico", "autoclave"]
FORMAS_PROBETA = ["cubo", "prisma", "cilindro"]


def _tabla_limpia(e):
    """Convierte las entradas del usuario en una tabla con las columnas de la
    tabla limpia del entrenamiento, para poder llamar a agregar_variables."""
    e = e.reset_index(drop=True)
    faltan = [c for c in COLUMNAS_ENTRADA if c not in e.columns]
    if faltan:
        raise ValueError(f"Faltan columnas de entrada: {faltan}")

    def num(c):
        return pd.to_numeric(e[c], errors="coerce").astype(float)

    tipo = e["fibra_tipo"].astype("string")
    if tipo.isna().any() or (set(tipo) - set(TIPOS_FIBRA)):
        raise ValueError(f"fibra_tipo debe ser uno de {TIPOS_FIBRA}")
    fam = e["curado_familia"].astype("string")
    if set(fam.dropna()) - set(FAMILIAS_CURADO):
        raise ValueError(f"curado_familia debe ser uno de {FAMILIAS_CURADO}")
    forma = e["probeta_forma"].astype("string")
    if set(forma.dropna()) - set(FORMAS_PROBETA):
        raise ValueError(f"probeta_forma debe ser uno de {FORMAS_PROBETA}")

    n = len(e)
    t = pd.DataFrame(index=range(n))
    t["cemento"] = num("cemento")
    t["humo_silice"] = num("humo_silice")
    t["ceniza"] = num("ceniza")
    t["escoria_total"] = num("escoria")
    # Solo importan las sumas de cada grupo en agregar_variables.
    t["metacaolin"] = num("otras_puzolanas")
    for c in ["cascarilla_arroz", "vidrio", "nanosilice"]:
        t[c] = 0.0
    t["cuarzo"] = num("finos_inertes")
    for c in ["caliza", "filler", "nano_caco3", "nano_al2o3", "nano_tio2"]:
        t[c] = 0.0
    t["arena"] = num("arena")
    t["agua"] = num("agua")
    t["sp"] = num("aditivo")

    con_fibra = (tipo != "sin_fibra").fillna(False).to_numpy(bool)
    t["fibra_clase"] = tipo
    t["tiene_fibra"] = con_fibra
    for c in ["fibra_kg_m3", "fibra_largo_mm", "fibra_diam_mm", "fibra_resist_MPa"]:
        t[c] = num(c).where(con_fibra)      # sin fibra: se ignoran
    t["curado_familia"] = fam
    t["curado_T_C"] = num("curado_T_C")
    t["curado_humedad_pct"] = num("curado_humedad_pct")
    t["curado_presion_MPa"] = num("curado_presion_MPa")
    t["probeta_forma"] = forma
    t["probeta_a_mm"] = num("probeta_a_mm")
    t["probeta_h_mm"] = num("probeta_h_mm")
    t["edad_d"] = num("edad_d")

    # Solo para poder llamar a agregar_variables: el modelo no usa las marcas.
    t["estudio_id"] = np.arange(n)
    t["marca_masa_atipica"] = False
    return t


def entradas_a_matriz(e, columnas):
    """Las columnas del modelo, en su orden, calculadas con las mismas funciones
    que el entrenamiento (agregar_variables y la matriz de modelo)."""
    va = agregar_variables(_tabla_limpia(e))
    X = _columnas_xgb(va)
    faltan = [c for c in columnas if c not in X.columns]
    if faltan:
        raise ValueError(f"Columnas del modelo que no se pudieron construir: {faltan}")
    return X[columnas].astype(float)


def predecir(modelo, e, columnas):
    return modelo.predict(entradas_a_matriz(e, columnas))