# Si todavía no has cargado tu TSV, puedes usar esta línea:
# datos <- read.delim(file.choose(), fileEncoding = "UTF-8-BOM")

# Instalar una sola vez, si hace falta:
# install.packages(c("worrms", "dplyr"))

library(worrms)
library(dplyr)

# 1. Seleccionar todo lo que no sea traqueófita ni briófita
excluir <- c(
  "Tracheophyta", "Bryophyta",
  "Marchantiophyta", "Anthocerotophyta"
)

algas <- datos[!(trimws(datos$phylum) %in% excluir), ]

# 2. Obtener nombres únicos de species, sin vacíos ni NA
nombres <- unique(trimws(as.character(algas$species)))
nombres <- nombres[!is.na(nombres) & nombres != ""]

cat("Nombres únicos que se consultarán:", length(nombres), "\n")

if (!length(nombres)) stop("No hay nombres para consultar.")

# 3. Dividir TODOS los nombres en lotes de hasta 50
lotes <- split(nombres, ceiling(seq_along(nombres) / 50))
tablas <- list()

for (b in seq_along(lotes)) {
  
  lote <- lotes[[b]]
  message("Consultando lote ", b, " de ", length(lotes))
  
  respuesta <- wm_records_taxamatch(
    name = lote,
    marine_only = FALSE,
    timeout = 60
  )
  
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
    
    x$nombre_consultado <- lote[i]
    x$n_candidatos <- n_candidatos
    
    tablas[[length(tablas) + 1L]] <- x
  }
  
  Sys.sleep(0.5)
}

# 4. Juntar las respuestas en un solo data frame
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

# 5. Guardar el TSV y abrir la tabla para revisarla
write.table(
  resultado_worms,
  "matching_worms.tsv",
  sep = "\t",
  row.names = FALSE,
  quote = TRUE,
  na = "",
  fileEncoding = "UTF-8"
)

View(resultado_worms)

#################################################
