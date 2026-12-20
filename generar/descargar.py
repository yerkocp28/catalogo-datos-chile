"""Descarga los catálogos completos de las APIs configuradas y los guarda en ``generar/crudo``.

Uso, desde la raíz de este repositorio:

    python -m generar.descargar             # descarga lo que falte
    python -m generar.descargar --todo      # vuelve a descargar todo

Fuentes:

- Banco Central de Chile (BDE): función SearchSeries para las cuatro frecuencias.
  Requiere el token de la API, leído con ``dsaplicado.bcch.leer_token``.
- CMF (API BEST): archivo público del catálogo de series. No requiere clave.
- FRED: publicaciones (releases), categorías de primer y segundo nivel, fuentes y
  las series que mencionan a Chile. Requiere FRED_API_KEY.
- mindicador.cl: lista de indicadores diarios. No requiere clave.

Las claves nunca se imprimen ni se guardan en los archivos de salida.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[1]
CRUDO = RAIZ / "generar" / "crudo"
# Carpeta del paquete dsaplicado, donde viven api_banco_central.txt y .env con las claves.
RAIZ_DSA = Path(os.environ.get("RAIZ_DSA", RAIZ.parent / "Data_Science_Aplicado"))

FRECUENCIAS_BDE = ("DAILY", "MONTHLY", "QUARTERLY", "ANNUAL")
URL_FRED = "https://api.stlouisfed.org/fred/"
URL_MINDICADOR = "https://mindicador.cl/api"


def _guardar(nombre: str, contenido) -> None:
    CRUDO.mkdir(parents=True, exist_ok=True)
    (CRUDO / nombre).write_text(json.dumps(contenido, ensure_ascii=False), encoding="utf-8")


def descargar_bde(todo: bool = False) -> None:
    """Catálogo de series del Banco Central para cada frecuencia."""
    from dsaplicado.bcch import URL_API, leer_token

    token = leer_token(RAIZ_DSA)
    for frecuencia in FRECUENCIAS_BDE:
        nombre = f"bde_{frecuencia.lower()}.json"
        if (CRUDO / nombre).exists() and not todo:
            continue
        resp = requests.get(URL_API, params={"token": token, "function": "SearchSeries", "frequency": frecuencia},
                            timeout=300)
        datos = resp.json()
        series = datos.get("SeriesInfos") or []
        print(f"BDE {frecuencia}: código {datos.get('Codigo')}, {len(series):,} series")
        if datos.get("Codigo") != 0:
            raise RuntimeError(f"La API del Banco Central respondió {datos.get('Codigo')}: {datos.get('Descripcion')}")
        _guardar(nombre, series)
        time.sleep(1)


def descargar_cmf(todo: bool = False) -> None:
    """Catálogo público de la API BEST: todas las series y sus cuadros."""
    from dsaplicado.cmf import URL_CATALOGO

    ruta = CRUDO / "cmf_catalogo.csv"
    if ruta.exists() and not todo:
        return
    resp = requests.get(URL_CATALOGO, timeout=300)
    resp.raise_for_status()
    CRUDO.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(resp.content)
    print(f"CMF: catálogo de {len(resp.content) / 1e6:.1f} MB")


class _FRED:
    """Consultas a la API de FRED con pausa para respetar 120 consultas por minuto."""

    def __init__(self, clave: str, pausa: float = 0.55):
        self._clave = clave
        self._pausa = pausa

    def get(self, ruta: str, **parametros) -> dict:
        for intento in range(4):
            time.sleep(self._pausa)
            try:
                resp = requests.get(URL_FRED + ruta, params={**parametros, "api_key": self._clave, "file_type": "json"},
                                    timeout=60)
            except requests.RequestException as error:
                motivo = type(error).__name__
            else:
                if resp.status_code == 200:
                    return resp.json()
                motivo = f"HTTP {resp.status_code}"
            time.sleep(5 * (intento + 1))
        raise RuntimeError(f"FRED no respondió a {ruta} ({motivo})")


def descargar_fred(todo: bool = False) -> None:
    """Estructura del catálogo de FRED: no es posible listar sus ~800 mil series una por una."""
    from dsaplicado.datos import leer_clave_fred

    clave = leer_clave_fred(RAIZ_DSA)
    if not clave:
        print("FRED: no hay FRED_API_KEY; se omite")
        return
    fred = _FRED(clave)

    if todo or not (CRUDO / "fred_releases.json").exists():
        publicaciones = []
        desplazamiento = 0
        while True:
            pagina = fred.get("releases", limit=1000, offset=desplazamiento)
            publicaciones += pagina["releases"]
            desplazamiento += 1000
            if desplazamiento >= pagina["count"]:
                break
        # Número de series de cada publicación: basta pedir una para leer el total.
        for i, publicacion in enumerate(publicaciones):
            pagina = fred.get("release/series", release_id=publicacion["id"], limit=1)
            publicacion["n_series"] = pagina.get("count", 0)
            if i % 50 == 0:
                print(f"FRED publicaciones: {i}/{len(publicaciones)}")
        _guardar("fred_releases.json", publicaciones)

    if todo or not (CRUDO / "fred_categorias.json").exists():
        categorias = []
        for padre in fred.get("category/children", category_id=0)["categories"]:
            padre["nivel"] = 1
            categorias.append(padre)
            for hija in fred.get("category/children", category_id=padre["id"])["categories"]:
                hija["nivel"] = 2
                hija["n_subcategorias"] = len(fred.get("category/children", category_id=hija["id"])["categories"])
                hija["n_series_directas"] = fred.get("category/series", category_id=hija["id"], limit=1).get("count", 0)
                categorias.append(hija)
        _guardar("fred_categorias.json", categorias)

    if todo or not (CRUDO / "fred_fuentes.json").exists():
        _guardar("fred_fuentes.json", fred.get("sources", limit=1000)["sources"])

    if todo or not (CRUDO / "fred_chile.json").exists():
        series = []
        desplazamiento = 0
        while True:
            pagina = fred.get("series/search", search_text="Chile", limit=1000, offset=desplazamiento)
            series += pagina["seriess"]
            desplazamiento += 1000
            if desplazamiento >= pagina["count"]:
                break
        print(f"FRED: {len(series):,} series que mencionan a Chile")
        _guardar("fred_chile.json", series)


def descargar_mindicador(todo: bool = False) -> None:
    """Indicadores disponibles en mindicador.cl, con su último valor."""
    if (CRUDO / "mindicador.json").exists() and not todo:
        return
    resp = requests.get(URL_MINDICADOR, timeout=60)
    resp.raise_for_status()
    _guardar("mindicador.json", resp.json())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--todo", action="store_true", help="vuelve a descargar aunque exista la copia local")
    parser.add_argument("--solo", choices=("bde", "cmf", "fred", "mindicador"), help="descarga una sola fuente")
    argumentos = parser.parse_args()
    pasos = {"bde": descargar_bde, "cmf": descargar_cmf, "fred": descargar_fred, "mindicador": descargar_mindicador}
    for nombre, paso in pasos.items():
        if argumentos.solo in (None, nombre):
            paso(argumentos.todo)


if __name__ == "__main__":
    main()
