# la ruta del archivo TSV
archivo <- "/home/magdalena.arenas/Desktop/tsv_completos_final/ocurrencias_plantae_datos1/ocurrencias_plantae.tsv"

# Leer el archivo TSV
ocurrencias <- read.delim(
  archivo,
  sep = "\t",
  stringsAsFactors = FALSE,
  check.names = FALSE,
  fileEncoding = "UTF-8-BOM"
)

# 1. Comprobar que existan las columnas necesarias
if (!all(c("phylum") %in% names(ocurrencias))) {
  stop("Falta la columna 'phylum'.")
}

# 3. Obtener el phylum de esas ocurrencias
filos <- trimws(as.character(ocurrencias$phylum))

# Marcar los registros donde falta el phylum
filos[is.na(filos) | filos == ""] <- "sin_phylum"

# 4. Contar cuántas ocurrencias hay por phylum
resumen_phylum <- as.data.frame(
  table(filos),
  stringsAsFactors = FALSE
)

names(resumen_phylum) <- c("phylum", "n_ocurrencias")

# Ordenar de mayor a menor número de ocurrencias
resumen_phylum <- resumen_phylum[
  order(resumen_phylum$n_ocurrencias, decreasing = TRUE),
]

rownames(resumen_phylum) <- NULL

# 5. Mostrar el resumen
cat("Ocurrencias totales:", nrow(ocurrencias), "\n")
cat("Ocurrencias de Plantae sin phylum:",
    sum(filos == "sin_phylum"), "\n\n")

print(resumen_phylum, row.names = FALSE)

# Abrir la tabla en RStudio
View(resumen_phylum)