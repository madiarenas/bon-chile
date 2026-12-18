
#Armonización taxonómica utilizando backbone taxonomy disponible de GBIF
#install.packages("rgbif")

library(rgbif)
library("taxize")

#rgbif 3.9.0 o posterior
if (packageVersion("rgbif") < "3.9.0") {
  stop("Actualiza rgbif con install.packages('rgbif') y reinicia R.")
}

# tsv
archivo <- "/home/magdalena.arenas/Desktop/tsv_completos_final/ocurrencias_plantae_datos1/ocurrencias_plantae.tsv"

ocurrencias <- read.delim(
  archivo,
  sep = "\t",
  fileEncoding = "UTF-8-BOM",
  colClasses = "character",
  check.names = FALSE,
  stringsAsFactors = FALSE
)

# Comprobar que existe la columna que necesitamos
if (!"species" %in% names(ocurrencias)) { #si no existe detiene programa
  stop("El archivo no contiene una columna llamada 'species'.")
}

#species columna
especies <- unique(trimws(ocurrencias$species)) #extrae la columna species y ademas elimina espacio
especies <- especies[!is.na(especies) & especies != ""] #valores unicos de especies de las orillas

if (length(especies) == 0) {
  stop("No hay nombres disponibles en la columna 'species'.") #se detiene si no hay nombres de especies
}

cat("Nombres únicos para consultar:", length(especies), "\n") #muestra num de especies
#print(especies)

# referencia taxonómica: Catalogue of Life Extended Release
catalogo <- "d7dddbf4-2cf0-4f39-9b2a-bb099caae36c"#codigo de backbone taxonomy"7ddf754f-d193-4cc9-b351-99906754a03b" #codigo COL 

#Consultar los nombres en GBIF
# No filtramos por reino ni entregamos género o familia en esta primera prueba
rango <- ifelse(
  grepl("[[:space:]]", especies),
  "SPECIES",
  "GENUS"
) # de esta manera sera posible identificar 

# Consultar cada nombre en el rango correspondiente
resultado_completo <- name_backbone_checklist(
  name_data = especies,
  rank = rango,
  checklistKey = catalogo,
  strict = FALSE,
  verbose = FALSE
)

# tabla con las columnas más útiles
columnas <- c( #selección de columnas que queremos mantener de rgbif
  "verbatim_name",
  "scientificName",
  "acceptedScientificName",
  "rank",
  "status",
  "matchType",
  "confidence",
  "kingdom",
  "phylum",
  "class",
  "order",
  "family",
  "genus",
  "species",
  "usageKey",
  "acceptedUsageKey"
)

# Algunas columnas pueden no aparecer en todas las respuestas
resultado <- resultado_completo[
  , intersect(columnas, names(resultado_completo)), #mantiene todas las filas y busca las columnas que nos interesan
  drop = FALSE
]

#nueva seccion

# Si ninguna respuesta incluye rango, conservarlo como dato faltante
if (!"rank" %in% names(resultado)) { #si falta la columna rank, la va a agregar
  resultado$rank <- rep(NA_character_, nrow(resultado))
}

# Recuperar el rango que se consultó para cada nombre
rango_esperado <- rango[
  match(resultado$verbatim_name, especies)
]

# TRUE solo si:
#El nombre se consultó como especie.
#GBIF devolvió una especie.
#La coincidencia fue exacta.

resultado$taxon_identified <-
  rango_esperado %in% "SPECIES" &
  resultado$rank %in% "SPECIES" &
  resultado$matchType %in% "EXACT"

#NUEVA SECCION DE taxize usando EOL

# Buscar en EOL los nombres sin coincidencia exacta en GBIF
resultado$EOL_name <- NA_character_ #nuevas columnas para EOL
resultado$EOL_rank <- NA_character_
resultado$EOL_page_id <- NA_character_
resultado$identification_source <- ifelse( #Aqui se revisa si es que tiene un match anterior exacto es de gbif, sino es nan
  resultado$matchType %in% "EXACT", "GBIF", NA_character_
)

pendientes <- which(!(resultado$matchType %in% "EXACT")) #las que no consiguieron match exacto

buscar_eol <- function(nombre, rango) {
  busqueda <- taxize::eol_search(sci = nombre, exact = TRUE, #busca en eol, nombre es lo que queremos buscar verbatim_name, que sea exacto (o sea true)
                                 timeout_ms = 20000) #tiempo max de 20seg
  ids <- unique(na.omit(busqueda$pageid)) #El pageid es simplemente el número que identifica ese registro dentro de EOL
  if (length(ids) != 1) return(NULL) #debe ser una pagina de eol el que haga match
  
  datos <- taxize::eol_pages(taxonconceptID = ids[1], #buca en eol
                             taxonomy = TRUE,
                             timeout_ms = 20000)$scinames
  if (!all(c("canonicalform", "taxonrank") %in% names(datos))) {
    return(NULL)
  }
  
  coincide <- which(
    tolower(trimws(datos$canonicalform)) == tolower(trimws(nombre)) &
      toupper(trimws(datos$taxonrank)) == rango
  ) #guarda los ids de los que coindciden de la pagian de eols, parece que hay varios registros por pagina
  if (length(coincide) == 0) return(NULL)
  
  list(
    name = paste(unique(datos$canonicalform[coincide]), collapse = " | "),
    rank = rango,
    page_id = as.character(ids[1])
  ) #hace una lista de los que coincidieron, creo
}

for (i in pendientes) { #revisa una por una las especies o generos
  cat("Buscando en EOL:", resultado$verbatim_name[i], "\n")
  
  eol <- tryCatch(
    buscar_eol(resultado$verbatim_name[i], rango_esperado[i]),
    error = function(e) {
      message("Error de EOL: ", conditionMessage(e))
      NULL
    }
  )
  
  if (!is.null(eol)) {
    resultado$EOL_name[i] <- eol$name
    resultado$EOL_rank[i] <- eol$rank
    resultado$EOL_page_id[i] <- eol$page_id
    resultado$identification_source[i] <- "EOL"
    resultado$taxon_identified[i] <- rango_esperado[i] %in% "SPECIES"
  }
  
  Sys.sleep(1)
}

#Fin de seccion que usa taxize y EOL

# resultados
View(resultado)

#Contar nombres tuvieron cada tipo de coincidencia
table(resultado$matchType, useNA = "ifany")

# Guardar la revisión en la misma carpeta que el archivo original
salida <- file.path(dirname(archivo), "revision_rgbif_species.tsv")

write.table(
  resultado,
  file = salida,
  sep = "\t",
  row.names = FALSE,
  quote = TRUE,
  na = "",
  fileEncoding = "UTF-8"
)

cat("Resultado guardado en:", salida, "\n")


