import pandas as pd
from pathlib import Path
import glob
import os

def concat_df(lista_df):

    df = pd.concat( 
        lista_df,
        axis=0,
        ignore_index=True,
    )

    return df

def guardar_tsv(archivo_df, ruta, nombre):

    archivo_df.to_csv(
        ruta / nombre,
        sep="\t",
        index=False
    )


lista_profiles = []
#lista_ocurrencias = []
lista_taxonomia = []
lista_datasets = []

carpeta_tsv_final = Path("/home/magdalena.arenas/Desktop/data_tsv")
carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/tsv_completos_final")

print("existen las carpetas de data: ", carpeta_tsv_final.exists())
print("existe la carpeta donde guardas los tsv completos finales: ", carpeta_tsv_completo.exists())

archivos_profile = glob.glob(os.path.join(carpeta_tsv_final, "df_profile_coverage_tot_*.tsv"))


archivos_datasets = glob.glob(os.path.join(carpeta_tsv_final, "df_datasets_tot_*.tsv"))

archivos_taxonomic = glob.glob(os.path.join(carpeta_tsv_final, "df_taxonomic_coverage_tot_*.tsv"))

#archivos_ocurrencias = glob.glob(os.path.join(carpeta_tsv_final, "df_ocurrencias_tot_*.tsv"))

print("Profile:", len(archivos_profile))
print("Datasets:", len(archivos_datasets))
print("Taxonomic:", len(archivos_taxonomic))
#print("Ocurrencias:", len(archivos_ocurrencias))

contador = 0

#for archivo1 in archivos_ocurrencias:
#    contador += 1
#    print("ocurrencia: ", contador)

#    df1 = pd.read_csv(archivo1, sep="\t",low_memory=False)
#    lista_ocurrencias.append(df1)

for archivo2 in archivos_datasets:
    contador += 1
    print("datasets: ", contador)

    df2 = pd.read_csv(archivo2, sep="\t",low_memory=False)
    lista_datasets.append(df2)

for archivo3 in archivos_profile:
    contador += 1
    print("profile: ", contador)

    df3 = pd.read_csv(archivo3, sep="\t",low_memory=False)
    lista_profiles.append(df3)

for archivo4 in archivos_taxonomic:
    contador += 1
    print("taxonomic: ", contador)

    df4 = pd.read_csv(archivo4, sep="\t",low_memory=False)
    lista_taxonomia.append(df4)


print("concatenando profile")
df_profile_coverage_tot = concat_df(lista_profiles)
print("concatenando datasets")
df_datasets_tot = concat_df(lista_datasets)
print("concatenando taxonomia")
df_taxonomic_coverage_tot = concat_df(lista_taxonomia)
#print("concatenando ocurrencias")
#df_ocurrencias_tot = concat_df(lista_ocurrencias)


guardar_tsv(df_profile_coverage_tot, carpeta_tsv_completo, "df_profile_coverage_completo.tsv")
guardar_tsv(df_datasets_tot , carpeta_tsv_completo, "df_datasets_completo.tsv")
guardar_tsv(df_taxonomic_coverage_tot, carpeta_tsv_completo, "df_taxonomic_completo.tsv")
#guardar_tsv(df_ocurrencias_tot, carpeta_tsv_completo, "df_ocurrencias_completo.tsv")





