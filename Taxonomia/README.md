# Taxonomía

Esta carpeta contiene el script utilizado para revisar los nombres científicos asociados a las ocurrencias, comparándolos con una referencia taxonómica disponible a través de GBIF.

## `NOMBRE_DEL_SCRIPT.R`

**Objetivo:** Revisar la consistencia de los nombres científicos de las ocurrencias del reino Plantae, comparándolos con GBIF Backbone Taxonomy y, cuando no existe una coincidencia exacta, con Encyclopedia of Life (EOL).

**Descripción:** El script extrae los nombres únicos de la columna `species`, los consulta en GBIF con el paquete `rgbif` según su rango (especie o género) y busca en EOL, con el paquete `taxize`, los nombres que no obtuvieron una coincidencia exacta. Genera una tabla con una fila por cada nombre consultado. 

### Archivo de entrada

Se necesita un solo archivo, `ocurrencias_plantae.tsv`, con las ocurrencias del reino Plantae.

| Columna requerida | Descripción |
|---|---|
| `species` | Nombre científico de cada ocurrencia. Los nombres que contienen un espacio se consultan como especie y los demás como género. |

### Variables importantes

| Variable | Descripción |
|---|---|
| `archivo` | Ruta al archivo de entrada `ocurrencias_plantae.tsv`. |
| `catalogo` | Clave de la referencia taxonómica utilizada. Por defecto corresponde a GBIF Backbone Taxonomy (`d7dddbf4-2cf0-4f39-9b2a-bb099caae36c`). Para utilizar Catalogue of Life Extended Release se debe indicar `7ddf754f-d193-4cc9-b351-99906754a03b`. |
| `columnas` | Lista de las columnas de la respuesta de `rgbif` que se conservan en el resultado. |
| `salida` | Ruta del archivo de salida, en la misma carpeta que el archivo de entrada. |

### Archivo de salida

El script genera `revision_rgbif_species.tsv` en la misma carpeta que el archivo de entrada, con una fila por cada nombre consultado.

| Columna | Descripción |
|---|---|
| `verbatim_name` | Nombre consultado, tal como aparece en la columna `species`. |
| `scientificName`, `acceptedScientificName` | Nombre encontrado en la referencia taxonómica y nombre aceptado. |
| `rank`, `status` | Rango y estado taxonómico del nombre encontrado. |
| `matchType`, `confidence` | Tipo de coincidencia (por ejemplo, `EXACT` o `HIGHERRANK`) y nivel de confianza entregado por GBIF. |
| `kingdom`, `phylum`, `class`, `order`, `family`, `genus`, `species` | Clasificación taxonómica del nombre encontrado. |
| `usageKey`, `acceptedUsageKey` | Identificadores del nombre encontrado y del nombre aceptado en la referencia taxonómica. |
| `taxon_identified` | `TRUE` si el nombre se consultó como especie y se identificó como tal, mediante una coincidencia exacta en GBIF o mediante EOL. |
| `EOL_name`, `EOL_rank`, `EOL_page_id` | Nombre, rango e identificador de la página de EOL, para los nombres encontrados en esa fuente. |
| `identification_source` | `GBIF` si la coincidencia fue exacta o `EOL` si el nombre se encontró en la segunda consulta. Queda vacía si no se identificó en ninguna. |

### Funciones principales

- `name_backbone_checklist()`, del paquete `rgbif`, compara los nombres con la referencia taxonómica indicada en `catalogo`, considerando el rango de cada nombre.
- `buscar_eol(nombre, rango)` busca un nombre en EOL y lo acepta solo si la búsqueda exacta entrega una única página que contiene el mismo nombre con el mismo rango taxonómico.
