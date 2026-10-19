import pandas as pd
from pathlib import Path
import glob
import os

def guardar_tsv(archivo_df, ruta, nombre):

    archivo_df.to_csv(
        ruta / nombre,
        sep="\t",
        index=False
    )

def revisar_reinos(archivo_ocurrencia):
    df = pd.read_csv(archivo_ocurrencia, sep="\t", low_memory=False)

    resumen_reinos = (
        df["kingdom"]
        .value_counts(dropna=False)
        .reset_index()
    )

    resumen_reinos.columns = [
        "kingdom",
        "numero_ocurrencias"
    ]

    del df

    return resumen_reinos

#carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/tsv_completos_final")
#archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_completo*.tsv"))

carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/data_tsv")
archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_tot_*.tsv"))

print("Ocurrencias:", archivo_ocurrencia)

resumen_total = []

for archivo in archivo_ocurrencia:

    info = revisar_reinos(archivo)

    resumen_total.append(info)

    print(info)

resumen_total = pd.concat(resumen_total, axis=0, ignore_index=True,)

resumen_total = (
    resumen_total
    .groupby("kingdom", dropna=False)["numero_ocurrencias"]
    .sum()
    .reset_index()
)

print(resumen_total)

guardar_tsv(resumen_total, carpeta_tsv_completo, "resumen_informacion_reinos.tsv")












