# Geoname Coordenadas 

Esta carpeta contiene los scripts utilizados para asociar ocurrencias que no tienen coordenadas, con coordenadas que se pueden asociar a la descripción del lugar geográfico en el cual fueron documentadas 

### Archivos de salida

| Archivo | Contenido |
|---|---|
| `chile_geonames_repetida.tsv` | Todos los registros originales con las columnas adicionales `repetida` e `id_repetido`. |
| `chile_geonames_promediado.tsv` | Los registros clasificados como `no`, `si` o `provincia_distinta`, junto con una fila `promediada` por cada grupo de registros clasificados como `duplicada` que comparte nombre, región, provincia y comuna. |

En cada fila `promediada`, la latitud y la longitud corresponden a la media de las filas del grupo. El campo `geonameid` queda vacío y los identificadores de origen se guardan en `geonameids_originales`, separados por comas. También se reúnen los nombres alternativos. Los demás campos se toman de la primera fila del grupo.

Ambos archivos de salida se guardan con columnas separadas por tabulaciones.

## Archivos

### revision_chile_geonames.csv

Este archivo contiene la información del lugar, nombre, región, provincia, comuna junto a las coordenadas de Chile. 

Se descargó CL.zip desde: https://download.geonames.org/export/dump/

### Tablas administrativas utilizadas por `geoname_analisis.py`

Estas tres planillas permiten asociar los códigos administrativos de GeoNames con los nombres de regiones, provincias y comunas de Chile. El script compara los nombres obtenidos con la información disponible en cada ocurrencia de GBIF.

