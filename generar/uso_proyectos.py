"""Registra qué series de cada API usa cada proyecto, leyendo sus propios catálogos en Python.

Uso, desde la raíz de este repositorio y con un Python que tenga instalados dsaplicado
y cuantbanca (por ejemplo, el entorno del monitor):

    python -m generar.uso_proyectos

Recorre las constantes de los módulos de configuración de cada proyecto y extrae:

- códigos del Banco Central (``F022.TPM.TIN.D001.NO.Z.D``);
- cuadros de la CMF (``CMF_BCOS_...`` o ``SBIF_CHV_...``);
- series de FRED (objetos ``Serie`` con fuente FRED y el diccionario ``TESORO_EEUU``);
- partidas por banco (objetos ``Partida``), que se guardan como patrón
  ``F022.<partida>.STO.Z.*.CLP.M`` porque el código final depende del banco.

El resultado queda en ``generar/crudo/uso_proyectos.json``.
"""

from __future__ import annotations

import dataclasses
import importlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REPOS = RAIZ.parent

# proyecto -> (carpeta del repositorio, módulos que definen sus series)
PROYECTOS = {
    "monitor-mercado-chile": ("monitor-mercado-chile", ["monitor.series"]),
    "laboratorio-econometrico-chile": ("laboratorio-econometrico-chile", ["lab.catalogo", "lab.bancos"]),
    "benchmark-bancario-chile": ("benchmark-bancario-chile", ["benchmark.fuentes"]),
    "finanzas-cuantitativas-banca": ("finanzas-cuantitativas-banca/src", ["cuantbanca.datos"]),
    "simulador-hipotecario": ("simulador-hipotecario", ["simulador.fuentes"]),
}

PATRON_BDE = re.compile(r"^[FG]\d{3}\.[A-Z0-9_]+(\.[A-Z0-9_$]+)+$")
PATRON_CMF = re.compile(r"^(CMF|SBIF)_[A-Z0-9_$]+$")


def _recorrer(valor, profundidad: int = 0):
    """Entrega todos los textos y objetos contenidos en una constante."""
    if profundidad > 4:
        return
    yield valor
    if isinstance(valor, dict):
        for clave, dato in valor.items():
            yield from _recorrer(clave, profundidad + 1)
            yield from _recorrer(dato, profundidad + 1)
    elif isinstance(valor, (list, tuple, set, frozenset)):
        for dato in valor:
            yield from _recorrer(dato, profundidad + 1)
    elif dataclasses.is_dataclass(valor) and not isinstance(valor, type):
        for campo in dataclasses.fields(valor):
            yield from _recorrer(getattr(valor, campo.name), profundidad + 1)


def _usos_de_modulo(modulo) -> set[tuple[str, str, str]]:
    usos: set[tuple[str, str, str]] = set()
    for nombre, constante in vars(modulo).items():
        if nombre.startswith("_") or callable(constante) or isinstance(constante, type(sys)):
            continue
        if nombre == "TESORO_EEUU" and isinstance(constante, dict):
            usos |= {("FRED", codigo, f"Tesoro de EE.UU. {plazo}") for codigo, plazo in constante.items()}
        if "SVENSSON" in nombre and isinstance(constante, str):
            usos.add(("Reserva Federal", "feds200628", "Curva Svensson del Tesoro de EE.UU."))
        for dato in _recorrer(constante):
            if isinstance(dato, str):
                if PATRON_BDE.match(dato):
                    usos.add(("BCCh", dato, ""))
                elif PATRON_CMF.match(dato):
                    usos.add(("CMF", dato, ""))
            elif type(dato).__name__ == "Serie" and getattr(dato, "fuente", "") == "FRED":
                usos.add(("FRED", dato.codigo, getattr(dato, "nombre", "")))
            elif type(dato).__name__ == "Partida":
                usos.add(("BCCh", f"F022.{dato.codigo}.STO.Z.*.CLP.M", getattr(dato, "nombre", "")))
    return usos


def main() -> None:
    registro = []
    for proyecto, (carpeta, modulos) in PROYECTOS.items():
        ruta = str(REPOS / carpeta)
        sys.path.insert(0, ruta)
        usos: set[tuple[str, str, str]] = set()
        for nombre in modulos:
            try:
                usos |= _usos_de_modulo(importlib.import_module(nombre))
            except Exception as error:  # noqa: BLE001 - un proyecto ausente no debe frenar el resto
                print(f"{proyecto}: no se pudo leer {nombre} ({type(error).__name__}: {error})")
        sys.path.remove(ruta)
        # Los paquetes con el mismo nombre en dos repositorios no deben mezclarse.
        for nombre in list(sys.modules):
            if nombre.split(".")[0] in {m.split(".")[0] for m in modulos}:
                del sys.modules[nombre]
        print(f"{proyecto}: {len(usos)} series o patrones")
        registro += [{"proyecto": proyecto, "fuente": f, "codigo": c, "nombre": n} for f, c, n in sorted(usos)]
    destino = RAIZ / "generar" / "crudo" / "uso_proyectos.json"
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
