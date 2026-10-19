import pandas as pd
import json
from pathlib import Path

def columnas_padre_null(df_revision): #funcion busca columnas padre sin hijos que este como columna vacía

    columnas_eliminar = []

    for columna in df_revision: #esto es equivalente a for columna in df_revision.columns: automaticamnete itera por las columnas
        #print(columna)
        for otra_columna in df_revision:
            if otra_columna.startswith(columna + "."):
                #print("mala columna", columna)
                if columna not in columnas_eliminar:
                    if df_revision[columna].isna().all(): #Que la columna efectivamente este completamente vacía, porque podría ser que tenga un valor importante
                        columnas_eliminar.append(columna)

    for c in columnas_eliminar:
        #print("eliminada!", c)
        df_revision = df_revision.drop(columns = c)

    return df_revision

def concat_df(lista_df):

    df = pd.concat( 
        lista_df,
        axis=0,
        ignore_index=True,
    )

    df = columnas_padre_null(df)

    return df

def guardar_tsv(archivo_df, ruta, nombre):

    archivo_df.to_csv(
        ruta / nombre,
        sep="\t",
        index=False
    )

carpeta_tsv_final = Path("/home/magdalena.arenas/Desktop/data_tsv") #Aqui se guardan los archivos tsv armados
carpeta_principal = Path("/home/magdalena.arenas/Desktop/v2/results") #esta es la carpeta que tiene los archivos que se revisan
carpetas_merged = list(carpeta_principal.rglob("merged.json"))
#HAY QUE GUARDAR ESTA LISTA YA QUE TIENE EL ORDEN!


print("Total especies encontradas:", len(carpetas_merged))
#print(carpetas_merged)

num_especies = 500 #numero de especies por archivo grande .tsv
contador = 0 #numero de archivo generandose pafra una carpeta, en 0 se reinicia
contador_tsv_finales = 0 #total de archivos que van hechos
num_revision_total = 0 #total de especies que van revisados

list_profile_coverage = []
#list_normalizada_cov_dec = []
list_datasets = []
list_taxonomic_coverage = []
list_ocurrencias = []

#***************************
#Revisar si es que existe la lista de rutas 
#***************************
existe_carpeta_rutas = list(carpeta_tsv_final.rglob("rutas.txt")) #busca en la carpeta final un archivo llamado "rutas.txt"

if existe_carpeta_rutas == []:

    # Archivo donde guardar las rutas
    archivo_rutas = carpeta_tsv_final / "rutas.txt"  
  
    archivo = open(archivo_rutas, "w") 

    for ruta in carpetas_merged:
        archivo.write(str(ruta) + "\n")

else:
    
    archivo_rutas = existe_carpeta_rutas[0]

    carpetas_merged = []

    archivo = open(archivo_rutas, "r")

    for linea in archivo:

        linea_limpia = linea.strip()

        if linea_limpia != "":
            ruta = Path(linea_limpia)
            carpetas_merged.append(ruta)

    print("Existe una carpeta con las rutas, comienza por: ", carpetas_merged[0])

archivo.close()
#***************************
#Revisar si es que existen archivos previos ya realizados 
#***************************


archivos_existentes = list(carpeta_tsv_final.glob("df_ocurrencias_*.tsv")) 

numeros = []
num_final_archivo = 0

for archivo in archivos_existentes:
    #print("existe", archivo)
    numero = int(archivo.stem.split("_")[-1])
    numeros.append(numero)

print("Numeros de archivos ya existentes: ", numeros)

if numeros != []:
    num_final_archivo = max(numeros)

contador_tsv_finales = num_final_archivo #actualización del valor final, este es el ultimo archivo que se hizo
num_revision_total = num_final_archivo * num_especies #esta es la especie en la que va, por lo que debe continuar desde ese punto
inicio_revision = num_revision_total # este es un numero fijo para poner en el for al inicio de la revision de especies

print("Numero especie por la que se comienza:", inicio_revision)
print("Ultimo archivo hecho (parten desde 1, si es 0 no hay archivos creados): ", num_final_archivo)

#como puedo buscar los archivos y obtener solo los numeros y comenzar desde el más bajo de todos?
#luego comenzar desde el item mas bajo + 1 y seguir


