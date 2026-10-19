import pandas as pd
from pathlib import Path

ruta = Path("/home/magdalena.arenas/Desktop/tsv_completos_final/ocurrencias_plantae.tsv")

df = pd.read_csv(ruta, sep= "\t", low_memory= False)

df["decimalLongitude"] = pd.to_numeric(df["decimalLongitude"], errors = "coerce")
df["decimalLatitude"] = pd.to_numeric(df["decimalLatitude"], errors = "coerce")

sin_coordenadas = df[["decimalLongitude", "decimalLatitude"]].isna().any(axis=1)

print("Total de ocurrencias:", len(df))
print("Con coordenadas:", (~sin_coordenadas).sum())
print("Sin coordenadas:", sin_coordenadas.sum())

# esto agrega la columna sin_coordenadas y pone true o false si es que falta una o ambas coordenadas
sin_coordenadas = df[
    ["decimalLongitude", "decimalLatitude"]
].isna().any(axis=1)

# la colita de chancho pide el contrario a sin_coordenadas, o sea false
df_con_coordenadas = df.loc[~sin_coordenadas]
df_sin_coordenadas = df.loc[sin_coordenadas]

# rutas oara guardar archivo
ruta_con = ruta.parent / "ocurrencias_plantae_con_coordenadas.tsv"
ruta_sin = ruta.parent / "ocurrencias_plantae_sin_coordenadas.tsv"

# Guardar archivos
df_con_coordenadas.to_csv(
    ruta_con,
    sep="\t",
    index=False
)

df_sin_coordenadas.to_csv(
    ruta_sin,
    sep="\t",
    index=False
)

# Resumen
print("Con coordenadas:", len(df_con_coordenadas))
print("Sin coordenadas:", len(df_sin_coordenadas))
print("Total:", len(df_con_coordenadas) + len(df_sin_coordenadas))

