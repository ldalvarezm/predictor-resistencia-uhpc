"""Prueba de la app sin abrir el navegador (streamlit.testing.v1.AppTest)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from streamlit.testing.v1 import AppTest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.app_core import advertencias, predecir_booster  # noqa: E402

RUTA = str(RAIZ / "app" / "streamlit_app.py")
meta = json.loads((RAIZ / "models" / "xgb_app_meta.json").read_text(encoding="utf-8"))
rangos = json.loads((RAIZ / "models" / "app_rangos.json").read_text(encoding="utf-8"))
booster = xgb.Booster()
booster.load_model(str(RAIZ / "models" / "xgb_app.json"))

BASE = {"cemento": 800.0, "humo_silice": 200.0, "ceniza": 0.0, "escoria": 0.0,
        "otras_puzolanas": 0.0, "finos_inertes": 200.0, "arena": 1000.0, "agua": 180.0,
        "aditivo": 30.0, "fibra_tipo": "acero", "fibra_kg_m3": 156.0, "fibra_largo_mm": 13.0,
        "fibra_diam_mm": 0.2, "fibra_resist_MPa": 2500.0, "curado_familia": "ambiente",
        "curado_T_C": 20.0, "curado_humedad_pct": np.nan, "curado_presion_MPa": np.nan,
        "probeta_forma": "cubo", "probeta_a_mm": 50.0, "probeta_h_mm": 50.0, "edad_d": 28.0}


def directo(**cambios):
    e = pd.DataFrame([dict(BASE, **cambios)])
    return float(predecir_booster(booster, e, meta["columnas"])[0]), advertencias(e, rangos, meta["columnas"])[0]


def nueva():
    at = AppTest.from_file(RUTA, default_timeout=60)
    at.run()
    return at


fallos = []


def comprobar(nombre, condicion, detalle=""):
    print(("OK    " if condicion else "FALLA ") + nombre + (f" | {detalle}" if detalle else ""))
    if not condicion:
        fallos.append(nombre)


# 1. Valores iniciales
at = nueva()
p0, av0 = directo()
comprobar("1. sin excepciones", len(at.exception) == 0, [x.value for x in at.exception])
comprobar("1. predicción igual a la directa", abs(at.session_state["_pred"] - p0) < 1e-9,
          f"app {at.session_state['_pred']:.6f} | directa {p0:.6f}")
comprobar("1. cero advertencias y un mensaje de éxito",
          len(at.warning) == 0 and len(av0) == 0 and len(at.success) == 1)
print("      Predicción mostrada:", at.metric[0].value)

# 2. Sin fibras
at = nueva()
at.selectbox(key="fibra_tipo").select("Sin fibras")
at.run()
p2, _ = directo(fibra_tipo="sin_fibra", fibra_kg_m3=np.nan, fibra_largo_mm=np.nan,
                fibra_diam_mm=np.nan, fibra_resist_MPa=np.nan)
etq = {m.label: m.value for m in at.metric}
comprobar("2. sin excepciones", len(at.exception) == 0, [x.value for x in at.exception])
comprobar("2. predicción igual a la directa", abs(at.session_state["_pred"] - p2) < 1e-9,
          f"app {at.session_state['_pred']:.6f} | directa {p2:.6f}")
comprobar("2. fibra/ligante = 0.000", etq.get("Fibra/ligante") == "0.000", etq.get("Fibra/ligante"))

# 3. Mezcla extrema
at = nueva()
for clave, valor in [("cemento", 600.0), ("humo_silice", 0.0), ("finos_inertes", 0.0), ("arena", 1800.0),
                     ("agua", 300.0), ("aditivo", 20.0), ("fibra_kg_acero", 300.0), ("edad_d", 120.0)]:
    at.number_input(key=clave).set_value(valor)
at.selectbox(key="curado_familia").select("Autoclave")
at.run()
p3, av3 = directo(cemento=600.0, humo_silice=0.0, finos_inertes=0.0, arena=1800.0, agua=300.0,
                  aditivo=20.0, fibra_kg_m3=300.0, curado_familia="autoclave", curado_T_C=210.0,
                  curado_presion_MPa=2.0, edad_d=120.0)
comprobar("3. sin excepciones", len(at.exception) == 0, [x.value for x in at.exception])
comprobar("3. predicción igual a la directa", abs(at.session_state["_pred"] - p3) < 1e-9,
          f"app {at.session_state['_pred']:.6f} | directa {p3:.6f}")
comprobar("3. exactamente 5 advertencias", len(at.warning) == 5 and len(av3) == 5,
          f"app {len(at.warning)} | directa {len(av3)}")

# 4. Ligante igual a cero
at = nueva()
at.number_input(key="cemento").set_value(0.0)
at.number_input(key="humo_silice").set_value(0.0)
at.run()
comprobar("4. un error y sin excepción", len(at.error) == 1 and len(at.exception) == 0,
          f"errores {len(at.error)} | excepciones {len(at.exception)}")

# 5. Referencia y diferencia
at = nueva()
at.button(key="guardar_ref").click()
at.run()
at.number_input(key="cemento").set_value(700.0)
at.run()
p5, _ = directo(cemento=700.0)
esperado = f"{p5 - p0:+.0f} MPa"
etq = {m.label: m.value for m in at.metric}
comprobar("5. sin excepciones", len(at.exception) == 0, [x.value for x in at.exception])
comprobar("5. diferencia respecto de la referencia", etq.get("Diferencia respecto de la referencia") == esperado,
          f"app {etq.get('Diferencia respecto de la referencia')} | esperado {esperado}")

# 6. Etiqueta de masa y aviso de poca fiabilidad
at = nueva()
etq = {m.label: m.value for m in at.metric}
comprobar("6. masa total con la unidad en la etiqueta", etq.get("Masa total (kg/m³)") == "2566",
          etq.get("Masa total (kg/m³)"))
comprobar("6. sin aviso de poca fiabilidad con los valores iniciales",
          not any("poco fiable" in c.value for c in at.caption))

# 7. Agua 301: advertencia con tres decimales y aviso de poca fiabilidad
at = nueva()
at.number_input(key="agua").set_value(301.0)
at.run()
comprobar("7. una advertencia con a/l 0.301 y aviso de poca fiabilidad",
          len(at.warning) == 1 and "0.301" in at.warning[0].value
          and any("poco fiable" in c.value for c in at.caption),
          at.warning[0].value if len(at.warning) else "sin advertencias")
print("\nRESULTADO:", "todo correcto" if not fallos else f"fallaron {len(fallos)}: {fallos}")
sys.exit(1 if fallos else 0)