#***************************
#Armar los DataFrames
#***************************

for archivo in carpetas_merged[inicio_revision:]: 

    print("Revisando especie:", num_revision_total) #la carpeta su indice comienza en 0, pero en el numero de especies sera desde 1 hasta el finalx
    num_revision_total += 1

    if contador == num_especies:
        contador_tsv_finales += 1
        df_profile_coverage_tot = concat_df(list_profile_coverage)
        #df_normalizada_cov_dec_tot = concat_df(list_normalizada_cov_dec)
        df_datasets_tot = concat_df(list_datasets)
        df_taxonomic_coverage_tot = concat_df(list_taxonomic_coverage)
        df_ocurrencias_tot = concat_df(list_ocurrencias)

        guardar_tsv(df_profile_coverage_tot, carpeta_tsv_final, f"df_profile_coverage_tot_{contador_tsv_finales}.tsv")
        #guardar_tsv(df_normalizada_cov_dec_tot , carpeta_tsv_final, f"df_normalizada_cov_dec_tot{contador_tsv_finales}.tsv")
        guardar_tsv(df_datasets_tot , carpeta_tsv_final, f"df_datasets_tot_{contador_tsv_finales}.tsv")
        guardar_tsv(df_taxonomic_coverage_tot, carpeta_tsv_final, f"df_taxonomic_coverage_tot_{contador_tsv_finales}.tsv")
        guardar_tsv(df_ocurrencias_tot, carpeta_tsv_final, f"df_ocurrencias_tot_{contador_tsv_finales}.tsv")

        #se reinicia 
        contador = 0

        list_profile_coverage = []
        list_normalizada_cov_dec = []
        list_datasets = []
        list_taxonomic_coverage = []
        list_ocurrencias = []



    contador += 1

    #def eliminar_col_taxonomic(df_revision):
    json_original = open(archivo) #Abrir el archivo actual merge
    datos = json.load(json_original) #datos es un diccionario
    json_original.close()

    #print(type(datos))

    #************************
    #Creación diccionarios 
    #************************

    #TODOS ESTOS SON DICCIONARIOS
    species_key =  datos.get("speciesKey") #estos son diccionarios
    canonical_name = datos.get("canonicalName")




    #SI ESTO NO EXISTE TAL VEZ ES EL MEDIO RPOBLEMA Y EL MEJOR NO CONSIDERAR EL DATO!!!!


    ocurrencias = datos.get("occurrences") or []
    profile_data = datos.get("profile") or {}
    cobertura = datos.get("coverage") or {}

    datasets_declared = cobertura.get("datasetDeclaredCoverage") or {}

    datasets_final = (datasets_declared.get("datasets") or cobertura.get("datasets") or [])
    #if datasets_declared != {}:
        #datasets_final = datasets_declared.get("datasets") or []
    #else:
        #datasets_final = cobertura.get("datasets") or [] #este es el que se va a utilizar para realizar la base de datos llamada datasets (la de la figura 1 del doc "json_to_tsv")

    #datasets_final = datasets_declared.get("datasets") or []#BORRAR, NO USAR, ANTIGUA VERSION, pero a veces datasets no esta en datasetDeclaredCoverage


    datasets_sin_taxonomic = []

    if datasets_final != []: # Arma tabla con datasets sin la parte de taxonomic
    
        for dataset in datasets_final:
            
            if isinstance(dataset, dict) and dataset != {}: #The isinstance() function returns True if the specified object is of the specified type, otherwise False.
                # el isinstance()  no permita que sea null o nan el objeto, solo diccionario 
                
                dataset_copia = dataset.copy() # se copia la fila del dataset 
                dataset_copia.pop("taxonomicCoverage", None) #se elimina la sección del taxonomic coverage
                datasets_sin_taxonomic.append(dataset_copia) # esto arma el diccionario sin esa sección de taxonomic coverage

    #Ambos dataset_final y datasets_sin_taxonomic son listas de diccionarios

    #datasets_con_taxonomic = datasets_final.copy() #Esta lista tendra los datasets y los TaxonomicCoverage
    #datasets_final.pop("TaxonomicCoverage")

    #FIN DE LOS DICCIONARIOS, PERO ASI SE LLAMABAN

    #************************
    #Tabla 1: Profile + occurrenceCoverage + datasetDeclaredCoverage
    #************************

    #Tabla profile + coverage, pero coverage solamente occurrenceCoverage

    #tabla_coverage_oc = datos["coverage"]["occurrenceCoverage"]
    #tabla_coverage_oc = cobertura.get("occurrenceCoverage") or {}
    #normalizada_cov_oc = pd.json_normalize(tabla_coverage_oc) #esta función genera un DataFrame

    normalizada_cov_oc = pd.json_normalize(cobertura) # incluye occurrenceCoverage + datasetDeclaredCoverage
    df_profile = pd.DataFrame([profile_data]) #aquí se transforma en un dataframe, y profile_data ya se revisa que sea {} o un diccionario no vacío


    columnas_repetidas = df_profile.columns.intersection(normalizada_cov_oc.columns)

    for columna in columnas_repetidas:

        valor_profile = df_profile[columna].iloc[0] #entrega valor en la primera fila .iloc[0] funciona bien porque solo hay 1 fila
        valor_coverage = normalizada_cov_oc[columna].iloc[0]

        if str(valor_profile) != str(valor_coverage):
            print(
                f"La columna {columna} tiene valores diferentes: "
                f"profile={valor_profile}, coverage={valor_coverage}"
            )

    normalizada_cov_oc = normalizada_cov_oc.drop(columns=columnas_repetidas)

    #df_profile = columnas_padre_null(df_profile)
    #normalizada_cov_oc = columnas_padre_null(normalizada_cov_oc)

    df_profile_coverage = pd.concat(
        [df_profile, normalizada_cov_oc], 
        axis=1 
        # el axis 1 significa que se unan en la misma fila
    ) 

    if len(df_profile_coverage.columns) != 0:
        if "canonicalName" not in df_profile_coverage.columns:
            df_profile_coverage.insert(0, "canonicalName", canonical_name)
        if "speciesKey" not in df_profile_coverage.columns:
            df_profile_coverage.insert(0, "speciesKey", species_key)

    if "datasets" in df_profile_coverage.columns:
        df_profile_coverage = df_profile_coverage.drop(columns=["datasets"])
    elif "datasetDeclaredCoverage.datasets" in df_profile_coverage.columns:
        df_profile_coverage = df_profile_coverage.drop(columns=["datasetDeclaredCoverage.datasets"])



    #Hasta este punto según las pruebas realizadas se logra crear el dataframe de una especie Tabla profile + coverage, pero coverage solamente occurrenceCoverage

    #************************
    #Tabla 2: datasetDeclaredCoverage
    #************************

    #Data set declared coverage

    #tabla_coverage_dec = datos["coverage"]["datasetDeclaredCoverage"]

    #tabla_coverage_dec = cobertura.get("datasetDeclaredCoverage") or {}
    #df_normalizada_cov_dec = pd.json_normalize(datasets_declared) #esta función genera un DataFrame 

    #if "datasets" in df_normalizada_cov_dec.columns:
        #df_normalizada_cov_dec = df_normalizada_cov_dec.drop(columns=["datasets"]) #asi elimino la columna datasets, que de hecho no tiene cada dataset ya que normalize trata diferente a las listas que los diccionarios. 


    #df_profile_coverage = pd.concat(
    #    [df_profile_coverage, df_normalizada_cov_dec],
    #    axis=1
    #)


    #FORMA ANTIGUA DE INSERTAR 2 COLUMNAS, PERO SOLO SIRVE SI ES UNA SOLA FILA
    #df_sepecies_key = pd.DataFrame({"speciesKey": [species_key]}) #[] parece que indica que es la columna de una fila
    #df_canon_name = pd.DataFrame({"canonicalName": [canonical_name]})

    #df_coverage_dec = pd.concat(
        #[df_sepecies_key, df_canon_name, normalizada_cov_dec],
        #axis=1 # el axis 1 significa que se unan en la misma fila
    #) 

    #NUEVA FORMA DE INSERTAR COLUMNAS Y COPIAR EL MISMO VALOR EN TODAS LAS FILAS
    #df.insert(posicion, "nombre_columna", valor)

    """ #ya no es necesario agregar estas coñumnas ya que se unira a la otra tabla
    if len(df_normalizada_cov_dec.columns) != 0:
        if "canonicalName" not in df_normalizada_cov_dec.columns:
            df_normalizada_cov_dec.insert(0, "canonicalName", canonical_name)
        if "speciesKey" not in df_normalizada_cov_dec.columns:
            df_normalizada_cov_dec.insert(0, "speciesKey", species_key)
    """

    #hasta aqui se realiza correctamente  Data set declared coverage

    #************************
    #Tabla 3: datasets
    #************************

    # Desde aquí se hara la tabla de los datasets

    df_datasets = pd.json_normalize(datasets_sin_taxonomic) #asi hago con una lista de jsons un data frame, cada uno se vuelve una fila, y no incluye columnas extras de la taxonomía que falla
    df_datasets = columnas_padre_null(df_datasets) #con esto se limpia las columnas extra erroneas, hay que hacer este paso con todas las tablas 

    if len(df_datasets.columns) != 0:
        if "canonicalName" not in df_datasets.columns:
            df_datasets.insert(0, "canonicalName", canonical_name) #con esto se copia el mismo valor en toda la columna en la pos 0, y ahi mismo se inserta la columna en pos 0
        if "speciesKey" not in df_datasets.columns:
            df_datasets.insert(0, "speciesKey", species_key)


    #Hasta este punto se logra realizar la tabla de los datasets correctamente según las pruebas realizadas

    #************************
    #Tabla 4: TaxonomicCoverage
    #************************

    #Realizar tabla del TaxonomicCoverage
    #taxonomic = datasets_final["TaxonomicCoverage"]
    #df_datasets = pd.json_normalize(taxonomic)

    lista_tablas_taxonomic = []
    #print(datasets_final)

    for data in datasets_final: #esto se trabaja con el df que tiene la información taxonómica

        if isinstance(data, dict) and data != {}: #asegurarme que el diccionario no esté vacío
            dataset_key = data.get("datasetKey")
            taxa = data.get("taxonomicCoverage") or [] 
            data_taxo = pd.json_normalize(taxa) #Las columnas no comienzan con taxonomicCoverage ya que se llama a los que hay dentro de la lista
            
            if len(data_taxo.columns) != 0:
                if "datasetKey" not in data_taxo.columns:
                    data_taxo.insert(0, "datasetKey", dataset_key)
                lista_tablas_taxonomic.append(data_taxo) #o sea que se agrega solo cuando no está vacía


    if len(lista_tablas_taxonomic) != 0: 

        df_taxonomic_coverage = pd.concat( #si no tenía nada en taxonomic Coverage ([]) no aparecera ninguna fila con ese datasetKey
            lista_tablas_taxonomic,
            axis=0,
            ignore_index=True,
        )

    elif len(lista_tablas_taxonomic) == 0:
        df_taxonomic_coverage = pd.DataFrame()

    if len(df_taxonomic_coverage.columns) != 0:
        if "canonicalName" not in df_taxonomic_coverage.columns:
            df_taxonomic_coverage.insert(0, "canonicalName", canonical_name) #con esto se copia el mismo valor en toda la columna en la pos 0, y ahi mismo se inserta la columna en pos 0
        if "speciesKey" not in df_taxonomic_coverage.columns:
            df_taxonomic_coverage.insert(0, "speciesKey", species_key)


    #print(df_taxonomic_coverage)

    #Fin tabla del TaxonomicCoverage

    #************************
    #Tabla 5: Occurrences
    #************************

    #Realizar tabla Occurrences

    df_ocurrencias = pd.json_normalize(ocurrencias)

    if len(df_ocurrencias.columns) != 0:
        if "canonicalName" not in df_ocurrencias.columns:
                df_ocurrencias.insert(0, "canonicalName", canonical_name)

        if "speciesKey" not in df_ocurrencias.columns:
            df_ocurrencias.insert(0, "speciesKey", species_key)

    #print(df_ocurrencias.columns)
    #print(df_ocurrencias)
    #************************
    #Asegurarme que "speciesKey" tenga el mismo formato para todos
    #************************

    tablas = [df_profile_coverage, df_datasets, df_taxonomic_coverage, df_ocurrencias]

    for df in tablas:
        if "speciesKey" in df.columns:
            df["speciesKey"] = df["speciesKey"].astype("string") #todos como string para poder hacer merge de las tablas si es que lo requiero

    #************************
    #Transformación de dataframe a tsv y csv
    #************************
    #Transoformación de dataframes en csv y tsv 

    # Evitar que las tablas sin información conserven una fila vacía.

    if df_profile_coverage.empty:
        df_profile_coverage = pd.DataFrame()

    if df_datasets.empty:
        df_datasets = pd.DataFrame()

    if df_taxonomic_coverage.empty:
        df_taxonomic_coverage = pd.DataFrame()

    if df_ocurrencias.empty:
        df_ocurrencias = pd.DataFrame()


    list_profile_coverage.append(df_profile_coverage)
    #list_normalizada_cov_dec.append(df_normalizada_cov_dec)
    list_datasets.append(df_datasets)
    list_taxonomic_coverage.append(df_taxonomic_coverage)
    list_ocurrencias.append(df_ocurrencias)

