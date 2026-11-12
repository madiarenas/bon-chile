"""Crear tres imágenes de la costa desde el TSV ya clasificado.

No repite el filtrado ni modifica la base de datos.
Genera tres PNG: norte, centro y sur.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import shapes
from rasterio.windows import Window, from_bounds
from matplotlib.figure import Figure
from matplotlib.colors import ListedColormap


# 1. Rutas de los archivos.

RUTA_RASTER_MARINO = Path(
    "/home/magdalena.arenas/Desktop/Codigos_filtro/oceano_chile_wgs84_correcto.tif"
)

RUTA_RASTER_TERRESTRE = Path(
    "/home/magdalena.arenas/Desktop/Codigos_filtro/Chile_terrestre_correcto.tif"
)

CARPETA_SALIDA = Path(
    "/home/magdalena.arenas/Desktop/tsv_completos_final/3.2total_y_unin_con_sin/filtro_terrestre"
)

RUTA_RESULTADO = (
    CARPETA_SALIDA / "ocurrencias_plantae_ambiente_raster.tsv"
)


# 2. Sectores que se mostrarán en las imágenes.
# Orden: (longitud oeste, latitud sur, longitud este, latitud norte).
# Puedes cambiar estos límites para revisar otros lugares.

ZONAS = {
    "norte": (-70.65, -23.85, -70.30, -23.40),
    "centro": (-71.80, -33.20, -71.40, -32.85),
    "sur": (-74.00, -42.00, -73.50, -41.60),
}


def graficar_zooms_costa(
    ocurrencias,
    ruta_raster_marino,
    ruta_raster_terrestre,
    carpeta_salida
):
    # Preparar las coordenadas sin modificar la tabla.
    lon = pd.to_numeric(
        ocurrencias["decimalLongitude"], errors="coerce"
    )
    lat = pd.to_numeric(
        ocurrencias["decimalLatitude"], errors="coerce"
    )

    ambiente = ocurrencias["ambiente_raster"].fillna("")

    # Dibujar solo coordenadas válidas.
    # Los registros fuera_limite_este no se muestran.
    validas = (
        np.isfinite(lon)
        & np.isfinite(lat)
        & lon.between(-180, 180)
        & lat.between(-90, 90)
        & (ambiente != "fuera_limite_este")
    )

    carpeta_salida = Path(carpeta_salida)
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    # Limitar la caché de lectura de los TIFF.
    # Se genera una imagen a la vez.
    with rasterio.Env(GDAL_CACHEMAX=64 * 1024 * 1024):

        for nombre, (oeste, sur, este, norte) in ZONAS.items():
            print(
                f"Generando zoom de la costa: {nombre}...",
                flush=True
            )

            fig = Figure(figsize=(8, 8))
            ax = fig.subplots()

            # Primero dibujar la capa marina.
            # Encima dibujar el contorno de la máscara terrestre.
            for ruta, es_terrestre in [
                (ruta_raster_marino, False),
                (ruta_raster_terrestre, True)
            ]:
                with rasterio.open(ruta) as raster:

                    if raster.crs != rasterio.crs.CRS.from_epsg(4326):
                        raise ValueError(
                            f"La capa debe estar en EPSG:4326: {ruta}"
                        )

                    t = raster.transform

                    if t.b != 0 or t.d != 0 or t.a <= 0 or t.e >= 0:
                        raise ValueError(
                            "Se requiere un raster sin rotación "
                            "y orientado al norte."
                        )

                    # Encontrar la parte de la zona cubierta por el raster.
                    b = raster.bounds

                    izq = max(oeste, b.left)
                    der = min(este, b.right)
                    abajo = max(sur, b.bottom)
                    arriba = min(norte, b.top)

                    if izq >= der or abajo >= arriba:
                        continue

                    # Crear una ventana alineada con los píxeles originales.
                    ventana_inicial = from_bounds(
                        izq,
                        abajo,
                        der,
                        arriba,
                        transform=t
                    )

                    c0 = max(
                        0, int(np.floor(ventana_inicial.col_off))
                    )
                    f0 = max(
                        0, int(np.floor(ventana_inicial.row_off))
                    )
                    c1 = min(
                        raster.width,
                        int(np.ceil(
                            ventana_inicial.col_off
                            + ventana_inicial.width
                        ))
                    )
                    f1 = min(
                        raster.height,
                        int(np.ceil(
                            ventana_inicial.row_off
                            + ventana_inicial.height
                        ))
                    )

                    ventana = Window(
                        c0, f0, c1 - c0, f1 - f0
                    )

                    # Leer SOLO este recorte.
                    # Máximo de 1200 píxeles en el lado más largo.
                    escala = min(
                        1,
                        1200 / max(ventana.width, ventana.height)
                    )

                    alto = max(
                        1, int(ventana.height * escala)
                    )
                    ancho = max(
                        1, int(ventana.width * escala)
                    )

                    datos = raster.read(
                        1,
                        window=ventana,
                        out_shape=(alto, ancho),
                        masked=True,
                        resampling=Resampling.nearest
                    )

                    izq, abajo, der, arriba = raster.window_bounds(
                        ventana
                    )

                    transformacion = raster.window_transform(
                        ventana
                    )

                    transformacion = (
                        transformacion
                        * transformacion.scale(
                            ventana.width / ancho,
                            ventana.height / alto
                        )
                    )

                if es_terrestre:
                    # Dibujar solo el contorno negro de la tierra.
                    # Así no se tapa el fondo de la capa marina.
                    tierra = (
                        (datos == 1).filled(False).astype("uint8")
                    )

                    for geometria, _ in shapes(
                        tierra,
                        mask=tierra.astype(bool),
                        transform=transformacion
                    ):
                        for anillo in geometria["coordinates"]:
                            xy = np.asarray(anillo)

                            ax.plot(
                                xy[:, 0],
                                xy[:, 1],
                                c="black",
                                lw=0.7,
                                zorder=2
                            )

                    ax.plot(
                        [],
                        [],
                        c="black",
                        lw=0.7,
                        label="Borde de máscara terrestre"
                    )

                else:
                    # Capa marina:
                    # 0 = tierra gris.
                    # 1 = océano azul.
                    datos = np.ma.masked_where(
                        (datos != 0) & (datos != 1),
                        datos
                    )

                    ax.imshow(
                        datos,
                        extent=(izq, der, abajo, arriba),
                        origin="upper",
                        cmap=ListedColormap([
                            "lightgray",
                            "royalblue"
                        ]),
                        vmin=0,
                        vmax=1,
                        interpolation="nearest"
                    )

            # Seleccionar las ocurrencias dentro del recuadro.
            en_zona = (
                validas
                & lon.between(oeste, este)
                & lat.between(sur, norte)
            )

            dibujadas = 0

            # Mantener los colores del último mapa.
            for categoria, color in [
                ("terrestre", "cyan"),
                ("marino", "red"),
                ("valor_0", "yellow")
            ]:
                grupo = en_zona & (ambiente == categoria)

                cantidad = int(grupo.sum())
                dibujadas += cantidad

                ax.scatter(
                    lon[grupo],
                    lat[grupo],
                    s=12,
                    c=color,
                    edgecolors="black",
                    linewidths=0.15,
                    label=f"{categoria} ({cantidad:,})",
                    zorder=3
                )

            # Configuración del mapa.
            ax.set_xlim(oeste, este)
            ax.set_ylim(sur, norte)

            # Ajuste aproximado de las proporciones según la latitud.
            ax.set_aspect(
                1 / np.cos(np.deg2rad((sur + norte) / 2))
            )

            ax.set_title(
                f"Zoom costa {nombre} — {dibujadas:,} ocurrencias"
            )
            ax.set_xlabel("Longitud")
            ax.set_ylabel("Latitud")
            ax.ticklabel_format(
                useOffset=False,
                style="plain"
            )
            ax.legend(
                loc="upper right",
                fontsize=8
            )

            fig.tight_layout()

            # Guardar como imagen PNG.
            ruta_figura = (
                carpeta_salida / f"zoom_costa_{nombre}.png"
            )

            fig.savefig(ruta_figura, dpi=150)
            fig.clear()

            print(
                f"Imagen guardada en: {ruta_figura}",
                flush=True
            )


if __name__ == "__main__":
    print("Leyendo la base de datos ya clasificada...", flush=True)

    # Leer únicamente las tres columnas necesarias.
    ocurrencias = pd.read_csv(
        RUTA_RESULTADO,
        sep="\t",
        usecols=[
            "decimalLongitude",
            "decimalLatitude",
            "ambiente_raster"
        ],
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
        on_bad_lines="error"
    )

    graficar_zooms_costa(
        ocurrencias,
        RUTA_RASTER_MARINO,
        RUTA_RASTER_TERRESTRE,
        CARPETA_SALIDA
    )