import numpy as np
import pandas as pd

from src.variables import agregar_variables
from src.matriz import columnas_xgb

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
    X = columnas_xgb(va)
    faltan = [c for c in columnas if c not in X.columns]
    if faltan:
        raise ValueError(f"Columnas del modelo que no se pudieron construir: {faltan}")
    return X[columnas].astype(float)


def predecir(modelo, e, columnas):
    return modelo.predict(entradas_a_matriz(e, columnas))

EDADES_REF = [1, 3, 7, 14, 21, 28, 56, 90]
MIN_ESTUDIOS = 5
UMBRAL_AL_ALTO = 0.30
MASA_MIN, MASA_MAX = 2000.0, 2800.0
GRUPOS_MASA = ["cemento", "humo_silice", "ceniza", "escoria", "otras_puzolanas",
               "finos_inertes", "arena", "agua", "aditivo"]


def entradas_desde_tabla(T):
    """Reconstruye las entradas de un usuario a partir de la tabla limpia
    (para probar la app con datos reales)."""
    puz = ["metacaolin", "cascarilla_arroz", "vidrio", "nanosilice"]
    finos = ["caliza", "cuarzo", "filler", "nano_caco3", "nano_al2o3", "nano_tio2"]
    return pd.DataFrame({
        "cemento": T["cemento"], "humo_silice": T["humo_silice"], "ceniza": T["ceniza"],
        "escoria": T["escoria_total"], "otras_puzolanas": T[puz].sum(axis=1),
        "finos_inertes": T[finos].sum(axis=1), "arena": T["arena"], "agua": T["agua"],
        "aditivo": T["sp"], "fibra_tipo": T["fibra_clase"], "fibra_kg_m3": T["fibra_kg_m3"],
        "fibra_largo_mm": T["fibra_largo_mm"], "fibra_diam_mm": T["fibra_diam_mm"],
        "fibra_resist_MPa": T["fibra_resist_MPa"], "curado_familia": T["curado_familia"],
        "curado_T_C": T["curado_T_C"], "curado_humedad_pct": T["curado_humedad_pct"],
        "curado_presion_MPa": T["curado_presion_MPa"], "probeta_forma": T["probeta_forma"],
        "probeta_a_mm": T["probeta_a_mm"], "probeta_h_mm": T["probeta_h_mm"],
        "edad_d": T["edad_d"]}).reset_index(drop=True)


def masa_total(e):
    """Suma de las cantidades de entrada (kg/m3), incluida la fibra si hay."""
    e = e.reset_index(drop=True)
    m = e[GRUPOS_MASA].apply(pd.to_numeric, errors="coerce").sum(axis=1, min_count=1)
    con_fibra = (e["fibra_tipo"].astype("string") != "sin_fibra").fillna(False).to_numpy(bool)
    fib = pd.to_numeric(e["fibra_kg_m3"], errors="coerce").where(con_fibra, 0.0)
    return m + fib.fillna(0.0)


def calcular_rangos(L, X):
    """Rangos de advertencia con los pares de entrenamiento del modelo de la app.
    L: tabla larga; X: matriz del modelo alineada con L."""
    L = L.reset_index(drop=True)
    X = X.reset_index(drop=True)
    al = X["a_l"].dropna()
    acero = X.loc[X["fibra_grupo_acero"] == 1.0, "fibra_lig"].dropna()
    rangos = {"pares": int(len(L)), "estudios": int(L["estudio_id"].nunique()),
              "a_l_p2_5": float(al.quantile(0.025)), "a_l_p97_5": float(al.quantile(0.975)),
              "fibra_lig_acero_p95": float(acero.quantile(0.95)),
              "edad_min": float(L["edad_d"].min()), "edad_max": float(L["edad_d"].max()),
              "curado": {}}
    for fam in FAMILIAS_CURADO:
        s = L[L["curado_familia"] == fam]
        t = s["curado_T_C"].dropna()
        rangos["curado"][fam] = {
            "temperatura": [float(t.min()), float(t.max())] if len(t) else None,
            "edades": {str(int(ed)): {"pares": int(len(g)), "estudios": int(g["estudio_id"].nunique())}
                       for ed, g in s.groupby("edad_d")}}
    return rangos

def _edades_con_datos(rangos, fam):
    d = rangos["curado"][fam]["edades"]
    return sorted(int(k) for k, v in d.items() if v["estudios"] > 0)


