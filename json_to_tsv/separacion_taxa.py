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

def revisar_reino(archivo_sel, reino, columna):

    df = pd.read_csv(archivo_sel, sep="\t", low_memory=False)

    df_plantae = df[df[columna] == reino]

    return df_plantae

#carpeta_tsv_completo = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/EBVs/ej_completo_final_tsv")
#archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_completo*.tsv"))

carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/data_tsv")
archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_tot_*.tsv"))

print("Ocurrencias:", archivo_ocurrencia)

plantae = []

for archivo in archivo_ocurrencia:

    plantas_sel = revisar_reino(archivo, "Aves", "class")
    plantae.append(plantas_sel)

    print(plantas_sel)

plantae_total = pd.concat(plantae, axis=0, ignore_index=True,)

print(plantae_total)

guardar_tsv(plantae_total, carpeta_tsv_completo, "ocurrencias_aves.tsv")

