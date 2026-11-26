import re
import numpy as np
import pandas as pd

# Posición de cada columna en la tabla cruda y una palabra clave que debe
# aparecer en su nombre (así detectamos si el archivo cambia de estructura).
POS = {
    "mezcla_etiqueta": (0, "Mix-ID"),
    "cemento": (1, "Cement Amount"),
    "cemento_grado_MPa": (3, "Cement Grade"),
    "humo_silice": (4, "Silica Fume"),
    "ceniza": (5, "Flayash"),
    "caliza": (7, "Limestone"),
    "cuarzo": (8, "Quartzpowder"),
    "vidrio": (9, "Glass powder"),
    "cascarilla_arroz": (10, "Rice husk"),
    "metacaolin": (11, "Metakaolin"),
    "ggbfs": (12, "GGBFS"),
    "escoria": (13, "Slag Amount"),
    "nano_caco3": (15, "Nano-CaCO3"),
    "nano_al2o3": (16, "Nano-Al2O3"),
    "nano_tio2": (17, "Nano-TiO2"),
    "nanosilice": (18, "Nano Silica"),
    "filler": (19, "Filler"),
    "arena": (21, "Sand | Amount"),
    "arena_max_mm": (23, "Max Size"),
    "fibra_tipo": (24, "Fiber | Type"),
    "fibra_kg_m3": (25, "Fiber | Amount"),
    "fibra_largo_mm": (26, "Length"),
    "fibra_diam_mm": (27, "Diameter"),
    "fibra_resist_MPa": (28, "Tensile Strength"),
    "fibra2_kg_m3": (31, "Synergetic Fiber | Amount"),
    "agua": (36, "Water | Amount"),
    "sp": (38, "Superplasticizer | Amount"),
    "curado_txt": (39, "Curing"),
    "curado_T_C": (40, "Temperature"),
    "curado_humedad_pct": (41, "Humidity"),
    "curado_presion_txt": (42, "Pressure"),
    "probeta_txt": (46, "Specimen"),
    "norma_txt": (47, "Testing Standard"),
}
EDADES = {48: (1, "1-day"), 49: (3, "3-Day"), 50: (7, "7-Day"), 51: (14, "14-Day"),
          52: (21, "21 days"), 53: (28, "28-Day"), 54: (56, "56-Day"), 55: (90, "90-Day")}

NUMERICAS = ["cemento", "cemento_grado_MPa", "humo_silice", "ceniza", "caliza", "cuarzo",
             "vidrio", "cascarilla_arroz", "metacaolin", "ggbfs", "escoria", "nano_caco3",
             "nano_al2o3", "nano_tio2", "nanosilice", "filler", "arena", "arena_max_mm",
             "fibra_kg_m3", "fibra_largo_mm", "fibra_diam_mm", "fibra_resist_MPa",
             "fibra2_kg_m3", "agua", "sp", "curado_T_C", "curado_humedad_pct"]
MASAS = ["cemento", "humo_silice", "ceniza", "caliza", "cuarzo", "vidrio", "cascarilla_arroz",
         "metacaolin", "ggbfs", "escoria", "nano_caco3", "nano_al2o3", "nano_tio2",
         "nanosilice", "filler", "arena", "fibra_kg_m3", "agua", "sp"]


def _col(df, nombre):
    i, clave = POS[nombre]
    c = df.columns[i]
    assert clave in c, f"Columna {i} inesperada: {c!r} no contiene {clave!r}"
    return df[c]


def a_numero(s):
    """Convierte a número. Si algo falla, quita espacios invisibles y reintenta.
    Lo que sigue sin ser número queda vacío (nunca se inventa un valor)."""
    directo = pd.to_numeric(s, errors="coerce")
    texto = s.astype("string").str.replace(r"[\s\u202f\u00a0\u200b]", "", regex=True)
    return directo.fillna(pd.to_numeric(texto, errors="coerce"))


def _limpio(s):
    return s.astype("string").str.split().str.join(" ").str.lower()


def _pais(s):
    p = s.astype("string").str.strip()
    canon = p.groupby(p.str.lower()).agg(lambda x: x.value_counts().index[0])
    return p.str.lower().map(canon)


def _familia_curado(t):
    if pd.isna(t):
        return pd.NA
    if "autoclave" in t:
        return "autoclave"
    if any(k in t for k in ("steam", "heat", "hot", "warm", "oven", "treated")):
        return "termico"
    if any(k in t for k in ("standard", "normal", "air", "moist", "water", "stnadrad")):
        return "ambiente"
    m = re.search(r"(\d+)\s*o\s*c\b", t)
    if m:
        return "termico" if int(m.group(1)) >= 40 else "ambiente"
    return "sin_clasificar"


