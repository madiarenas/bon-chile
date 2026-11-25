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

def revisar_taxon(archivo_sel, taxon, columna):

    df = pd.read_csv(archivo_sel, sep="\t", low_memory=False)

    df_revisado = df[df[columna] == taxon]

    return df_revisado

carpeta_tsv_completo = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/trabajo_bon_chile/flujo_ordenado_filtro")
archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_tot_*.tsv"))
carpeta_guardar = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/trabajo_bon_chile/flujo_ordenado_filtro/final_tsv")

print("Ocurrencias:", archivo_ocurrencia)

grupo = []
nombre_taxon = "Plantae"
columna_taxonomica = "kingdom"

for archivo in archivo_ocurrencia:

    grupo_sel = revisar_taxon(archivo, nombre_taxon, columna_taxonomica)
    grupo.append(grupo_sel)

    print(grupo_sel)

grupo_total = pd.concat(grupo, axis=0, ignore_index=True,)

print(grupo_total)

nombre_archivo = f"ocurrencias_{nombre_taxon.lower().replace(' ', '_')}.tsv"
guardar_tsv(grupo_total, carpeta_guardar, nombre_archivo)

