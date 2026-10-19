# Coordinate Cleaner 

Esta carpeta contiene los scripts utilizados para trabajar con cleanCoordinates.R de Bon in a Box. 

## shp_to_tif.py

**Descripción:** Convierte una capa vectorial de las regiones de Chile en un raster GeoTIFF binario, utilizando los polígonos terrestres para diferenciar tierra y agua. El archivo generado utiliza el sistema de coordenadas EPSG:4326 (WGS84).

La resolución actual (definida por la variable **res**) es 0.01 (aproximadamente 1.1km), pero puede ser ajustada.

### Archivo de salida

**Chile_terrestre_correcto.tif** es un raster con valores 1 para tierra y 0 para el océano. 

## eliminar_na_coordenadas.py

**Descripción:** Separa los registros de ocurrencias en dos tablas TSV, según si presentan coordenadas completas o si les falta una o ambas coordenadas (decimalLongitude, decimalLatitude). Además, genera un resumen con la cantidad de ocurrencias en cada categoría. Esto es importante hacerlo antes de correr cleanCoordinates.R, ya que las ocurrencias deben tener todas ambas coordenadas. 

**ruta:** Ruta del archivo TSV original que contiene las ocurrencias.

**Archivos de salida**

**ocurrencias_x_con_coordenadas.tsv:** Registros con latitud y longitud disponibles.

**ocurrencias_x_sin_coordenadas.tsv:** Registros con al menos una coordenada faltante.