def _clase_fibra(t):
    if pd.isna(t):
        return "sin_fibra"
    if any(k in t for k in ("steel", "seel", "tyre")):
        return "acero"
    if re.search(r"\b(pe|pva|pp)\b|polyethylene|polypropylene", t):
        return "sintetica"
    if "glass" in t:
        return "vidrio"
    if "carbon" in t:
        return "carbono"
    if any(k in t for k in ("twisted", "straight", "hooked", "corrugated")):
        return "acero_inferida"
    return "dudosa"


def _probeta(t):
    """Devuelve (forma, a_mm, h_mm): a = lado o diámetro, h = altura o largo."""
    if pd.isna(t):
        return (pd.NA, np.nan, np.nan)
    n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t)]
    if "cylind" in t or t.startswith("c:"):
        return ("cilindro", n[0], n[-1]) if n else ("cilindro", np.nan, np.nan)
    if not n:
        return ("cubo" if "cube" in t else "otra", np.nan, np.nan)
    if len(n) >= 3:
        if len(set(n[:3])) == 1:
            return ("cubo", n[0], n[0])
        return ("prisma", min(n[:3]), max(n[:3]))
    return ("otra", n[0], n[-1])


def _norma(t):
    if pd.isna(t):
        return pd.NA
    s = t.replace(" ", "")
    if "c109" in s:
        return "ASTM C109"
    if "c39" in s:
        return "ASTM C39"
    if "196" in s:
        return "EN 196-1"
    if "gb" in s:
        return "GB (China)"
    if "12390" in s:
        return "EN 12390"
    if "1881" in s:
        return "BS 1881"
    return "otra"


def limpiar_unsw(df):
    """Tabla limpia (una fila por mezcla, sin borrar filas, sin imputar)."""
    out = pd.DataFrame(index=df.index)
    out["fila_excel"] = df["fila_excel"]

    ref = df[next(c for c in df.columns if "Research paper reference" in c)]
    out["estudio_id"] = pd.to_numeric(ref.astype("string").str.extract(r"Ref-(\d+)")[0]).astype("Int64")
    out["pais"] = _pais(df[next(c for c in df.columns if "Country of Origin" in c)])
    out["anio"] = pd.to_numeric(df[next(c for c in df.columns if "Year of Publish" in c)],
                                errors="coerce").astype("Int64")
    out["mezcla_etiqueta"] = _col(df, "mezcla_etiqueta").astype("string").str.strip()

    for n in NUMERICAS:
        out[n] = a_numero(_col(df, n))
    out["escoria_total"] = out["ggbfs"].fillna(0) + out["escoria"].fillna(0)

    tipo = _limpio(_col(df, "fibra_tipo"))
    out["tiene_fibra"] = tipo.notna().to_numpy()
    clase = tipo.map(_clase_fibra).astype("string")
    out["fibra_inferida"] = (clase == "acero_inferida").to_numpy()
    out["fibra_clase"] = clase.replace("acero_inferida", "acero")

    out["curado_familia"] = _limpio(_col(df, "curado_txt")).map(_familia_curado).astype("string")
    pres = (_col(df, "curado_presion_txt").astype("string")
            .str.extract(r"(\d+(?:[.,]\d+)?)")[0].str.replace(",", ".", regex=False))
    out["curado_presion_MPa"] = pd.to_numeric(pres, errors="coerce")

    pr = pd.DataFrame(_limpio(_col(df, "probeta_txt")).map(_probeta).tolist(),
                      columns=["forma", "a", "h"], index=df.index)
    out["probeta_forma"] = pr["forma"].astype("string")
    out["probeta_a_mm"] = pr["a"].astype(float)
    out["probeta_h_mm"] = pr["h"].astype(float)
    out["norma_familia"] = _limpio(_col(df, "norma_txt")).map(_norma).astype("string")

    for pos, (dias, clave) in EDADES.items():
        c = df.columns[pos]
        assert clave in c, f"Columna {pos} inesperada: {c!r}"
        out[f"cs_{dias}d"] = a_numero(df[c])

    out["sin_arena"] = (out["arena"] == 0).to_numpy()
    out["masa_total_kg_m3"] = out[MASAS].sum(axis=1, min_count=1)
    out["marca_masa_atipica"] = ((out["masa_total_kg_m3"] < 2000)
                                 | (out["masa_total_kg_m3"] > 2800)).to_numpy()

    meta = [df.columns[0], "fila_excel"] + [c for c in df.columns if "Research Paper Details" in c]
    huella = pd.util.hash_pandas_object(df.drop(columns=meta), index=False)
    out["duplicado_exacto"] = huella.duplicated().to_numpy()
    return out