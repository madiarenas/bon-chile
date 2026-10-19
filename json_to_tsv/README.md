# JSON a TSV

Este directorio contiene los scripts de Python utilizados para procesas datos de las ocurrencias de biodiversidad, desde JSON a formato TSV. 

El procesamiento incluye la conversión de archivos, generación de tablas, el análisis de los reinos taxonómicos y separación de datos según su taxonomía. 

## json_to_tsv.py

**Objetivo:** Transforma datos en formato json a .tsv. 

**Descripción:** Este script recibe el archivo merged.json de cada especie y genera 4 tablas .tsv: profile_coverage, datasets, taxonomic_coverage y ocurrencias. Los datos se procesan por lotes y el script permite retomar el procesamiento a partir de archivos generados anteriormente. 

Los datos se separan en varias tablas si es que es necesario, se puede hacer esto indicando el número de especies que se desea en cada tabla por medio de la variable **num_especies** (todas las tablas serán divididas en la misma cantidad de archivos). 

### Funciones principales

**columnas_padre_null(df_revision):** Esta función elimina columnas que están completamente vacías cuando su información está representada en columnas anidadas. 

**concat_df(lista_df):** Concatena verticalmente una lista de DataFrames (lista_df) y elimina columnas vacías redundantes mediante columnas_padre_null().

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

## union_tsv.py

**Objetivo:** Unir tablas TSV

**Descripción:** Une los archivos TSV generados previamente por json_to_tsv.py para crear tres tablas: profile_coverage, datasets y taxonomic_coverage. Cada tabla tiene la información de todos los archivos correspondientes a su categoría.

### Funciones principales

**concat_df(lista_df):** Concatena verticalmente una lista de DataFrames (lista_df) y elimina columnas vacías redundantes mediante columnas_padre_null().

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

## ocurrencias_union.py

**Objetivo:** Unir tablas .tsv de ocurrencias 

**Descripción:** Une los archivos TSV de ocurrencias generados previamente por json_to_tsv. Da la opción de unir las tablas en la cantidad de archivos deseados por medio de la variable **divisiones**. 

Para saber donde están los archivos que se usarán se debe poner la ruta en **carpeta_tsv_final** (directorio que contiene los archivos TSV de ocurrencias que se van a unir) y los archivos finales se guardan en la ruta de la variable **carpeta_tsv_completo**. 

### Funciones principales

**concat_df(lista_df):** Concatena verticalmente una lista de DataFrames (lista_df) y elimina columnas vacías redundantes mediante columnas_padre_null().

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

**union_ocurrencias(archivos_ocurrencias, inicio, final, ruta, nombre):** Lee los archivos TSV (archivos_ocurrencias) del intervalo indicado (inicio, final), concatena sus ocurrencias y guarda el resultado en un nuevo archivo TSV (ruta, nombre). Posteriormente, libera las variables utilizadas. 

## separacion_taxa.py

**Objetivo:** Generar una tabla según un grupo taxonómico

**Descripción:** Filtra los archivos TSV de ocurrencias según una categoría taxonómica determinada (reino, filo, clase, orden, familia, etc.). Permite seleccionar un taxón específico y generar un archivo TSV con todas las ocurrencias que cumplen el criterio.

**carpeta_tsv_completo:** Directorio que contiene los archivos TSV de ocurrencias y donde se guarda el resultado.

### Funciones principales:

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre)

**revisar_reino(archivo_sel, reino, columna):** Lee un archivo TSV y filtra las ocurrencias cuyo valor en la columna taxonómica seleccionada coincide con el taxón indicado. **columna** es el nombre de la columna utilizada para realizar el filtrado (kingdom, phylum, class, order, family, etc.). **reino** es el valor taxonómico que se desea seleccionar según la columna (no necesariamente será el nombre de un reino). 

## analisis_reino.py

**Descripción:** Genera una tabla resumen con todos los reinos taxonómicos presentes en los datos de ocurrencias y el número de ocurrencias correspondiente a cada uno. Guarda el resultado en formato TSV.

### Funciones principales:

**guardar_tsv(archivo_df, ruta, nombre):** Guarda un DataFrame (archivo_df) en formato .tsv se puede indicar la carpeta en la que se desea guardar (ruta) y el nombre del archivo.tsv (nombre).

**revisar_reinos(archivo_ocurrencia):** Lee un archivo TSV de ocurrencias y cuenta el número de registros correspondientes a cada reino taxonómico. 

