import pandas as pd

# Copia de las variables y de la matriz de modelo de src/validacion.py, para que
# la app no dependa de scikit-learn, lightgbm ni optuna. La equivalencia con el
# entrenamiento se comprueba en notebooks/16_dependencias_app.ipynb.
COLS_NUM = ["a_l", "f_humo_silice", "f_ceniza", "f_escoria", "f_otras_puzolanas",
            "f_finos_otros", "arena_lig", "sp_pct_ligante", "fibra_lig", "fibra_aspecto",
            "fibra_resist_MPa", "curado_T_C", "curado_humedad_pct", "curado_presion_MPa",
            "probeta_a_mm", "probeta_h_mm", "edad_d"]
CATEGORIAS = {"curado_familia": ["ambiente", "termico", "autoclave"],
              "fibra_grupo": ["acero", "no_acero", "sin_fibra"],
              "probeta_forma": ["cubo", "prisma", "cilindro"]}


def matriz_modelo(df):
    """Variables de entrada del modelo. Los vacíos se dejan como vacíos."""
    X = df[COLS_NUM].apply(pd.to_numeric, errors="coerce").astype(float).copy()
    for col, cats in CATEGORIAS.items():
        s = df[col].astype("string")
        for c in cats:
            X[f"{col}={c}"] = (s == c).fillna(False).to_numpy(float)
    return X


def columnas_xgb(df):
    """Igual que matriz_modelo, con nombres de columna aptos para XGBoost."""
    X = matriz_modelo(df)
    X.columns = [c.replace("=", "_") for c in X.columns]
    return X