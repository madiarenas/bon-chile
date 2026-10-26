import pandas as pd
from pathlib import Path
from rapidfuzz import process, fuzz

def limpiar(texto):

    if pd.isna(texto):
        return ""

    texto = str(texto).lower().strip()
    texto = texto.translate(str.maketrans("áéíóúüñ", "aeiouun"))

    for palabra in [
        "provincia del",
        "provincia de",
        "provincia",
        "province",
        "region of",
        "region del",
        "region de",
        "region"
    ]:
        texto = texto.replace(palabra, "")

    texto = texto.replace(
        "metropolitana de santiago",
        "metropolitana"
    )

    return " ".join(texto.split())

def preparar_codigo(columna, digitos):
    return (
        pd.to_numeric(columna, errors="coerce")
        .astype("Int64").astype("string").str.zfill(digitos)
    )

def son_diferentes(texto_gbif, lugares_geo):

    # Si no encontramos el nombre administrativo, no descartamos
    if lugares_geo.empty:
        return False

    texto_gbif = limpiar(texto_gbif)
    texto_geo = limpiar(lugares_geo.iloc[0])

    # Si falta información, no descartamos
    if texto_gbif == "" or texto_geo == "":
        return False

    # Solo indicar diferencia si la similitud es baja
    return fuzz.ratio(texto_gbif, texto_geo) < 90

gbif_ruta = Path('/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/EBVs/ej_completo_final_tsv/df_ocurrencias_completo1.tsv') #archivo con las ocurrencias sin coordenadas
geoname_ruta = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/chile_geonames_repetida.tsv")
geoname_salida = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates")

admin2_ruta = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/admin2_chile.xlsx")
admin1_ruta = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/admin1_chile.xlsx")
admin3_ruta = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/comunas_codigos.xlsx")

admin1 = pd.read_excel(admin1_ruta)
admin2 = pd.read_excel(admin2_ruta)
admin3 = pd.read_excel(admin3_ruta)
#print(admin1)

columnas = ["locality",
  "verbatimLocality",
  "municipality",
  "island",
  "county",
  "stateProvince"] #lista en orden de busqueda de lugar

columnas_geonames = ["name", "asciiname", "alternatenames"]

# revisar que columnas existen #OJO AL HACER read_csv automaticamente se le asigna un indice que es el que se usa más adelante. 
gbif = pd.read_csv(gbif_ruta, sep="\t") #hace lista de las columnas
geoname_archivo = pd.read_csv(geoname_ruta, sep="\t")

admin1["region"] = preparar_codigo(admin1["region"], 2)
admin2["region"] = preparar_codigo(admin2["region"], 2)
admin2["provincia"] = preparar_codigo(admin2["provincia"], 3)
admin3["codigo_comuna"] = preparar_codigo(admin3["codigo_comuna"], 5)

geoname_archivo["admin1_code"] = preparar_codigo(geoname_archivo["admin1_code"], 2)
geoname_archivo["admin2_code"] = preparar_codigo(geoname_archivo["admin2_code"], 3)
geoname_archivo["admin3_code"] = preparar_codigo(geoname_archivo["admin3_code"], 5)

# Comparar y copiar coordenadas como números, no como textos.
for col in ["latitude", "longitude"]:
    geoname_archivo[col] = pd.to_numeric(geoname_archivo[col], errors="coerce")
for col in ["decimalLatitude", "decimalLongitude"]:
    gbif[col] = pd.to_numeric(gbif[col], errors="coerce")

#print(geoname_archivo.columns.tolist())

columnas_revisar = []# estas seran las columnas a revisar finalmente para asignar coordenadas

for col in columnas:
    if col in gbif.columns:
        columnas_revisar.append(col)

#print(columnas_revisar)

#Añade columnas nuevas con estos valores
gbif["geoname"] = False # indica si fue utilizado geoname
gbif["gbif_columna_usada"] = None #indica cuál columna se utilizo para buscar en geoname
gbif["gbif_texto"] = None #indica que texto se utilizo para buscar el lugar en geoname
gbif["geoname_lugar"] = None #nombre que encuentra geoname
gbif["geoname_region"] = None #region del lugar que encontro geoname
gbif["repetida"] = None

# Preparar nombres de GeoNames y conservar su fila original
nombres_geo = [] #lista de los nombres existentes
filas_geo = [] #asocia nombre al indice de chile_geonames

