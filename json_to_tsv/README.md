# JSON a TSV

Este directorio contiene los scripts de Python utilizados para procesas datos de las ocurrencias de biodiversidad, desde JSON a formato TSV. 

El procesamiento incluye la conversión de archivos, generación de tablas, el análisis de los reinos taxonómicos y separación de datos según su taxonomía. 

## json_to_tsv.py

**Objetivo:** Transforma datos en formato json a .tsv. 

**Descripción:** Este script recibe el archivo merged.json de cada especie y genera 4 tablas .tsv: profile_coverage, datasets, taxonomic_coverage y ocurrencias. Los datos se procesan por iteraciones y el script permite retomar el procesamiento a partir de archivos generados anteriormente. 

### Funciones principales

**columnas_padre_null(df_revision):** Esta función elimina columnas que están completamente vacías cuando su información está representada en columnas anidadas. 

**concat_df(lista_df):** Concatena verticalmente una lista de DataFrames (lista_df) y elimina columnas vacías redundantes mediante columnas_padre_null().

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

### Variables de configuración

| Variable | Descripción |
|---|---|
| `carpeta_principal` | Ruta a la carpeta de entrada. El script busca archivos llamados `merged.json` dentro de esta carpeta y sus subcarpetas. |
| `carpeta_tsv_final` | Ruta a la carpeta donde se guardan los archivos TSV y `rutas.txt`. Esta carpeta debe existir antes de ejecutar el script. |
| `num_especies` | Número máximo de especies que se procesan por iteración. El valor configurado es `500`. |

### Formato de entrada

Cada archivo `merged.json` contiene un objeto JSON con los datos de **una especie**.

| Campo | Formato y contenido |
|---|---|
| `speciesKey` | Identificador de la especie en GBIF. 
| `occurrences` | Lista de ocurrencias. Cada registro puede incluir `gbifID`, `speciesKey`, `datasetKey`, fecha, coordenadas y otros campos.|
| `profile` | Objeto con la información taxonómica de la especie, como familia, género, rango y estado taxonómico. |
| `coverage` | Objeto que contiene los resúmenes de cobertura.|

#### Ejemplo abreviado de `merged.json`

El siguiente ejemplo muestra una de las 62 ocurrencias de *Porroecia porrecta* y una selección de los campos presentes en el archivo original.

```json
{
  "speciesKey": 1028676,
  "canonicalName": "Porroecia porrecta",
  "occurrences": [
    {
      "gbifID": "5908576763",
      "speciesKey": "1028676",
      "datasetKey": "a737241d-1717-4b6d-a10a-2924974ed6d3",
      "eventDate": "1960-03-04"
    }
  ],
  "profile": {
    "family": "Halocyprididae",
    "genus": "Porroecia",
    "rank": "SPECIES"
  },
  "coverage": {
    "occurrenceCoverage": {
      "recordCount": 62
    },
    "datasetDeclaredCoverage": {
      "datasetCount": 1,
      "datasets": [
        {
          "datasetKey": "a737241d-1717-4b6d-a10a-2924974ed6d3",
          "taxonomicCoverage": [
            {
              "rankName": null,
              "rankValue": "Halocyprida",
              "commonName": null
            }
          ]
        }
      ]
    }
  }
}
```

### Archivos de salida

Por cada iteración se generan cuatro archivos TSV,`<n>` indica el número de iteración y comienza en `1`.

| Archivo | Contenido |
|---|---|
| `df_profile_coverage_tot_<n>.tsv` | Una fila por especie con información de perfil o cobertura. Reúne el perfil taxonómico y los resúmenes de cobertura. |
| `df_datasets_tot_<n>.tsv` | Información de los datasets, como el título y las coberturas geográfica y temporal declaradas. |
| `df_taxonomic_coverage_tot_<n>.tsv` | Una fila por entrada de cobertura taxonómica. El campo `datasetKey` permite identificar el dataset al que pertenece. |
| `df_ocurrencias_tot_<n>.tsv` | Una fila por ocurrencia, con los campos disponibles en el registro original. |

La columna `speciesKey` permite relacionar las ocurrencias con la tabla `profile_coverage`. La columna `datasetKey` de cada ocurrencia permite relacionarla con las tablas `datasets` y `taxonomic_coverage`.

Para mayor información sobre las columnas de GBIF: https://techdocs.gbif.org/en/data-use/download-formats

### Reanudación del procesamiento

En la primera ejecución, el script guarda el orden de los archivos de entrada en `rutas.txt`, dentro de `carpeta_tsv_final`. Al volver a ejecutarlo, utiliza esa lista y el número del último TSV de ocurrencias generado para determinar desde dónde continuar. Para retomar una ejecución, se deben conservar `rutas.txt`, las rutas de los JSON, los lotes ya generados y el mismo valor de `num_especies`.

## union_tsv.py

**Objetivo:** Unir tablas TSV