if contador != 0: #esto significa que quedaron df por guardarse en un archivo .tsv
        contador_tsv_finales += 1
        df_profile_coverage_tot = concat_df(list_profile_coverage) # ahora esta tabla tiene a df_normalizada_cov_dec_tot dentro
        #df_normalizada_cov_dec_tot = concat_df(list_normalizada_cov_dec) 
        df_datasets_tot = concat_df(list_datasets)
        df_taxonomic_coverage_tot = concat_df(list_taxonomic_coverage)
        df_ocurrencias_tot = concat_df(list_ocurrencias)

        guardar_tsv(df_profile_coverage_tot, carpeta_tsv_final, f"df_profile_coverage_tot_{contador_tsv_finales}.tsv") # ahora este .tsv tiene a df_normalizada_cov_dec_tot dentro
        #guardar_tsv(df_normalizada_cov_dec_tot , carpeta_tsv_final, f"df_profile_coverage_tot{contador_tsv_finales}.tsv")
        guardar_tsv(df_datasets_tot , carpeta_tsv_final, f"df_datasets_tot_{contador_tsv_finales}.tsv")
        guardar_tsv(df_taxonomic_coverage_tot, carpeta_tsv_final, f"df_taxonomic_coverage_tot_{contador_tsv_finales}.tsv")
        guardar_tsv(df_ocurrencias_tot, carpeta_tsv_final, f"df_ocurrencias_tot_{contador_tsv_finales}.tsv")

    