def _aviso_curado_edad(rangos, fam, edad):
    """Aviso si el curado y la edad tienen pocos estudios. Interpolar entre dos
    edades con datos no genera aviso si ambas tienen suficientes estudios."""
    d = rangos["curado"][fam]["edades"]
    ed = _edades_con_datos(rangos, fam)
    if not ed:
        return f"Curado {fam}: sin datos; la predicción es una extrapolación del modelo."
    if edad < ed[0] or edad > ed[-1]:
        return (f"Curado {fam}: solo hay datos de {ed[0]} a {ed[-1]} días; "
                "la predicción es una extrapolación del modelo.")
    lo = max(t for t in ed if t <= edad)
    hi = min(t for t in ed if t >= edad)
    n_lo, n_hi = d[str(lo)]["estudios"], d[str(hi)]["estudios"]
    if min(n_lo, n_hi) < MIN_ESTUDIOS:
        ref, n = (lo, n_lo) if n_lo <= n_hi else (hi, n_hi)
        return (f"Curado {fam} cerca de {ref} días: solo {n} estudios con datos; "
                "la predicción es poco fiable.")
    return None


def advertencias(e, rangos, columnas):
    """Para cada fila de entradas, una lista de (código, mensaje)."""
    e = e.reset_index(drop=True)
    X = entradas_a_matriz(e, columnas)
    masa = masa_total(e)
    salida = []
    for i in range(len(e)):
        f, x, av = e.iloc[i], X.iloc[i], []
        al = x["a_l"]
        if pd.notna(al):
            if al > UMBRAL_AL_ALTO:
                av.append(("a_l_alto", f"Agua/ligante = {al:.3f}, mayor que {UMBRAL_AL_ALTO:.2f}: "
                           "el modelo vio muy pocas mezclas así y no son UHPC típicos."))
            elif al < rangos["a_l_p2_5"] or al > rangos["a_l_p97_5"]:
                av.append(("a_l_fuera", f"Agua/ligante = {al:.3f}, fuera del rango habitual de los datos "
                           f"({rangos['a_l_p2_5']:.3f} a {rangos['a_l_p97_5']:.3f}): predicción menos fiable."))
        fl = x["fibra_lig"]
        if str(f["fibra_tipo"]) == "acero" and pd.notna(fl) and fl > rangos["fibra_lig_acero_p95"]:
            av.append(("fibra_alta", f"Fibra de acero / ligante = {fl:.3f}, por encima de "
                       f"{rangos['fibra_lig_acero_p95']:.3f}: el modelo no extrapola, más fibra no subirá la predicción."))
        m = masa.iloc[i]
        if pd.notna(m) and not (MASA_MIN <= m <= MASA_MAX):
            av.append(("masa", f"Masa total = {m:.0f} kg/m3, fuera de {MASA_MIN:.0f} a {MASA_MAX:.0f}: "
                       "puede indicar unidades equivocadas o una mezcla atípica; revisa las cantidades."))
        edad = pd.to_numeric(f["edad_d"], errors="coerce")
        fam = f["curado_familia"]
        fam_ok = isinstance(fam, str) and fam in rangos["curado"]
        if pd.isna(edad) or edad <= 0:
            av.append(("edad_invalida", "La edad debe ser un número mayor que 0."))
        else:
            if edad < rangos["edad_min"] or edad > rangos["edad_max"]:
                av.append(("edad_fuera", f"Edad de {edad:g} días fuera del rango de los datos "
                           f"({rangos['edad_min']:g} a {rangos['edad_max']:g} días)."))
            if fam_ok:
                msg = _aviso_curado_edad(rangos, fam, float(edad))
                if msg:
                    av.append(("curado_edad_pocos", msg))
        T = pd.to_numeric(f["curado_T_C"], errors="coerce")
        if fam_ok and pd.notna(T):
            tr = rangos["curado"][fam]["temperatura"]
            if tr and not (tr[0] <= T <= tr[1]):
                av.append(("temperatura_fuera", f"Temperatura de {T:g} °C fuera de lo visto en curado {fam} "
                           f"({tr[0]:g} a {tr[1]:g} °C)."))
        salida.append(av)
    return salida


def predecir_booster(booster, e, columnas):
    """Predice con un xgboost.Booster (no necesita scikit-learn), con la misma
    matriz que el modelo del entrenamiento."""
    import xgboost as xgb
    X = entradas_a_matriz(e, columnas)
    return booster.predict(xgb.DMatrix(X))