for lugar in geoname_archivo.index:

    for nombre in columnas_geonames:

        texto = geoname_archivo.loc[lugar, nombre]

        if pd.isna(texto):
            continue

        # Los nombres alternativos están separados por comas
        if nombre == "alternatenames":
            opciones = texto.split(",")
        else:
            opciones = [texto]

        for opcion in opciones:
            if opcion.strip():
                nombres_geo.append(opcion.strip())
                filas_geo.append(lugar) #agrega los indices ya agregados antes por read_csv

for i in gbif.index:

    encontrado = False

    for c in columnas_revisar:

        #encontrado = False

        info = gbif.loc[i, c]

        if pd.isna(info) or info.strip() == "":
            continue #busca en la siguiente columna

        nombres = gbif.loc[i, c].split(",")
        textos = []

        for t in nombres:
            textos.append(t)

        for texto in textos:

            resultado = process.extractOne(
                texto.strip(), #elimina espacios al principio y final
                nombres_geo, 
                scorer = fuzz.ratio, 
                processor = str.lower, 
                score_cutoff = 90
            )

            if resultado is not None:
                #print(resultado)
                nombre_encontrado, similitud, posicion = resultado

                lugar = filas_geo[posicion]

                if geoname_archivo.loc[lugar, "repetida"] == "no":

                    lat = geoname_archivo.loc[lugar, "latitude"]
                    lon = geoname_archivo.loc[lugar, "longitude"]

                    # Revisar coordenadas
                    if pd.isna(lat) or pd.isna(lon) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
                        encontrado = True
                        break

                    # Obtener los códigos administrativos del lugar
                    codigo_comuna = geoname_archivo.loc[lugar, "admin3_code"]
                    codigo_provincia = geoname_archivo.loc[lugar, "admin2_code"]
                    codigo_region = geoname_archivo.loc[lugar, "admin1_code"]

                    # Obtener nombre de comuna
                    comuna = admin3.loc[
                        admin3["codigo_comuna"] == codigo_comuna,
                        "nombre_comuna"
                    ]

                    # Obtener nombre de provincia
                    provincia = admin2.loc[
                        (admin2["provincia"] == codigo_provincia) &
                        (admin2["region"] == codigo_region),
                        "nombre1"
                    ]

                    # Obtener nombre de región
                    region = admin1.loc[
                        admin1["region"] == codigo_region,
                        "nombre_1"
                    ]

                    # Revisar si existe alguna contradicción
                    if (
                        son_diferentes(gbif.loc[i, "municipality"], comuna)
                        or son_diferentes(gbif.loc[i, "county"], provincia)
                        or son_diferentes(gbif.loc[i, "stateProvince"], region)
                    ):
                        encontrado = True
                        break

                    # Si no hay diferencias, asignar las coordenadas
                    gbif.loc[i, "geoname"] = True
                    gbif.loc[i, "gbif_columna_usada"] = c
                    gbif.loc[i, "gbif_texto"] = texto
                    gbif.loc[i, "geoname_lugar"] = nombre_encontrado
                    gbif.loc[i, "geoname_region"] = codigo_region
                    gbif.loc[i, "decimalLatitude"] = lat
                    gbif.loc[i, "decimalLongitude"] = lon
                    gbif.loc[i, "repetida"] = "no"

                #############

                if geoname_archivo.loc[lugar, "repetida"] != "no":

                    id_repetido = geoname_archivo.loc[lugar, "id_repetido"]

                    candidatos = geoname_archivo[
                        geoname_archivo["id_repetido"] == id_repetido
                    ]

                    validos = []

                    # Revisar cada candidato
                    for j in candidatos.index:

                        codigo_comuna = geoname_archivo.loc[j, "admin3_code"]
                        
                        # Obtener nombre de la provincia
                        comuna = admin3.loc[
                            (admin3["codigo_comuna"] == codigo_comuna),
                            "nombre_comuna"
                        ]

                        #if comuna.empty or pd.isna(gbif.loc[i, "municipality"]):

                        if (comuna.empty or limpiar(comuna.iloc[0]) == "" or limpiar(gbif.loc[i, "municipality"]) == ""):

                            codigo_provincia = geoname_archivo.loc[j, "admin2_code"]

                            # Obtener nombre de la provincia
                            provincia = admin2.loc[
                                (admin2["provincia"] == codigo_provincia),
                                "nombre1"
                            ]

                            # Si falta información, no podemos comprobar
                            #if provincia.empty or pd.isna(gbif.loc[i, "county"]):
                            if (provincia.empty or limpiar(provincia.iloc[0]) == "" or limpiar(gbif.loc[i, "county"]) == ""):
                                #aqui se revisa las regiodes y luego hace continue
                                codigo_region = geoname_archivo.loc[j, "admin1_code"]

                                # Obtener nombre de la provincia
                                region = admin1.loc[
                                    (admin1["region"] == codigo_region),
                                    "nombre_1"
                                ]

                                #if region.empty or pd.isna(gbif.loc[i, "stateProvince"]):
                                if (region.empty or limpiar(region.iloc[0]) == "" or limpiar(gbif.loc[i, "stateProvince"]) == ""):
                                    continue

                                #aqui lo mismo que esta aca pero con regionmes
                                similitud_region = fuzz.partial_ratio(
                                    limpiar(gbif.loc[i, "stateProvince"]),
                                    limpiar(region.iloc[0])
                                )

                                # Deben coincidir ambas
                                if similitud_region >= 80:
                                    print("ENCONTRO!")
                                    print(j)
                                    validos.append(j)
                                

                                continue #o sea se salta el resto de la revisión de las provincias

                            # Comparar provincia
                            similitud_provincia = fuzz.partial_ratio(
                                limpiar(gbif.loc[i, "county"]),
                                limpiar(provincia.iloc[0])
                            )

                            # Deben coincidir ambas
                            if similitud_provincia >= 80:
                                print("ENCONTRO!")
                                print(j)
                                validos.append(j)

                            continue

                        # Comparar comuna
                        similitud_comuna = fuzz.partial_ratio(
                            limpiar(gbif.loc[i, "municipality"]),
                            limpiar(comuna.iloc[0])
                        )

                        # Deben coincidir ambas
                        if similitud_comuna>= 80:
                            print("ENCONTRO!")
                            print(j)
                            validos.append(j)

                    # Comprobar cuántas coordenadas distintas quedaron
                    
                    if len(validos) == 1:
                        print("VALIDO")
                        print(validos)

                        lugar_valido = validos[0]  # Índice de geonames_chile_repetidos del único valido 

                        gbif.loc[i, "geoname"] = True
                        gbif.loc[i, "gbif_columna_usada"] = c
                        gbif.loc[i, "gbif_texto"] = texto
                        gbif.loc[i, "geoname_lugar"] = geoname_archivo.loc[lugar_valido, "name"]
                        gbif.loc[i, "geoname_region"] = geoname_archivo.loc[lugar_valido, "admin1_code"]

                        gbif.loc[i, "decimalLatitude"] = geoname_archivo.loc[lugar_valido, "latitude"]
                        gbif.loc[i, "decimalLongitude"] = geoname_archivo.loc[lugar_valido, "longitude"]

                        gbif.loc[i, "repetida"] = geoname_archivo.loc[lugar_valido, "repetida"] + " resuelto por lugar"

                    # Revisar si hay candidatos válidos
                    elif len(validos) > 1:
                        # Obtener las coordenadas de todos los candidatos válidos
                        coordenadas = geoname_archivo.loc[
                            validos, ["latitude", "longitude"]
                        ].drop_duplicates()

                        # Si todos tienen las mismas coordenadas
                        if len(coordenadas) == 1 and coordenadas.notna().all().all():

                            lugar_valido = validos[0]

                            gbif.loc[i, "geoname"] = True
                            gbif.loc[i, "gbif_columna_usada"] = c
                            gbif.loc[i, "gbif_texto"] = texto
                            gbif.loc[i, "geoname_lugar"] = geoname_archivo.loc[lugar_valido, "name"]
                            gbif.loc[i, "geoname_region"] = geoname_archivo.loc[lugar_valido, "admin1_code"]

                            gbif.loc[i, "decimalLatitude"] = geoname_archivo.loc[lugar_valido, "latitude"]
                            gbif.loc[i, "decimalLongitude"] = geoname_archivo.loc[lugar_valido, "longitude"]

                            gbif.loc[i, "repetida"] = geoname_archivo.loc[lugar_valido, "repetida"] + " resuelto por igualdad"

                            print("VALIDO:", validos)

                        else:
                            print("NO VALIDO: coordenadas diferentes")

                ############

                encontrado = True #si no encuentra ninguno válido entre las posibilidades, se descarta la coordenada de esa ocurrencia y se continua con la siguiente. 
                break 

        if encontrado:
            break




print(gbif[0:100])

gbif.to_csv(
        geoname_salida / "geoname_revisado_plantae.tsv",
        sep="\t",
        index=False
    )
