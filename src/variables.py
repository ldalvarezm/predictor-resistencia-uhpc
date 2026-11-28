import pandas as pd

# Ligante = cemento + adiciones cementantes. Cuarzo, caliza y relleno se
# tratan como inertes (criterio, no dato).
ADIC_LIGANTE = ["humo_silice", "ceniza", "escoria_total", "metacaolin",
                "cascarilla_arroz", "vidrio", "nanosilice"]
PUZ_OTRAS = ["metacaolin", "cascarilla_arroz", "vidrio", "nanosilice"]
FINOS_OTROS = ["caliza", "cuarzo", "filler", "nano_caco3", "nano_al2o3", "nano_tio2"]

# Umbrales de las marcas (convenciones propias; no salen del dataset).
UMBRAL_AL_ALTO = 0.30
MIN_MEZCLAS_ESTUDIO = 5
FRACCION_ESTUDIO_ATIPICO = 0.5
DIAM_ACERO_DUDOSO_MM = 0.1
DIAM_CUALQUIER_DUDOSO_MM = 0.005

GRUPO_FIBRA = {"acero": "acero", "sintetica": "no_acero", "vidrio": "no_acero",
               "carbono": "no_acero", "sin_fibra": "sin_fibra"}


def agregar_variables(lim):
    """Añade razones, fracciones y marcas a la tabla limpia.
    Solo usa variables de entrada: no lee ninguna columna cs_*."""
    v = lim.copy()

    lig = v["cemento"] + v[ADIC_LIGANTE].sum(axis=1)
    v["ligante"] = lig
    v["a_l"] = v["agua"] / lig
    v["f_humo_silice"] = v["humo_silice"] / lig
    v["f_ceniza"] = v["ceniza"] / lig
    v["f_escoria"] = v["escoria_total"] / lig
    v["f_otras_puzolanas"] = v[PUZ_OTRAS].sum(axis=1) / lig
    v["f_finos_otros"] = v[FINOS_OTROS].sum(axis=1) / lig
    v["arena_lig"] = v["arena"] / lig
    v["sp_pct_ligante"] = 100 * v["sp"] / lig

    v["fibra_grupo"] = v["fibra_clase"].astype("string").map(GRUPO_FIBRA).astype("string")
    v["fibra_lig"] = v["fibra_kg_m3"].where(v["tiene_fibra"], 0.0) / lig
    v["fibra_aspecto"] = v["fibra_largo_mm"] / v["fibra_diam_mm"].where(v["fibra_diam_mm"] > 0)

    v["a_l_alto"] = (v["a_l"] > UMBRAL_AL_ALTO).fillna(False).astype(bool).to_numpy()

    est = v.groupby("estudio_id")["marca_masa_atipica"].agg(["size", "mean"])
    marcados = est[(est["size"] >= MIN_MEZCLAS_ESTUDIO)
                   & (est["mean"] > FRACCION_ESTUDIO_ATIPICO)].index
    v["estudio_masa_atipica"] = v["estudio_id"].isin(marcados).to_numpy()

    d = v["fibra_diam_mm"].astype(float)
    acero = (v["fibra_clase"] == "acero").fillna(False).astype(bool)
    dudosa = (acero & (d < DIAM_ACERO_DUDOSO_MM)) | (d < DIAM_CUALQUIER_DUDOSO_MM)
    v["fibra_diam_dudosa"] = dudosa.fillna(False).astype(bool).to_numpy()
    return v