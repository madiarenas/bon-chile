import pandas as pd
from pathlib import Path
import glob
import os
import math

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

def union_ocurrencias(archivos_ocurrencias, inicio, final, ruta, nombre):

    lista_ocurrencias1 = []

    for archivo1 in archivos_ocurrencias[inicio:final]:
        

        df1 = pd.read_csv(archivo1, sep="\t",low_memory=False)
        lista_ocurrencias1.append(df1)

    df_ocurrencias_tot1 = concat_df(lista_ocurrencias1)
    del lista_ocurrencias1
    guardar_tsv(df_ocurrencias_tot1, ruta, nombre)
    del df_ocurrencias_tot1
    del df1

carpeta_tsv_final = Path("/home/magdalena.arenas/Desktop/data_tsv")
carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/tsv_completos_final")

archivos_ocurrencias = glob.glob(os.path.join(carpeta_tsv_final, "df_ocurrencias_tot_*.tsv"))
print("Ocurrencias:", len(archivos_ocurrencias))

print("existen las carpetas de data: ", carpeta_tsv_final.exists())
print("existe la carpeta donde guardas los tsv completos finales: ", carpeta_tsv_completo.exists())

# Archivo donde guardar las rutas en el que se hicieron los archivos con ocurrencias
archivo_rutas = carpeta_tsv_completo / "rutas_ocurrencias.txt"  

archivo = open(archivo_rutas, "w") 

for ruta in archivos_ocurrencias:
    archivo.write(str(ruta) + "\n")

archivo.close()

divisiones = 6
num_archivos = math.ceil(len(archivos_ocurrencias)/divisiones)
begin = 0
num = 1

for i in range(divisiones):
    union_ocurrencias(archivos_ocurrencias, begin, begin + num_archivos, carpeta_tsv_completo, f"df_ocurrencias_completo{num}.tsv")
    begin += num_archivos
    num += 1