"""
df_profile_coverage.to_csv("profile_cov_prueba1.tsv", sep="\t", index=False)
df_normalizada_cov_dec.to_csv("normalizada_cov_dec_prueba1.tsv", sep="\t", index=False)
df_datasets.to_csv("datasets_prueba1.tsv", sep="\t", index=False)
df_taxonomic_coverage.to_csv("taxonomic_cov_prueba1.tsv", sep="\t", index=False)
df_ocurrencias.to_csv("occurrences_prueba1.tsv", sep="\t", index=False)

df_profile_coverage.to_csv("profile_cov_prueba1.csv", index=False)
df_normalizada_cov_dec.to_csv("normalizada_cov_dec_prueba1.csv", index=False)
df_datasets.to_csv("datasets_prueba1.csv", index=False)
df_taxonomic_coverage.to_csv("taxonomic_cov_prueba1.csv", index=False)
df_ocurrencias.to_csv("occurrences_prueba1.csv", index=False)
"""
#Hasta aquí se forman correctamente las tablas junto con las columnas, pero si es que las columnas por las que llamo existen. 


#algo que se podría hacer es hacer un for el cual vaya revisando especie por especie, que antes del for esten definidas las 5 tablas 
# y que se le vayan agregando las filas de cada tabla de las especies y si aparecen nuevas columnas agregarlas tambien y para 
# las que no tienen esa columna ponerles nan
















