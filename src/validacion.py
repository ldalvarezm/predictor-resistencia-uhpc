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

from sklearn.ensemble import RandomForestRegressor

# --- Modelo de la etapa 6: variables y evaluación ---
COLS_NUM = ["a_l", "f_humo_silice", "f_ceniza", "f_escoria", "f_otras_puzolanas",
            "f_finos_otros", "arena_lig", "sp_pct_ligante", "fibra_lig", "fibra_aspecto",
            "fibra_resist_MPa", "curado_T_C", "curado_humedad_pct", "curado_presion_MPa",
            "probeta_a_mm", "probeta_h_mm", "edad_d"]
CATEGORIAS = {"curado_familia": ["ambiente", "termico", "autoclave"],
              "fibra_grupo": ["acero", "no_acero", "sin_fibra"],
              "probeta_forma": ["cubo", "prisma", "cilindro"]}


def matriz_modelo(df):
    """Variables de entrada del Random Forest. Los vacíos se dejan como vacíos."""
    X = df[COLS_NUM].apply(pd.to_numeric, errors="coerce").astype(float).copy()
    for col, cats in CATEGORIAS.items():
        s = df[col].astype("string")
        for c in cats:
            X[f"{col}={c}"] = (s == c).fillna(False).to_numpy(float)
    return X


def evaluar(largo, esquema, semilla, n_estimators=300):
    """Línea base y Random Forest (hiperparámetros fijos) en los 5 pliegues."""
    filas = []
    for k, (a, b) in enumerate(particiones(largo, esquema, 5, semilla)):
        tr, va = largo.iloc[a], largo.iloc[b]
        y = va["fc"].to_numpy(float)

        p_base = predecir_base(ajustar_base(tr), va)

        rf = RandomForestRegressor(n_estimators=n_estimators, min_samples_leaf=2,
                                   max_features=0.5, n_jobs=-1, random_state=semilla)
        rf.fit(matriz_modelo(tr), tr["fc"].to_numpy(float))
        p_rf = rf.predict(matriz_modelo(va))

        compartida = va["grupo_mezcla"].isin(set(tr["grupo_mezcla"])).to_numpy()
        subconj = {"todas": np.ones(len(va), bool),
                   "28d": (va["edad_d"] == 28).to_numpy(),
                   "sin_mezcla_compartida": ~compartida}
        for modelo, p in [("base", p_base), ("RF", p_rf)]:
            for nombre, m in subconj.items():
                if m.sum() < 5:
                    continue
                filas.append({"esquema": esquema, "semilla": semilla, "pliegue": k,
                              "modelo": modelo, "subconjunto": nombre, "n": int(m.sum()),
                              **metricas(y[m], p[m])})
    return pd.DataFrame(filas)

def evaluar_rf(largo, esquema, semilla, excluir=(), quitar_entren=None, n_estimators=300):
    """Random Forest con hiperparámetros fijos.
    excluir: columnas de entrada a quitar (ablación).
    quitar_entren: función que marca filas de ENTRENAMIENTO a descartar
    (sensibilidad); la validación nunca se modifica."""
    filas = []
    for k, (a, b) in enumerate(particiones(largo, esquema, 5, semilla)):
        tr, va = largo.iloc[a], largo.iloc[b]
        if quitar_entren is not None:
            tr = tr[~quitar_entren(tr)]
        Xtr = matriz_modelo(tr).drop(columns=list(excluir), errors="ignore")
        Xva = matriz_modelo(va).drop(columns=list(excluir), errors="ignore")
        rf = RandomForestRegressor(n_estimators=n_estimators, min_samples_leaf=2,
                                   max_features=0.5, n_jobs=-1, random_state=semilla)
        rf.fit(Xtr, tr["fc"].to_numpy(float))
        p = rf.predict(Xva)
        y = va["fc"].to_numpy(float)
        marc = va["estudio_masa_atipica"].to_numpy(bool)
        subconj = {"todas": np.ones(len(va), bool),
                   "28d": (va["edad_d"] == 28).to_numpy(),
                   "estudio_marcado": marc,
                   "estudio_no_marcado": ~marc}
        for nombre, m in subconj.items():
            if m.sum() < 5:
                continue
            filas.append({"esquema": esquema, "semilla": semilla, "pliegue": k,
                          "subconjunto": nombre, "n": int(m.sum()),
                          **metricas(y[m], p[m])})
    return pd.DataFrame(filas)

import xgboost as xgb
import lightgbm as lgb

def _modelo(nombre, semilla):
    """Hiperparámetros fijos, iguales para todas las repeticiones (sin ajuste)."""
    if nombre == "RF":
        return RandomForestRegressor(n_estimators=300, min_samples_leaf=2, max_features=0.5,
                                     n_jobs=-1, random_state=semilla)
    if nombre == "XGB":
        return xgb.XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=5,
                                min_child_weight=3, subsample=0.8, colsample_bytree=0.8,
                                reg_lambda=1.0, tree_method="hist", n_jobs=-1,
                                random_state=semilla)
    if nombre == "LGBM":
        return lgb.LGBMRegressor(n_estimators=400, learning_rate=0.05, num_leaves=31,
                                 min_child_samples=10, subsample=0.8, subsample_freq=1,
                                 colsample_bytree=0.8, reg_lambda=1.0, n_jobs=-1,
                                 random_state=semilla, verbose=-1)
    raise ValueError(nombre)

def evaluar_modelos(largo, esquema, semilla, nombres=("RF", "XGB", "LGBM")):
    """Evalúa varios modelos en los mismos pliegues. Los vacíos se dejan como vacíos."""
    filas = []
    for k, (a, b) in enumerate(particiones(largo, esquema, 5, semilla)):
        tr, va = largo.iloc[a], largo.iloc[b]
        Xtr, Xva = matriz_modelo(tr), matriz_modelo(va)
        for X in (Xtr, Xva):
            X.columns = [c.replace("=", "_") for c in X.columns]
        y = va["fc"].to_numpy(float)
        marc = va["estudio_masa_atipica"].to_numpy(bool)
        subconj = {"todas": np.ones(len(va), bool),
                   "28d": (va["edad_d"] == 28).to_numpy(),
                   "estudio_marcado": marc,
                   "estudio_no_marcado": ~marc}
        for nombre in nombres:
            p = _modelo(nombre, semilla).fit(Xtr, tr["fc"].to_numpy(float)).predict(Xva)
            for sub, m in subconj.items():
                if m.sum() < 5:
                    continue
                filas.append({"esquema": esquema, "semilla": semilla, "pliegue": k,
                              "modelo": nombre, "subconjunto": sub, "n": int(m.sum()),
                              **metricas(y[m], p[m])})
    return pd.DataFrame(filas)