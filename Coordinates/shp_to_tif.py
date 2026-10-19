
import geopandas as gpd
import rasterio
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path
from rasterio.features import rasterize
from rasterio.transform import from_origin

#  Ruta del Shapefile
ruta = Path('/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/DPA_2023 (1)/REGIONES/REGIONES_v1.shp')

#Leer la capa
chile = gpd.read_file(ruta)

print("Número de polígonos:", len(chile))
print("CRS original:", chile.crs)
print("Columnas:", chile.columns.tolist())

#esto convierte a la crs deseada
if chile.crs is None:
    raise ValueError("El Shapefile no tiene un CRS definido")

chile = chile.to_crs("EPSG:4326") # transforma  a wsg84, pero ese es el codigo

print("CRS final:", chile.crs)
print("Extensión:", chile.total_bounds)

# Visualizar mapa, para ver si es que existen errores
chile.plot(
    figsize=(8, 10),
    color="lightblue",
    edgecolor="black"
)

plt.title("Polígonos originales de Chile")
plt.xlabel("Longitud")
plt.ylabel("Latitud")
plt.show()

#Definir resolucion
res = 0.01 #este valor debe ser revisado, la resolucion

# Calcular dimensiones
xmin, ymin, xmax, ymax = chile.total_bounds #las esquinas del raster

width = int(np.ceil((xmax - xmin) / res)) # con esto se calcula el numero de celdas
height = int(np.ceil((ymax - ymin) / res))

transform = from_origin(xmin, ymax, res, res) # asi se sabe en que lugar esta cada pixel 

# Rasterizar los poligonos
"""
raster = rasterize(
    [(geom, 1) for geom in chile.geometry
     if geom is not None and not geom.is_empty],
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype="uint8"
)
"""

# Crear lista de poligonos
poligonos = []

for geom in chile.geometry:
    if geom is not None and not geom.is_empty: # o sea si hay un poligono, o parte en una celda, 
        poligonos.append((geom, 1)) #hace una lista de elementos geometricos, deberían ser poligonos los de esta capa

#convertir los poligonos a raster
raster = rasterize(
    poligonos,
    out_shape=(height, width),
    transform=transform,
    fill=0,
    dtype="uint8"
)

#Guardar el archivo GeoTIFF
salida = Path('/Users/madiarenas/Dropbox/Mac/Desktop/Uc_Materia/Semestre_10/Practica_profesional/Coordinates/')  / "Chile_terrestre_correcto.tif"

dst = rasterio.open(
    salida,
    "w",
    driver="GTiff",
    height=height,
    width=width,
    count=1,
    dtype="uint8",
    crs="EPSG:4326",
    transform=transform,
    nodata=None,
    compress="lzw"
)

# Escribir los datos
dst.write(raster, 1)

# Cerrar el archivo
dst.close()

print("\nArchivo creado:", salida)

# ver mapa
with rasterio.open(salida) as src:

    datos = src.read(1, masked=True)

    print("\nCaracterísticas del raster:")
    print("CRS:", src.crs)
    print("Resolución:", src.res)
    print("Dimensiones:", src.width, src.height)
    print("NoData:", src.nodata)
    print("Valores válidos:", np.unique(datos.compressed()))

    plt.figure(figsize=(8, 10))

    plt.imshow(
        datos,
        extent=[
            src.bounds.left,
            src.bounds.right,
            src.bounds.bottom,
            src.bounds.top
        ],
        origin="upper",
        cmap="Blues"
    )

    plt.title("Chile terrestre - Raster")
    plt.xlabel("Longitud")
    plt.ylabel("Latitud")

with rasterio.open(salida) as src:

    # Leer los píxeles, ocultando los NoData
    raster = src.read(1, masked=True)

    # Mostrar el raster
    plt.figure(figsize=(8, 10))

    plt.imshow(
        raster,
        cmap="Blues",
        extent=[
            src.bounds.left,
            src.bounds.right,
            src.bounds.bottom,
            src.bounds.top
        ],
        origin="upper",
        vmin=0,
        vmax=1
    )

    plt.title("Raster de Chile terrestre")
    plt.xlabel("Longitud")
    plt.ylabel("Latitud")
    plt.show()