**Descripción:** Une los archivos TSV generados previamente por json_to_tsv.py para crear tres tablas: profile_coverage, datasets y taxonomic_coverage. Cada tabla tiene la información de todos los archivos correspondientes a su categoría.

### Funciones principales

**concat_df(lista_df):** Concatena verticalmente una lista de DataFrames (lista_df) y elimina columnas vacías redundantes mediante columnas_padre_null().

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

### Variables de configuración

| Variable | Descripción |
|---|---|
| `carpeta_tsv_final` | Ruta a la carpeta de entrada donde `json_to_tsv.py` guardó los TSV de cada iteración. El script busca los archivos directamente en esta carpeta. |
| `carpeta_tsv_completo` | Ruta a la carpeta de salida donde se guardan las tres tablas completas. Esta carpeta debe existir antes de ejecutar el script. |

### Archivos de entrada y salida

El script espera archivos `.tsv` con encabezados y columnas separadas por tabulaciones. En los nombres de entrada, `<n>` representa el número de iteración. Se requiere al menos un archivo de entrada por cada tipo de tabla.

| Archivos de entrada | Archivo de salida | Contenido |
|---|---|---|
| `df_profile_coverage_tot_<n>.tsv` | `df_profile_coverage_completo.tsv` | Perfiles taxonómicos y resúmenes de cobertura de las especies de todos los lotes. |
| `df_datasets_tot_<n>.tsv` | `df_datasets_completo.tsv` | Datos de los datasets de todos los lotes. Cada fila idéntica se conserva una sola vez. |
| `df_taxonomic_coverage_tot_<n>.tsv` | `df_taxonomic_completo.tsv` | Entradas de cobertura taxonómica de todas las iteraciones. Se conservan las distintas entradas asociadas a un mismo `datasetKey` y se eliminan las filas idénticas. |

## ocurrencias_union.py

**Objetivo:** Unir tablas .tsv de ocurrencias 

**Descripción:** Une los archivos TSV de ocurrencias generados previamente por json_to_tsv. Da la opción de unir las tablas en la cantidad de archivos deseados por medio de la variable **divisiones**. 

Para saber donde están los archivos que se usarán se debe poner la ruta en **carpeta_tsv_final** (directorio que contiene los archivos TSV de ocurrencias que se van a unir) y los archivos finales se guardan en la ruta de la variable **carpeta_tsv_completo**. 

### Funciones principales

**concat_df(lista_df):** Concatena verticalmente una lista de DataFrames (lista_df) y elimina columnas vacías redundantes mediante columnas_padre_null().

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

**union_ocurrencias(archivos_ocurrencias, inicio, final, ruta, nombre):** Lee los archivos TSV (archivos_ocurrencias) del intervalo indicado (inicio, final), concatena sus ocurrencias y guarda el resultado en un nuevo archivo TSV (ruta, nombre). Posteriormente, libera las variables utilizadas. 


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

    df_plantae = df[df[columna] == taxon]

    return df_plantae

#carpeta_tsv_completo = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/EBVs/ej_completo_final_tsv")
#archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_completo*.tsv"))

carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/data_tsv")
archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_tot_*.tsv"))

print("Ocurrencias:", archivo_ocurrencia)

grupo = []
nombre_taxon = "Aves"
columna_taxonomica = "class"

for archivo in archivo_ocurrencia:

    grupo_sel = revisar_taxon(archivo, nombre_taxon, columna_taxonomica)
    grupo.append(grupo_sel)

    print(grupo_sel)

grupo_total = pd.concat(grupo, axis=0, ignore_index=True,)

print(grupo_total)

guardar_tsv(grupo_total, carpeta_tsv_completo, "ocurrencias_aves.tsv")

 que opinas como lo deje
…
Sí, así funciona para cualquier taxón. Con nombre_taxon = "Aves" y columna_taxonomica = "class", el script selecciona las ocurrencias de aves en cada lote y luego las reúne en grupo_total.

Yo haría solo dos cambios pequeños:

1. Dentro de revisar_taxon(), puedes quitar el nombre df_plantae y devolver directamente las filas seleccionadas:

def revisar_taxon(archivo_sel, taxon, columna):
    df = pd.read_csv(archivo_sel, sep="\t", low_memory=False)
    return df[df[columna] == taxon]

2. En la última línea, genera el nombre del archivo a partir de nombre_taxon. Este es el cambio más importante: si mañana eliges "Plantae", tu versión actual guardaría las plantas en ocurrencias_aves.tsv y podría sobrescribir el archivo de aves.

nombre_archivo = f"ocurrencias_{nombre_taxon.lower().replace(' ', '_')}.tsv"
guardar_tsv(grupo_total, carpeta_tsv_completo, nombre_archivo)

Así, para pasar de aves a plantas, solo cambias estas dos variables y el archivo de salida se llama automáticamente ocurrencias_plantae.tsv:

nombre_taxon = "Plantae"
columna_taxonomica = "kingdom"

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

