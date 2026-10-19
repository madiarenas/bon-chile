# Capas 

Esta carpeta contiene algunas de las capas que pueden ser utilizadas en cleanCoordinates.R de Bon in a Box. 

## Chile_terrestre_correcto.tif

Raster binario de la superficie terrestre de Chile, generado mediante Python (shp_to_tif.py) a partir de los polígonos de la División Política Administrativa 2023 (https://geoportal.cl/geoportal/catalog/36391/Divisi%C3%B3n%20Pol%C3%ADtica%20Administrativa%202023).

**Resolución:** 0.01 (aproximadamente 1.1 km).

**CRS:** EPSG:4326 (WGS84).

**Valores:** 
1 = tierra 
0 = océano

## oceano_chile_wgs84_correcto.tif

Raster de tierra y océano generado en QGIS a partir de USGS Global Islands (https://data.usgs.gov/datacatalog/data/USGS:63bdf25dd34e92aad3cda273), incluyendo Chile continental y sus islas, con una extensión rectangular que incluye un margen aproximado de 200 millas.

**Resolución:** 0.00028° (aproximadamente 30m)

**CRS:** EPSG:4326 (WGS84).

**Extensión:** −115.49°, −60.38°, −59.87°, −14.15° (xmin, ymin, xmax, ymax).

**Valores:** 
0 = tierra 
1 = océano
