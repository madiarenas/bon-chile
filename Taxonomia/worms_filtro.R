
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

#Revisa que existan las columnas especies y phylum
if (!all(c("species", "phylum") %in% names(ocurrencias_plantae))) { #revisa que llas columnas necesarias enten dentro de las columnas de ocurrencias_plantae
  stop("No existe la columna 'species' o 'phylum'.") #si no estan las columnas hace stop por eso el if
}

# Filos que se revisan con TNRS y que se excluiran de esta consulta
filos_tnrs <- c(
  "Tracheophyta", "Bryophyta",
  "Marchantiophyta", "Anthocerotophyta"
)

# Seleccionar las ocurrencias de los otros filos
filos <- trimws(as.character(ocurrencias_plantae$phylum)) #elimina espacios de las orillas
usar_worms <- !(filos %in% filos_tnrs)#slecciona los que no son vasculares ni briofitas

# Obtener species solamente de las ocurrencias seleccionadas
especies <- trimws(
  as.character(ocurrencias_plantae$species[usar_worms])
)

# Obtener nombres unicos
especies <- unique(especies[!is.na(especies) & especies != ""])

# Mostrar el resumen
cat("Ocurrencias de Plantae:", nrow(ocurrencias_plantae), "\n")
cat("Ocurrencias para WoRMS:", sum(usar_worms), "\n")
cat("Ocurrencias fuera de esta consulta:", sum(!usar_worms), "\n")
cat("Ocurrencias seleccionadas sin phylum informado:",
    sum(usar_worms & (is.na(filos) | filos == "")), "\n")
cat("Nombres distintos que se consultaran:", length(especies), "\n")

if (length(especies) == 0) {
  stop("No se encontraron nombres en 'species' para consultar con WoRMS.")
}

# Dividir TODOS los nombres en lotes de hasta 50
lotes <- split(especies, ceiling(seq_along(especies) / 50))
tablas <- list() #aqui se se van a guardar las respuestas

# Consultar WoRMS (requiere conexion a internet)
for (b in seq_along(lotes)) { #recorre cada uno de los grupo de 50 o menos nombres de especies de las pcurrencias
  lote <- lotes[[b]]
  message("Consultando lote ", b, " de ", length(lotes)) #avisa que lote del total estamos revisnado
  
  respuesta <- tryCatch(
    wm_records_taxamatch( #funcion de WoRMS
      name = lote, marine_only = FALSE, timeout = 60 #hace una lista de los matches del lote, se puede demorar hasta 60 segundos
    ),
    error = function(e) { #si hay un error correo esto
      # Un lote completo sin coincidencias puede producir HTTP 204.
      # worrms lo expresa como un error cuyo mensaje empieza por "(204) ".
      if (startsWith(conditionMessage(e), "(204) ")) {
        rep(list(data.frame()), length(lote))
      } else {
        # Los fallos de conexion y otros errores siguen deteniendo el script.
        stop(e)
      }
    }
  )
  
  stopifnot(is.list(respuesta), !is.data.frame(respuesta),
            length(respuesta) == length(lote))
  
  for (i in seq_along(lote)) {
    x <- respuesta[[i]] #nombre dentro del lote actual
    n_candidatos <- if (is.data.frame(x)) nrow(x) else 0L #asigna el numero de los candidatos devueltos
    
    # Conservar tambien los nombres sin coincidencias, esto permite detectar nombres que no tienen match
    if (length(x) == 0L || (is.data.frame(x) && nrow(x) == 0L)) {
      x <- data.frame(
        scientificname = NA_character_, match_type = NA_character_,
        status = NA_character_, valid_name = NA_character_
      )
    } ##asigna NA's
    
    stopifnot(is.data.frame(x))
    x$nombre_consultado <- lote[i]
    x$n_candidatos <- n_candidatos #añade cuantos candidatos tiene esa especie
    tablas[[length(tablas) + 1L]] <- x #calcula la siguiente pos +1L
  }
  
  Sys.sleep(0.5) #hace una pausa de 0.5 segundos
}

# Juntar las respuestas en un solo data frame
resultado_worms <- bind_rows(tablas) %>% #une las tablas y si no tiene la columna pone NA
  select(nombre_consultado, n_candidatos,
         scientificname, match_type, status, valid_name, everything()) %>% #EVERYTHING() es el resto de columnas
  as.data.frame() #forma un df

# Comprobar cobertura y cantidad total de filas antes de guardar
resumen_worms <- unique(
  resultado_worms[c("nombre_consultado", "n_candidatos")]
)

#stopifnot(
 # nrow(resumen_worms) == length(especies),
 # setequal(especies, resultado_worms$nombre_consultado),
 # nrow(resultado_worms) == sum(pmax(1L, resumen_worms$n_candidatos))
#)

cat("Nombres sin coincidencias:", sum(resumen_worms$n_candidatos == 0), "\n")
cat("Nombres con un candidato:", sum(resumen_worms$n_candidatos == 1), "\n")
cat("Nombres con varios candidatos:", sum(resumen_worms$n_candidatos > 1), "\n")
cat("Filas en la tabla de revision:", nrow(resultado_worms), "\n")

# Guardar el resultado en la misma carpeta que el archivo original
salida <- file.path(
  dirname(archivo),
  "matching_worms_algas.tsv"
)

write.table(
  resultado_worms, salida,
  sep = "\t", row.names = FALSE, quote = TRUE,
  qmethod = "double", na = "", fileEncoding = "UTF-8"
)

cat("Resultados guardados en:", salida, "\n")

# Abrir en RStudio los resultados
View(resultado_worms)