| Archivo | Cómo se relaciona con GeoNames | Campo de GBIF para comparar | Fuente de los datos |
|---|---|---|---|
| `admin1_chile.xlsx` | Se busca `admin1_code` en la columna `region` del Excel. La columna `nombre_1` entrega el nombre de la región. | `stateProvince` | [GeoNames – admin1CodesASCII.txt](https://download.geonames.org/export/dump/admin1CodesASCII.txt), registros de Chile (`CL`). |
| `admin2_chile.xlsx` | Las columnas `region` y `provincia` del Excel corresponden a `admin1_code` y `admin2_code`, respectivamente. La columna `nombre1` entrega el nombre de la provincia. | `county` | [GeoNames – admin2Codes.txt](https://download.geonames.org/export/dump/admin2Codes.txt), registros de Chile (`CL`). |
| `comunas_codigos.xlsx` | Se busca `admin3_code` en la columna `codigo_comuna` del Excel. La columna `nombre_comuna` entrega el nombre de la comuna. | `municipality` | [SUBDERE – Códigos Únicos Territoriales, planilla CUT_2018_v04.xls](https://www.subdere.gov.cl/documentacion/c%C3%B3digos-%C3%BAnicos-territoriales-actualizados-al-06-de-septiembre-2018). |

Para comparar los códigos, el script los expresa con dos dígitos para la región, tres para la provincia y cinco para la comuna, conservando los ceros iniciales. Por ejemplo, el código comunal `01101` corresponde a Iquique.

## `revision_chile_geonames.py`

**Objetivo:** Identificar nombres de lugares repetidos en GeoNames de Chile y calcular coordenadas promedio para los registros que comparten nombre, región, provincia y comuna, pero tienen coordenadas distintas.

**Descripción:** El script compara los nombres de la columna `name` en minúsculas y sin espacios al inicio ni al final. Genera una primera tabla con todos los registros clasificados y una segunda tabla en la que reemplaza cada grupo clasificado como `duplicada` por una fila con la latitud y la longitud promedio.

### Archivo de entrada

Se necesita un solo archivo, `chile_geonames.csv`, el cual se puede descragar desde geonames.

| Columnas requeridas | Descripción |
|---|---|
| `name` | Nombre del lugar utilizado para identificar repeticiones. |
| `latitude`, `longitude` | Latitud y longitud del registro.|
| `admin1_code`, `admin2_code`, `admin3_code` | Códigos de región, provincia y comuna, respectivamente. Los tres deben estar informados para promediar un grupo. |
| `geonameid` | Identificador original del registro en GeoNames. |
| `alternatenames` | Nombres alternativos del lugar. |
| `feature_code` | Código que identifica el tipo de lugar. |

Para más información de las columnas de geoname visitar: https://download.geonames.org/export/dump/readme.txt

### Variables importantes

| Variable | Descripción |
|---|---|
| `ruta` | Ruta al archivo de entrada `chile_geonames.tsv`.|
| `codigos` | Lista de las tres columnas administrativas utilizadas para comparar y agrupar los registros. |
| `ruta_salida` | Rutas de los archivos de salida para los archivos generados. |

### Clasificación de los registros

La columna `repetida` indica cómo se relacionan el nombre, las coordenadas y los códigos administrativos de cada registro. Si una fila cumple varias condiciones, se le asigna la primera categoría que corresponda en el orden de esta tabla.

| Valor de `repetida` | Criterio |
|---|---|
| `duplicada` | El mismo nombre aparece con dos o más pares de coordenadas distintos dentro de la misma región, provincia y comuna. Los tres códigos administrativos deben estar informados. Solo estos registros se promedian.. |
| `provincia_distinta` | Dentro de una misma región, el mismo nombre presenta diferentes valores de provincia y dos o más pares de coordenadas distintos. Si una fila también cumple el criterio de `duplicada`, conserva esa clasificación. |
| `si` | El mismo nombre aparece con dos o más pares de coordenadas distintos, pero la fila no cumple los criterios de `duplicada` ni de `provincia_distinta`. |
| `no` | El nombre aparece una sola vez o aparece varias veces y todas sus filas tienen el mismo par de coordenadas. |

La columna `id_repetido` asigna un mismo identificador a todas las filas que comparten un nombre, una vez convertido a minúsculas y eliminados los espacios al inicio y al final. Si el nombre se repite, recibe un identificador incluso cuando todas sus coordenadas coinciden y `repetida` vale `no`. Si el nombre aparece una sola vez, `id_repetido` queda vacío.

## `geoname_analisis.py`

**Objetivo:** Asignar coordenadas a ocurrencias de GBIF a partir de sus descripciones de localidad y de los lugares registrados en GeoNames para Chile.

**Descripción:** El script busca un nombre de lugar en GeoNames y utiliza la comuna, provincia o región de la ocurrencia para evaluar la coincidencia. Si acepta un lugar, copia su latitud y longitud y registra cómo lo identificó. El script procesa todas las filas de entrada. Si se desea completar únicamente las ocurrencias sin coordenadas, se debe entregar una tabla previamente filtrada, ya que una coincidencia aceptada puede reemplazar coordenadas existentes.

### Archivos de entrada y variables de configuración

| Variable |Descripción |
|---|---|
| `gbif_ruta` | Ruta al archivo `.tsv` con las ocurrencias de GBIF a las que se desea asignar coordenadas. Para procesar solo ocurrencias sin coordenadas, se debe indicar la ruta a la tabla previamente filtrada. |
| `geoname_ruta` | Ruta al archivo `chile_geonames_repetida.tsv`, generado por `revision_chile_geonames.py`. El script utiliza esta tabla para buscar los lugares y obtener sus coordenadas. |
| `admin1_ruta` | Ruta al archivo `admin1_chile.xlsx`, que contiene los códigos y nombres de las regiones de Chile. |
| `admin2_ruta` | Ruta al archivo `admin2_chile.xlsx`, que contiene los códigos y nombres de las provincias de Chile y el código de la región a la que pertenece cada una. |
| `admin3_ruta` | Ruta al archivo `comunas_codigos.xlsx`, que contiene los códigos y nombres de las comunas de Chile. |
| `geoname_salida` | Ruta a la carpeta donde se desea guardar el resultado. La carpeta debe existir antes de ejecutar el script. El nombre `geoname_revisado_plantae.tsv` se agrega automáticamente. |

### Búsqueda y asignación de coordenadas

1. **Orden de búsqueda.** La variable `columnas` define el orden en que se revisan los campos de GBIF: `locality` → `verbatimLocality` → `municipality` → `island` → `county` → `stateProvince`. Se omiten los valores vacíos. Si una celda contiene varios fragmentos separados por comas, se revisan de izquierda a derecha.
2. **Coincidencia del nombre.** Para cada fragmento, el script busca la mejor coincidencia en los campos definidos en `columnas_geonames`: `name`, `asciiname` y cada nombre incluido en `alternatenames`. Compara los textos en minúsculas con `fuzz.ratio` y exige un puntaje mínimo de **90 sobre 100**.
3. **Validación del lugar.** Al encontrar el primer fragmento que alcanza ese puntaje, el script evalúa el lugar según su clasificación en `repetida`. La búsqueda de esa ocurrencia termina en ese punto, incluso si la coincidencia se descarta.

| Clasificación en GeoNames | Criterio para asignar coordenadas |
|---|---|
| `repetida = no` | La latitud y la longitud deben estar presentes y dentro de sus rangos válidos. Se comparan los nombres de comuna, provincia y región que estén disponibles en ambas fuentes. Si alguna comparación obtiene menos de 90 con `fuzz.ratio`, se descarta el lugar. Si falta información en un nivel, se continúa con los demás. |
| `repetida` distinta de `no` | Se reúnen los lugares que comparten el mismo `id_repetido`. Para cada candidato se compara primero la comuna. Si falta información para compararla, se intenta con la provincia y, si también falta, con la región. El primer nivel disponible debe alcanzar **80 sobre 100** con `fuzz.partial_ratio`. Se acepta el resultado si queda un único candidato válido o si todos los candidatos válidos tienen el mismo par de coordenadas no vacías. |

La comprobación explícita de los rangos de latitud y longitud se aplica en la rama `repetida = no`. Para un nombre repetido con un único candidato válido, el script copia directamente las coordenadas de ese candidato.

### Archivo de salida

El script genera `geoname_revisado_plantae.tsv` en la carpeta `geoname_salida`. Conserva todas las filas de entrada y escribe las coordenadas asignadas en `decimalLatitude` y `decimalLongitude`. El nombre de salida está fijado en el código. El grupo taxonómico depende de las ocurrencias incluidas en la tabla de entrada.

| Columna de seguimiento | Descripción |
|---|---|
| `geoname` | `True` si el script aceptó una coincidencia y copió las coordenadas de GeoNames. En los demás casos queda en `False`. |
| `gbif_columna_usada` | Columna de GBIF de la que se obtuvo la coincidencia, por ejemplo, `locality`. |
| `gbif_texto` | Fragmento de texto de esa columna que dio lugar a la coincidencia. |
| `geoname_lugar` | Nombre coincidente en GeoNames. Para `repetida = no` puede ser un nombre alternativo. Para nombres repetidos se guarda el valor de `name` del candidato seleccionado. |
| `geoname_region` | Código de región (`admin1_code`) del lugar seleccionado. |
| `repetida` | Guarda `no` o la categoría del candidato seguida de `resuelto por lugar` (un candidato válido) o `resuelto por igualdad` (varios candidatos con las mismas coordenadas). Queda vacía si no se aceptó una coincidencia. |

### Funciones principales

- `limpiar(texto)` estandariza los nombres administrativos antes de compararlos. Convierte el texto a minúsculas, normaliza tildes y espacios y elimina expresiones como «provincia de» o «región de».
- `preparar_codigo(columna, digitos)` estandariza los códigos administrativos y completa los ceros iniciales: dos dígitos para región, tres para provincia y cinco para comuna.
- `son_diferentes(texto_gbif, lugares_geo)` compara el nombre administrativo de GBIF con el primer nombre encontrado en la tabla de referencia. Devuelve `True` si la similitud es menor que 90 y `False` si los nombres alcanzan el umbral o falta información para compararlos.
**
