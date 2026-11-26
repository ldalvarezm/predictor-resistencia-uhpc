from pathlib import Path
import pandas as pd


def ruta_unsw(raiz_raw):
    """Busca el archivo principal de UNSW dentro de data/raw."""
    return next(Path(raiz_raw).rglob("UHPC Dataset*.xlsx"))


def nombre_hoja(ruta):
    """Devuelve el nombre de la pestaña principal."""
    hojas = pd.ExcelFile(ruta, engine="calamine").sheet_names
    return next(h for h in hojas if "UHPC Dataset" in h)


def cargar_unsw(raiz_raw):
    """Lee UNSW sin limpiar nada: arma los nombres desde las 3 filas de
    encabezado, rellena hacia abajo la referencia del estudio (celdas
    combinadas) y los demás campos de 'Research Paper Details' solo dentro
    de su propio estudio, y añade 'fila_excel' para rastrear cada fila."""
    ruta = ruta_unsw(raiz_raw)
    bruto = pd.read_excel(ruta, sheet_name=nombre_hoja(ruta),
                          header=None, engine="calamine")

    n0 = bruto.iloc[0].ffill()
    n1 = bruto.iloc[1].ffill()
    n2 = bruto.iloc[2]
    cols = []
    for i, (a, b, c) in enumerate(zip(n0, n1, n2)):
        partes = [" ".join(str(x).split()) for x in (a, b, c) if pd.notna(x)]
        cols.append(f"{i:02d} " + " | ".join(partes))

    df = bruto.iloc[3:].reset_index(drop=True)
    df.columns = cols

    cols_estudio = [c for c in cols if "Research Paper Details" in c]
    col_ref = next(c for c in cols_estudio if "Research paper reference" in c)
    df[col_ref] = df[col_ref].ffill()
    otros = [c for c in cols_estudio if c != col_ref]
    df[otros] = df.groupby(col_ref, sort=False)[otros].ffill()

    df["fila_excel"] = df.index + 4
    return df