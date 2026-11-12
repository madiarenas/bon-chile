"""Clasificar ocurrencias con las capas terrestre y marina, conservando todas las filas.

Entrada: TSV de ocurrencias y los dos raster en EPSG:4326.
Salida: un único TSV con las columnas originales y la columna ambiente_raster,
además de una imagen PNG del mapa.

Los puntos al este del último píxel terrestre de su fila se marcan como
fuera_limite_este. Se conservan en el TSV, pero no se dibujan en el mapa.
Este límite es aproximado: no identifica exactamente la frontera ni el país.

Dependencias: pandas, numpy, rasterio y matplotlib.

El TSV se interpreta con las comillas estándar de pandas. Si hay un
ParserError, revisar el formato antes de continuar; no se omiten líneas.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import rowcol


# 1. Rutas: modificar aquí si los archivos cambian de ubicación.

RUTA_RASTER_MARINO = Path(
    "/home/magdalena.arenas/Desktop/Codigos_filtro/oceano_chile_wgs84_correcto.tif"
)
RUTA_TSV = Path(
    "/home/magdalena.arenas/Desktop/tsv_completos_final/3.2total_y_unin_con_sin/plantae_total_coordenadas1.tsv"
)
RUTA_RASTER = Path(
    "/home/magdalena.arenas/Desktop/Codigos_filtro/Chile_terrestre_correcto.tif"
)
CARPETA_SALIDA = RUTA_TSV.parent / "filtro_terrestre"


def graficar_mapa_simple(
    ocurrencias, ruta_raster_marino, ruta_raster_terrestre, carpeta_salida
):
    from matplotlib.figure import Figure
    from matplotlib.colors import ListedColormap
    from rasterio.enums import Resampling

    fig = Figure(figsize=(10, 8))
    ax = fig.subplots()

    # Limitar la caché de lectura de los TIFF.
    with rasterio.Env(GDAL_CACHEMAX=64 * 1024 * 1024):

        # Primero el fondo marino y encima la tierra de Chile.
        for ruta, es_terrestre in [
            (ruta_raster_marino, False),
            (ruta_raster_terrestre, True)
        ]:
            with rasterio.open(ruta) as raster:
                if raster.crs != rasterio.crs.CRS.from_epsg(4326):
                    raise ValueError(
                        f"La capa debe estar en EPSG:4326: {ruta}"
                    )

                # Leer directamente una versión pequeña del raster.
                escala = min(1, 1000 / max(raster.width, raster.height))
                alto = max(1, int(raster.height * escala))
                ancho = max(1, int(raster.width * escala))

                datos = raster.read(
                    1,
                    out_shape=(alto, ancho),
                    masked=True,
                    resampling=Resampling.nearest
                )

                b = raster.bounds
                extension = (b.left, b.right, b.bottom, b.top)

            if es_terrestre:
                # Mostrar únicamente la tierra; el resto es transparente.
                datos = np.ma.masked_where(datos != 1, datos)
                colores = ListedColormap(["lightgray"])
            else:
                # Raster marino: 0 = tierra gris; 1 = mar azul.
                datos = np.ma.masked_where(
                    (datos != 0) & (datos != 1), datos
                )
                colores = ListedColormap(["lightgray", "royalblue"])

            ax.imshow(
                datos,
                extent=extension,
                origin="upper",
                cmap=colores,
                vmin=0,
                vmax=1,
                interpolation="nearest"
            )

    # Coordenadas de las ocurrencias.
    lon = pd.to_numeric(ocurrencias["decimalLongitude"], errors="coerce")
    lat = pd.to_numeric(ocurrencias["decimalLatitude"], errors="coerce")

    validas = (
        np.isfinite(lon) & np.isfinite(lat)
        & lon.between(-180, 180)
        & lat.between(-90, 90)
    )

    ambiente = ocurrencias["ambiente_raster"].fillna("")

    # Dibujar las categorías seleccionadas, excepto fuera_limite_este.
    for categoria, color in [
        ("terrestre", "cyan"),
        ("marino", "red"),
        ("valor_0", "yellow"),
        #("otros", "yellow")
    ]:
        if categoria == "otros":
            grupo = ~ambiente.isin(["terrestre", "marino", "valor_0"])
        else:
            grupo = ambiente == categoria

        grupo = (
            grupo
            & validas
            & (ambiente != "fuera_limite_este")
        )

        ax.scatter(
            lon[grupo],
            lat[grupo],
            s=4,
            c=color,
            linewidths=0,
            label=categoria,
            zorder=3
        )

    # Incluir también puntos que estén fuera del fondo de los TIFF.
    ax.autoscale()
    ax.set_title("Ocurrencias por ambiente")
    ax.set_xlabel("Longitud")
    ax.set_ylabel("Latitud")
    ax.legend(loc="upper right", markerscale=3)

    carpeta_salida = Path(carpeta_salida)
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    ruta_figura = carpeta_salida / "mapa_ocurrencias_ambiente.png"

    fig.savefig(ruta_figura, dpi=120)
    fig.clear()

    print(f"Sin coordenadas válidas para dibujar: {int((~validas).sum()):,}")
    print(f"Imagen guardada en: {ruta_figura}")


def actualizar_ambiente_marino(ocurrencias, ruta_marina, ruta_terrestre):
    # Usar la clasificación que ya se obtuvo con la capa terrestre.
    if "ambiente_raster" not in ocurrencias.columns:
        raise ValueError(
            "Primero se debe crear la columna ambiente_raster "
            "con la capa terrestre."
        )

    lon = pd.to_numeric(
        ocurrencias["decimalLongitude"], errors="coerce"
    ).to_numpy(dtype=float)

    lat = pd.to_numeric(
        ocurrencias["decimalLatitude"], errors="coerce"
    ).to_numpy(dtype=float)

    # Copiar las categorías anteriores, sin reiniciarlas.
    resultado = ocurrencias["ambiente_raster"].to_numpy(
        dtype=object, copy=True
    )

    # Obtener el límite derecho del rectángulo del TIFF terrestre.
    with rasterio.open(ruta_terrestre) as terrestre:
        if terrestre.crs != rasterio.crs.CRS.from_epsg(4326):
            raise ValueError(
                "El raster terrestre debe estar en EPSG:4326."
            )

        limite_derecho = terrestre.bounds.right

    with rasterio.open(ruta_marina) as marino:
        if marino.crs != rasterio.crs.CRS.from_epsg(4326):
            raise ValueError(
                "El raster marino debe estar en EPSG:4326."
            )

        if marino.nodata == 1:
            raise ValueError(
                "El raster marino declara 1 como NoData, "
                "pero 1 debe representar océano."
            )

        # Revisar coordenadas y evitar sobrepasar el límite derecho.
        validas = (
            np.isfinite(lon) & np.isfinite(lat)
            & (lon >= -180) & (lon <= 180)
            & (lat >= -90) & (lat <= 90)
            & (lon < limite_derecho)
        )

        posiciones = np.flatnonzero(validas)

        # De esos puntos, consultar solamente los que estén
        # dentro de la extensión del raster marino.
        if len(posiciones):
            filas, columnas = rowcol(
                marino.transform,
                lon[posiciones],
                lat[posiciones]
            )

            filas = np.asarray(filas)
            columnas = np.asarray(columnas)

            dentro = (
                (filas >= 0) & (filas < marino.height)
                & (columnas >= 0) & (columnas < marino.width)
            )

            posiciones = posiciones[dentro]

        coordenadas = zip(lon[posiciones], lat[posiciones])
        muestras = marino.sample(
            coordenadas, indexes=1, masked=True
        )

        print(
            f"Consultando {len(posiciones):,} puntos en la capa marina...",
            flush=True
        )

        for posicion, muestra in zip(posiciones, muestras):
            valor = muestra[0]

            # Si no hay un dato válido, mantener la categoría anterior.
            if np.ma.is_masked(valor) or not np.isfinite(valor):
                continue

            # Único cambio permitido: valor 1 del raster marino → marino.
            if valor == 1:
                resultado[posicion] = "marino"

    # Actualizar la misma columna, conservando todas las filas.
    ocurrencias["ambiente_raster"] = resultado

    return ocurrencias


def marcar_fuera_limite_este(ocurrencias, ruta_raster_terrestre):
    # Usar las coordenadas sin modificar las columnas originales.
    lon = pd.to_numeric(
        ocurrencias["decimalLongitude"], errors="coerce"
    ).to_numpy(dtype=float)

    lat = pd.to_numeric(
        ocurrencias["decimalLatitude"], errors="coerce"
    ).to_numpy(dtype=float)

    validas = (
        np.isfinite(lon) & np.isfinite(lat)
        & (lon >= -180) & (lon <= 180)
        & (lat >= -90) & (lat <= 90)
    )

    posiciones = np.flatnonzero(validas)
    fuera = np.zeros(len(ocurrencias), dtype=bool)

    print("Revisando el límite este de la superficie terrestre...", flush=True)

    with rasterio.open(ruta_raster_terrestre) as raster:
        if raster.crs != rasterio.crs.CRS.from_epsg(4326):
            raise ValueError("El raster terrestre debe estar en EPSG:4326.")

        t = raster.transform
        if t.b != 0 or t.d != 0 or t.a <= 0:
            raise ValueError(
                "Esta función requiere un raster sin rotación "
                "y con las columnas ordenadas hacia el este."
            )

        if len(posiciones):
            filas, columnas = rowcol(
                t, lon[posiciones], lat[posiciones]
            )
            filas = np.asarray(filas)
            columnas = np.asarray(columnas)

            for fila in np.unique(filas):
                # Fuera de las latitudes del raster, mantener la categoría.
                if fila < 0 or fila >= raster.height:
                    continue

                # Leer únicamente esta fila del raster terrestre.
                franja = raster.read(
                    1,
                    window=(
                        (int(fila), int(fila) + 1),
                        (0, raster.width)
                    ),
                    masked=True
                )[0]

                # Buscar los píxeles válidos de tierra (valor 1).
                columnas_tierra = np.flatnonzero(
                    (franja == 1).filled(False)
                )

                # Si no hay tierra en esta fila, no definir un límite.
                if len(columnas_tierra) == 0:
                    continue

                # Último píxel terrestre hacia la derecha.
                ultima_columna = columnas_tierra[-1]

                # Marcar las ocurrencias que quedan más a la derecha.
                al_este = (
                    (filas == fila)
                    & (columnas > ultima_columna)
                )
                fuera[posiciones[al_este]] = True

    # Esta marca tiene prioridad sobre la clasificación anterior.
    # No eliminar ninguna fila.
    ocurrencias.loc[fuera, "ambiente_raster"] = "fuera_limite_este"

    print(f"Ocurrencias fuera del límite este: {int(fuera.sum()):,}")

    return ocurrencias


def filtrar_terrestre(ruta_tsv, ruta_raster, carpeta_salida):
    # 2. Leer todas las columnas como texto para preservar sus contenidos.
    print("Revisando ocurrencias")
    try:
        ocurrencias = pd.read_csv(
            ruta_tsv,
            sep="\t",
            dtype=str, # lee columnas como str
            keep_default_na=False,
            encoding="utf-8-sig",
            low_memory=False,
            on_bad_lines="error",
        )
    except pd.errors.ParserError as error: # si no se logra leer el .tsv avisa
        raise ValueError(
            "El TSV no se pudo interpretar. Error original: " + str(error)
        ) from error

    obligatorias = {"decimalLongitude", "decimalLatitude"}
    faltantes = obligatorias - set(ocurrencias.columns)
    if faltantes: # si es que no existen las columnas obligatorias avisa
        raise ValueError(f"Faltan columnas obligatorias: {sorted(faltantes)}")

    columna_ambiente = "ambiente_raster" # revisar que no exista previamente
    if columna_ambiente in ocurrencias.columns:
        raise ValueError(f"La entrada ya contiene la columna {columna_ambiente}.")

    # Ahora las coordenadas se deben cambiar a formato numerico.
    # Estas variables no modifican las columnas originales.
    lon = pd.to_numeric(ocurrencias["decimalLongitude"], errors="coerce").to_numpy(
        dtype=float
    )
    lat = pd.to_numeric(ocurrencias["decimalLatitude"], errors="coerce").to_numpy(
        dtype=float
    )

    # Esto nos ayuda a revisar que las coordenadas sean validas.
    validas = (
        np.isfinite(lon) & np.isfinite(lat)
        & (lon >= -180) & (lon <= 180)
        & (lat >= -90) & (lat <= 90)
    )

    # Crear un arreglo temporal con una clasificación para cada ocurrencia.
    resultado = np.full(len(ocurrencias), "coordenadas_invalidas", dtype=object)

    # 4. Identificar las coordenadas que corresponden a un píxel del raster.
    with rasterio.open(ruta_raster) as raster: # abre el raster terrestre
        if raster.crs != rasterio.crs.CRS.from_epsg(4326):
            raise ValueError(
                f"Se esperaba EPSG:4326, pero el raster tiene CRS {raster.crs}."
            )
        if raster.nodata == 1:
            raise ValueError(
                "El raster declara 1 como NoData. Revisar la capa, porque "
                "1 debería representar tierra válida."
            )

        print(f"CRS: {raster.crs} | Resolución: {raster.res}", flush=True)
        print(f"NoData: {raster.nodata} | Extensión: {raster.bounds}", flush=True)

        posiciones = np.flatnonzero(validas) # devuelve las posiciones con coordenadas validas
        resultado[posiciones] = "fuera_de_extension" # temporalmente se clasifican fuera de extension

        dentro = np.zeros(len(posiciones), dtype=bool)
        if len(posiciones):
            filas, columnas = rowcol(raster.transform, lon[validas], lat[validas])
            filas, columnas = np.asarray(filas), np.asarray(columnas)
            dentro = (
                (filas >= 0) & (filas < raster.height)
                & (columnas >= 0) & (columnas < raster.width)
            )

        # Consultar valor del pixel.
        posiciones_dentro = posiciones[dentro]
        coordenadas = zip(lon[posiciones_dentro], lat[posiciones_dentro])
        muestras = raster.sample(coordenadas, indexes=1, masked=True) # con esto conseguimos el valor del pixel
        print(f"Consultando {len(posiciones_dentro):,} puntos...", flush=True)

        for posicion, muestra in zip(posiciones_dentro, muestras):
            valor = muestra[0]
            if np.ma.is_masked(valor) or not np.isfinite(valor):
                resultado[posicion] = "sin_datos_raster"
            elif valor == 1: # esto es el valor del pixel
                resultado[posicion] = "terrestre"
            elif valor == 0:
                resultado[posicion] = "valor_0"
            else:
                resultado[posicion] = "valor_no_esperado"

    # 6. Agregar primero la clasificación de la capa terrestre.
    ocurrencias[columna_ambiente] = resultado

    # Después, actualizar a marino donde corresponda,
    # respetando el límite derecho del TIFF terrestre.
    ocurrencias = actualizar_ambiente_marino(
        ocurrencias,
        RUTA_RASTER_MARINO,
        ruta_raster
    )

    # Marcar los puntos al este del último píxel terrestre de cada fila.
    # Se conservan en el TSV, pero no aparecerán en el mapa.
    ocurrencias = marcar_fuera_limite_este(
        ocurrencias,
        ruta_raster
    )

    carpeta_salida = Path(carpeta_salida)
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    ruta_salida = carpeta_salida / "ocurrencias_plantae_ambiente_raster.tsv"

    # Guardar todas las ocurrencias en un único archivo.
    ocurrencias.to_csv(
        ruta_salida, sep="\t", index=False, encoding="utf-8"
    )

    # 7. Resumen: todas las filas leídas quedan en el mismo archivo.
    print(f"\nOcurrencias leídas: {len(ocurrencias):,}")
    print("\nClasificación por ambiente_raster:")
    print(ocurrencias[columna_ambiente].value_counts().to_string())
    print(f"\nArchivo guardado en: {ruta_salida}")

    graficar_mapa_simple(
        ocurrencias,
        RUTA_RASTER_MARINO,
        ruta_raster,
        carpeta_salida
    )


if __name__ == "__main__":
    filtrar_terrestre(RUTA_TSV, RUTA_RASTER, CARPETA_SALIDA)