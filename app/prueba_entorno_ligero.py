"""Prueba del entorno ligero de la app: carga el modelo con xgboost.Booster,
calcula las entradas con src/app_core.py y compara con las predicciones de
referencia guardadas por el entorno completo (reports/app_referencia.csv)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.app_core import predecir_booster, COLUMNAS_ENTRADA  # noqa: E402

print("Python", sys.version.split()[0], "| numpy", np.__version__, "| pandas", pd.__version__,
      "| xgboost", xgb.__version__)
print("Módulos pesados importados:",
      [m for m in ("lightgbm", "optuna", "shap", "matplotlib", "jupyterlab") if m in sys.modules])
print("scikit-learn importado:", "sklearn" in sys.modules)

meta = json.loads((RAIZ / "models" / "xgb_app_meta.json").read_text(encoding="utf-8"))
ref = pd.read_csv(RAIZ / "reports" / "app_referencia.csv")
booster = xgb.Booster()
booster.load_model(RAIZ / "models" / "xgb_app.json")

p = predecir_booster(booster, ref[COLUMNAS_ENTRADA], meta["columnas"])
d = np.abs(p - ref["pred_ref"].to_numpy())
print("Filas:", len(ref), "| diferencia máxima (MPa):", float(d.max()),
      "| filas con diferencia > 1e-5:", int((d > 1e-5).sum()))