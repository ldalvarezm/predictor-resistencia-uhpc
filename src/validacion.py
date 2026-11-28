import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, KFold

ESQUEMAS = ["aleatoria", "mezcla", "estudio"]
EDADES = {1: "cs_1d", 3: "cs_3d", 7: "cs_7d", 14: "cs_14d",
          21: "cs_21d", 28: "cs_28d", 56: "cs_56d", 90: "cs_90d"}

# Dosificación exacta: materiales, agua, aditivo y fibra (sin curado, edad ni probeta).
COLS_MEZCLA = ["cemento", "humo_silice", "ceniza", "escoria_total", "metacaolin",
               "cascarilla_arroz", "vidrio", "caliza", "cuarzo", "filler", "nano_caco3",
               "nano_al2o3", "nano_tio2", "nanosilice", "arena", "agua", "sp",
               "fibra_kg_m3", "fibra_largo_mm", "fibra_diam_mm"]


def clave_mezcla(df):
    """Identifica la dosificación exacta (redondeada a 0.1)."""
    h = pd.util.hash_pandas_object(df[COLS_MEZCLA].round(1).fillna(-1), index=False)
    return pd.factorize(h)[0]


def tabla_larga(df):
    """Una fila por mezcla y edad con resistencia. 'fc' es el objetivo."""
    base = df.drop(columns=list(EDADES.values()))
    partes = []
    for dias, col in EDADES.items():
        t = base.copy()
        t["edad_d"] = dias
        t["fc"] = df[col].to_numpy()
        partes.append(t.dropna(subset=["fc"]))
    largo = pd.concat(partes, ignore_index=True)
    largo["grupo_mezcla"] = clave_mezcla(largo)
    return largo


def particiones(largo, esquema, n_splits=5, semilla=0):
    """Lista de (índices de entrenamiento, índices de validación), posicionales."""
    if esquema == "aleatoria":
        return list(KFold(n_splits, shuffle=True, random_state=semilla).split(largo))
    grupos = largo["grupo_mezcla"] if esquema == "mezcla" else largo["estudio_id"]
    gkf = GroupKFold(n_splits, shuffle=True, random_state=semilla)
    return list(gkf.split(largo, groups=grupos))


def fraccion_compartida(largo, folds, columna):
    """Fracción de filas de validación cuyo grupo (mezcla o estudio)
    también aparece en el entrenamiento."""
    comp = []
    for ent, val in folds:
        g_ent = set(largo.iloc[ent][columna])
        comp.append(largo.iloc[val][columna].isin(g_ent).mean())
    return float(np.mean(comp))


# --- Línea base física (fijada antes de ver resultados) ---
def matriz_base(df):
    """ln(fc) = b0 + b1*a_l + b2*ln(edad) + b3*termico + b4*autoclave."""
    cur = df["curado_familia"]
    return pd.DataFrame({
        "a_l": df["a_l"].to_numpy(float),
        "ln_edad": np.log(df["edad_d"].to_numpy(float)),
        "termico": (cur == "termico").fillna(False).to_numpy(float),
        "autoclave": (cur == "autoclave").fillna(False).to_numpy(float)})


def ajustar_base(df_ent):
    return LinearRegression().fit(matriz_base(df_ent), np.log(df_ent["fc"].to_numpy(float)))


def predecir_base(modelo, df):
    return np.exp(modelo.predict(matriz_base(df)))


def metricas(y, p):
    y = np.asarray(y, float)
    p = np.asarray(p, float)
    ss = np.sum((y - y.mean()) ** 2)
    return {"RMSE": float(np.sqrt(np.mean((y - p) ** 2))),
            "R2": float(1 - np.sum((y - p) ** 2) / ss),
            "MAE": float(np.mean(np.abs(y - p)))}