#carpeta_tsv_completo = Path("/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/EBVs/ej_completo_final_tsv")
#archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_completo*.tsv"))

carpeta_tsv_completo = Path("/home/magdalena.arenas/Desktop/data_tsv")
archivo_ocurrencia = glob.glob(os.path.join(carpeta_tsv_completo, "df_ocurrencias_tot_*.tsv"))
carpeta_guardar = Path("/home/magdalena.arenas/Desktop/data_tsv")

print("Ocurrencias:", archivo_ocurrencia)

grupo = []
nombre_taxon = "Aves"
columna_taxonomica = "class"

for archivo in archivo_ocurrencia:

    grupo_sel = revisar_taxon(archivo, nombre_taxon, columna_taxonomica)
    grupo.append(grupo_sel)

    print(grupo_sel)

grupo_total = pd.concat(grupo, axis=0, ignore_index=True,)

print(grupo_total)

nombre_archivo = f"ocurrencias_{nombre_taxon.lower().replace(' ', '_')}.tsv"
guardar_tsv(grupo_total, carpeta_guardar, nombre_archivo)

 actualicemos el readme, digamos las variables importantes funciones etc
…
## separacion_taxa.py


**Objetivo:** Generar una tabla según un grupo taxonómico


**Descripción:** Filtra los archivos TSV de ocurrencias según una categoría taxonómica determinada (reino, filo, clase, orden, familia, etc.). Permite seleccionar un taxón específico y generar un archivo TSV con todas las ocurrencias que cumplen el criterio.


**carpeta_tsv_completo:** Directorio que contiene los archivos TSV de ocurrencias y donde se guarda el resultado.


### Funciones principales:


**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)


**revisar_reino(archivo_sel, reino, columna):** Lee un archivo TSV y filtra las ocurrencias cuyo valor en la columna taxonómica seleccionada coincide con el taxón indicado. **columna** es el nombre de la columna utilizada para realizar el filtrado (kingdom, phylum, class, order, family, etc.). **reino** es el valor taxonómico que se desea seleccionar según la columna (no necesariamente será el nombre de un reino). 
 esto es lo que llevaba pero creo que hay que actualizarlo un poco

…
## `separacion_taxa.py`

**Objetivo:** Generar una tabla con las ocurrencias de un grupo taxonómico seleccionado.

**Descripción:** Filtra los archivos TSV de ocurrencias generados por `json_to_tsv.py` y reúne en un solo archivo los registros que coinciden con el taxón indicado. Por ejemplo, para seleccionar las aves, se utiliza `columna_taxonomica = "class"` y `nombre_taxon = "Aves"`.

### Variables de configuración

| Variable | Descripción |
|---|---|
| `carpeta_tsv_completo` | Carpeta de entrada que contiene los archivos TSV de ocurrencias por lote. |
| `carpeta_guardar` | Carpeta de salida donde se guarda el archivo filtrado. Debe existir antes de ejecutar el script.|
| `columna_taxonomica` | Nombre exacto de la columna que se utiliza para filtrar, por ejemplo, `kingdom`, `phylum`, `class`, `order`, `family`, `genus` o `species`. |
| `nombre_taxon` | Valor que se desea seleccionar en esa columna. Debe escribirse tal como aparece en los datos, incluidas las mayúsculas. Por ejemplo, `"Plantae"` para `kingdom` o `"Aves"` para `class`. |

### Archivos de entrada y salida

- **Entrada:** Uno o más archivos `df_ocurrencias_tot_<n>.tsv`, donde `<n>` corresponde al número de lote. Cada archivo debe tener encabezados, columnas separadas por tabulaciones y la columna indicada en `columna_taxonomica`. No es necesario que sea un solo archivo, pueden ser varios. 
- **Salida:** Un archivo `ocurrencias_<taxon>.tsv` con todas las ocurrencias seleccionadas de los distintos archivos y sus columnas originales. El nombre del taxón se convierte a minúsculas y los espacios se reemplazan por guiones bajos. Por ejemplo, `"Aves"` genera `ocurrencias_aves.tsv`.

### Funciones principales

- `revisar_taxon(archivo_sel, taxon, columna)` lee un archivo TSV y devuelve las filas cuyo valor en `columna` coincide exactamente con `taxon`.
- `guardar_tsv(archivo_df, ruta, nombre)` guarda un DataFrame en formato TSV, en la carpeta indicada por `ruta` y con el nombre definido en `nombre`.

## analisis_reino.py

**Descripción:** Genera una tabla resumen con todos los reinos taxonómicos presentes en los datos de ocurrencias y el número de ocurrencias correspondiente a cada uno. Guarda el resultado en formato TSV.

### Funciones principales:

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre).

**revisar_reinos(archivo_ocurrencia):** Lee un archivo TSV de ocurrencias y cuenta el número de registros correspondientes a cada reino taxonómico. 

