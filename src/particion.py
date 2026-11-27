import numpy as np
import pandas as pd

SEMILLA = 2026
FRACCION_PRUEBA = 0.20


def asignar_conjuntos(lim, semilla=SEMILLA, fraccion=FRACCION_PRUEBA):
    """Reserva estudios COMPLETOS para la prueba. Usa solo el tamaño de cada
    estudio (número de mezclas), nunca la resistencia."""
    ids = lim["estudio_id"].astype(int)
    tam = ids.groupby(ids).size()

    rng = np.random.default_rng(semilla)
    orden = rng.permutation(tam.index.to_numpy())

    objetivo = fraccion * len(lim)
    acumulado = 0
    prueba = []
    for e in orden:
        if acumulado >= objetivo:
            break
        prueba.append(int(e))
        acumulado += int(tam.loc[e])

    conj = pd.Series("entrenamiento", index=tam.index, name="conjunto")
    conj.loc[prueba] = "prueba"
    return conj.rename_axis("estudio_id").reset_index()