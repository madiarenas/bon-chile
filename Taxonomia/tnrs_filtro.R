# Instalar una sola vez, si hace falta:
# install.packages(c("worrms", "dplyr"))

library(worrms)
library(dplyr)

# La ruta del archivo TSV
archivo <- "/home/magdalena.arenas/Desktop/tsv_completos_final/ocurrencias_plantae_datos1/ocurrencias_plantae.tsv"

# Leer el archivo TSV
ocurrencias_plantae <- read.delim(
  archivo,
  sep = "\t",
  stringsAsFactors = FALSE,
  check.names = FALSE,
  fileEncoding = "UTF-8-BOM"
)

# Revisar que existan las columnas necesarias
if (!all(c("species", "phylum") %in% names(ocurrencias_plantae))) {
  stop("No encuentro la columna 'species' o 'phylum'.")
}

# Filos que se revisan con TNRS y que excluiremos de esta consulta
filos_tnrs <- c(
  "Tracheophyta",
  "Bryophyta",
  "Marchantiophyta",
  "Anthocerotophyta"
)

# Seleccionar las ocurrencias de los otros filos
filos <- trimws(as.character(ocurrencias_plantae$phylum))
usar_worms <- !(filos %in% filos_tnrs)

# Obtener species solamente de las ocurrencias seleccionadas
especies <- trimws(
  as.character(ocurrencias_plantae$species[usar_worms])
)

# Obtener nombres únicos, excluyendo vacíos y NA de la consulta
especies <- unique(especies[!is.na(especies) & especies != ""])

# Mostrar el resumen
cat("Ocurrencias de Plantae:", nrow(ocurrencias_plantae), "\n")
cat("Ocurrencias para WoRMS:", sum(usar_worms), "\n")
cat("Ocurrencias fuera de esta consulta:", sum(!usar_worms), "\n")
cat("Nombres distintos que se consultarán:", length(especies), "\n")

if (length(especies) == 0) {
  stop("No se encontraron nombres en 'species' para consultar con WoRMS.")
}

# Dividir todos los nombres en lotes de hasta 50
lotes <- split(especies, ceiling(seq_along(especies) / 50))

# Aquí iremos guardando las respuestas
tablas <- list()

# Consultar WoRMS (requiere conexión a internet)
for (b in seq_along(lotes)) {
  
  lote <- lotes[[b]]
  message("Consultando lote ", b, " de ", length(lotes))
  
  respuesta <- wm_records_taxamatch(
    name = lote,
    marine_only = FALSE,
    timeout = 60
  )
  
  # Comprobar que haya una respuesta por cada nombre consultado
  stopifnot(
    is.list(respuesta),
    !is.data.frame(respuesta),
    length(respuesta) == length(lote)
  )
  
  for (i in seq_along(lote)) {
    
    x <- respuesta[[i]]
    n_candidatos <- if (is.data.frame(x)) nrow(x) else 0L
    
    # Conservar también los nombres sin coincidencias
    if (length(x) == 0L || (is.data.frame(x) && nrow(x) == 0L)) {
      x <- data.frame(
        scientificname = NA_character_,
        match_type = NA_character_,
        status = NA_character_,
        valid_name = NA_character_
      )
    }
    
    stopifnot(is.data.frame(x))
    
    # Agregar el nombre que enviamos y cuántos candidatos encontró
    x$nombre_consultado <- lote[i]
    x$n_candidatos <- n_candidatos
    
    tablas[[length(tablas) + 1L]] <- x
  }
  
  Sys.sleep(0.5)
}

# Juntar las respuestas en un solo data frame
resultado_worms <- bind_rows(tablas) %>%
  select(
    nombre_consultado,
    n_candidatos,
    scientificname,
    match_type,
    status,
    valid_name,
    everything()
  ) %>%
  as.data.frame()

# Guardar el resultado en la misma carpeta que el archivo original
salida <- file.path(
  dirname(archivo),
  "matching_worms_algas.tsv"
)

write.table(
  resultado_worms,
  salida,
  sep = "\t",
  row.names = FALSE,
  quote = TRUE,
  na = "",
  fileEncoding = "UTF-8"
)

cat("Resultados guardados en:", salida, "\n")

# Abrir en RStudio los resultados
View(resultado_worms)
