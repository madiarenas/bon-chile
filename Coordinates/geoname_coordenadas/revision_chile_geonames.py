import pandas as pd

ruta = "/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/chile_geonames.csv"
ruta_salida = "/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/chile_geonames.csv"

# Leer archivo GeoNames
geo = pd.read_csv(
    ruta,
    sep=",",
    dtype=str,
    keep_default_na=False,
    encoding="utf-8-sig"
)

# Columnas auxiliares para comparar
geo["nombre_simple"] = geo["name"].str.strip().str.lower()

geo["coordenada"] = (
    geo["latitude"] + "," + geo["longitude"]
)

codigos = ["admin1_code", "admin2_code", "admin3_code"]


# 1. Contar coordenadas distintas para cada nombre
coordenadas_nombre = geo.groupby(
    "nombre_simple"
)["coordenada"].transform("nunique")


# 2. Contar coordenadas distintas para cada nombre y mismos admin
coordenadas_admin = geo.groupby(
    ["nombre_simple"] + codigos
)["coordenada"].transform("nunique")


# 3. Comprobar que estén los tres códigos administrativos
admin_completos = (geo[codigos] != "").all(axis=1)


# 4. Contar provincias distintas para cada nombre y región
provincias_region = geo.groupby(
    ["nombre_simple", "admin1_code"]
)["admin2_code"].transform("nunique")


# 5. Contar coordenadas distintas para cada nombre y región
coordenadas_region = geo.groupby(
    ["nombre_simple", "admin1_code"]
)["coordenada"].transform("nunique")


# 6. Crear la clasificación
geo["repetida"] = "no"

# Mismo nombre, pero distintas coordenadas
geo.loc[
    coordenadas_nombre > 1,
    "repetida"
] = "si"

# Mismo nombre y región, pero distintas provincias
# También incluye cuando una provincia está vacía
geo.loc[
    (provincias_region > 1) &
    (coordenadas_region > 1) &
    (geo["admin1_code"] != ""),
    "repetida"
] = "provincia_distinta"

# Mismo nombre y los tres admin iguales,
# pero coordenadas distintas
geo.loc[
    (coordenadas_admin > 1) & admin_completos,
    "repetida"
] = "duplicada"

# Crear un ID para cada grupo de nombres repetidos
geo["id_repetido"] = ""

repetidos = geo["nombre_simple"].duplicated(keep=False)

geo.loc[repetidos, "id_repetido"] = (
    pd.factorize(
        geo.loc[repetidos, "nombre_simple"],
        sort=True
    )[0] + 1
).astype(str)

# 7. Quitar columnas auxiliares
geo = geo.drop(columns=["nombre_simple", "coordenada"])


# 8. Guardar archivo nuevo
salida = ruta_salida.replace(".tsv", "_repetida.tsv") #nombre!!

geo.to_csv(
    salida,
    sep="\t",
    index=False,
    encoding="utf-8-sig"
)


# 9. Mostrar resultados
print("Total de registros:", len(geo))

print("\nClasificación:")
print(geo["repetida"].value_counts())

print("\nArchivo guardado en:", salida)



# 10. Separar las filas duplicadas de las demás
duplicadas = geo[geo["repetida"] == "duplicada"].copy()

resto = geo[geo["repetida"] != "duplicada"].copy()
resto["geonameids_originales"] = ""

# Convertir las coordenadas a números para calcular promedios
duplicadas["latitude"] = duplicadas["latitude"].astype(float)
duplicadas["longitude"] = duplicadas["longitude"].astype(float)

# Aquí guardaremos una fila nueva por cada grupo
filas_promedio = []

# Agrupar por mismo ID, región, provincia y comuna
for clave, grupo in duplicadas.groupby(["id_repetido"] + codigos): #groupby entrega (clave_del_grupo, dataframe_del_grupo), o sea con que se busca y el df, por eso clave, grupo

    # Tomar la primera fila como base
    nueva = grupo.iloc[0].copy()

    # Reemplazar sus coordenadas por los promedios del grupo
    nueva["latitude"] = grupo["latitude"].mean()
    nueva["longitude"] = grupo["longitude"].mean()

    # Conservar los nombres alternativos de todas las filas
    nueva["alternatenames"] = ",".join(
        grupo["alternatenames"].dropna()
    ) #la separacion entre las cosas que une es una coma

    # Registrar qué lugares originales se promediaron
    nueva["geonameids_originales"] = ",".join(grupo["geonameid"]) #la separacion entre las cosas que une es una coma

    # Si los feature_code son diferentes, juntarlos
    if grupo["feature_code"].nunique() > 1: # o sea si hay mas de un tipo de feature_code
        nueva["feature_code"] = ",".join(grupo["feature_code"])

    # La fila calculada no tiene un geonameid propio
    nueva["geonameid"] = ""

    # Identificarla como una fila promediada
    nueva["repetida"] = "promediada"

    filas_promedio.append(nueva)

# 11. Unir las filas no duplicadas con las nuevas filas promedio
geo_promediado = pd.concat(
    [resto, pd.DataFrame(filas_promedio)],
    ignore_index=True
)

# 12. Guardar en otro archivo
salida_promedio = ruta_salida.replace(".tsv", "_promediado.tsv")

geo_promediado.to_csv(
    salida_promedio,
    sep="\t",
    index=False,
    encoding="utf-8-sig"
)

print("Filas antes:", len(geo))
print("Filas después:", len(geo_promediado))
print("Grupos promediados:", len(filas_promedio))
print("Archivo guardado en:", salida_promedio)