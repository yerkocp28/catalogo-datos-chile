"""Construye el catálogo normalizado, las tablas de la documentación y el explorador HTML.

Uso, desde la raíz de este repositorio, después de ``generar.descargar`` y ``generar.uso_proyectos``:

    python -m generar.construir

Lee ``generar/crudo`` y escribe:

- ``catalogo/*.csv``: una fila por serie (o por cuadro, publicación o categoría), en UTF-8 con BOM
  para que Excel muestre bien las tildes;
- ``catalogo/explorador.html``: buscador autónomo con todas las series, sin servidor ni internet;
- las tablas de resumen dentro de ``README.md`` y ``docs/*.md``, entre las marcas
  ``<!-- tabla:nombre -->`` y ``<!-- fin:nombre -->``.
"""

from __future__ import annotations

import base64
import gzip
import json
import re
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CRUDO = RAIZ / "generar" / "crudo"
CATALOGO = RAIZ / "catalogo"
PLANTILLA = RAIZ / "generar" / "plantilla_explorador.html"

HOY = date.today()

FRECUENCIAS_BDE = {"DAILY": "Diaria", "MONTHLY": "Mensual", "QUARTERLY": "Trimestral", "ANNUAL": "Anual"}

# Una serie está vigente si su último dato es más reciente que este plazo, según su frecuencia.
PLAZO_VIGENCIA = {"Diaria": 180, "Mensual": 365, "Trimestral": 550, "Anual": 1100, "Semanal": 180}

# Tema de cada prefijo de código del Banco Central. Se asignó leyendo los títulos de las series de cada prefijo.
TEMAS_BDE = {
    "F012": "Indicadores internacionales (FMI)",
    "F013": "Estabilidad financiera: volatilidad e índices bursátiles",
    "F019": "Economía internacional y materias primas",
    "F021": "Agregados monetarios",
    "F022": "Tasas de interés, operaciones del BCCh y balances bancarios",
    "F029": "Mercado cambiario formal, derivados e indicadores de estrés",
    "F032": "Cuentas nacionales: PIB por actividad e Imacec",
    "F033": "Cuentas nacionales: gasto, demanda e inversión",
    "F034": "Indicadores sectoriales, vivienda y comercio",
    "F035": "PIB regional",
    "F038": "Cuentas nacionales por sector institucional",
    "F039": "Stock de capital",
    "F049": "Mercado laboral y población",
    "F051": "Finanzas públicas",
    "F061": "Balanza de pagos",
    "F062": "Posición de inversión internacional y reservas",
    "F065": "Deuda externa",
    "F068": "Comercio exterior",
    "F072": "Tipos de cambio por moneda",
    "F073": "Tipo de cambio multilateral, UF e índices de precios externos",
    "F074": "Índice de precios al consumidor (IPC)",
    "F075": "Índice de precios del productor (IPP)",
    "F076": "Índice de precios al por mayor (IPM)",
    "F089": "Encuestas: expectativas, crédito bancario y empresas",
    "F099": "Derivados cambiarios: transacciones y saldos",
    "G034": "Indicadores sectoriales de gremios",
    "G049": "Índices de remuneraciones (INE)",
    "G073": "Medidas de inflación subyacente",
    "G089": "Índice mensual de confianza empresarial (IMCE)",
}

# Tercer segmento del código del Banco Central: qué mide la serie.
CONCEPTOS_BDE = {
    "STO": "saldo", "FLU": "flujo", "IND": "índice", "POR": "porcentaje", "PRE": "precio", "VAR": "variación",
    "V12": "variación 12 meses", "TIN": "tasa", "TIP": "tasa promedio", "TIS": "tasa mercado secundario",
    "TAS": "tasa", "TPR": "tasa promedio", "PON": "ponderador", "MED": "mediana", "PER25": "percentil 25",
    "PER50": "percentil 50", "PER75": "percentil 75", "PRO": "promedio", "PPO": "promedio ponderado",
    "INC": "incidencia", "PPIB18": "porcentaje del PIB",
}

# Sufijo de frecuencia en los cuadros de la CMF.
FRECUENCIAS_CMF = {"MONT": "Mensual", "QUAR": "Trimestral", "DAYL": "Diaria", "YEAR": "Anual", "SEMA": "Semanal"}

FRECUENCIAS_FRED = {"D": "Diaria", "W": "Semanal", "BW": "Quincenal", "M": "Mensual", "Q": "Trimestral",
                    "SA": "Semestral", "A": "Anual", "5Y": "Quinquenal"}


def _leer(nombre: str):
    return json.loads((CRUDO / nombre).read_text(encoding="utf-8"))


def _guardar_csv(tabla: pd.DataFrame, nombre: str) -> None:
    CATALOGO.mkdir(exist_ok=True)
    tabla.to_csv(CATALOGO / nombre, index=False, encoding="utf-8-sig")


def _vigente(fin: pd.Series, frecuencia: pd.Series) -> pd.Series:
    plazo = pd.to_timedelta(frecuencia.map(PLAZO_VIGENCIA).fillna(365), unit="D")
    return fin.notna() & (fin >= pd.Timestamp(HOY) - plazo)


def _uso() -> pd.DataFrame:
    ruta = CRUDO / "uso_proyectos.json"
    return pd.DataFrame(_leer("uso_proyectos.json")) if ruta.exists() else pd.DataFrame(
        columns=["proyecto", "fuente", "codigo", "nombre"])


def _proyectos_por_codigo(uso: pd.DataFrame, fuente: str, codigos: pd.Series) -> pd.Series:
    """Proyectos que usan cada código. Los patrones con * cubren todos los bancos de una partida."""
    propios = uso[uso.fuente == fuente]
    exactos = propios[~propios.codigo.str.contains(r"\*", regex=True)].groupby("codigo").proyecto.agg(
        lambda p: ", ".join(sorted(set(p))))
    resultado = codigos.map(exactos).fillna("")
    for patron, grupo in propios[propios.codigo.str.contains(r"\*", regex=True)].groupby("codigo"):
        expresion = "^" + re.escape(patron).replace(r"\*", "[A-Z0-9]+") + "$"
        coincide = codigos.str.match(expresion)
        nombres = ", ".join(sorted(set(grupo.proyecto)))
        resultado[coincide] = [", ".join(sorted(set(filter(None, (actual + ", " + nombres).split(", ")))))
                               for actual in resultado[coincide]]
    return resultado


# ---------------------------------------------------------------------------------------------------------------
# Banco Central de Chile
# ---------------------------------------------------------------------------------------------------------------

def catalogo_bde(uso: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for clave in FRECUENCIAS_BDE:
        ruta = CRUDO / f"bde_{clave.lower()}.json"
        if ruta.exists():
            filas += _leer(ruta.name)
    tabla = pd.DataFrame(filas)
    partes = tabla.seriesId.str.split(".")
    fecha = lambda columna: pd.to_datetime(tabla[columna], format="%d-%m-%Y", errors="coerce")  # noqa: E731
    bde = pd.DataFrame({
        "codigo": tabla.seriesId,
        "nombre": tabla.spanishTitle.str.strip(),
        "nombre_ingles": tabla.englishTitle.str.strip(),
        "frecuencia": tabla.frequencyCode.map(FRECUENCIAS_BDE),
        "inicio": fecha("firstObservation"),
        "fin": fecha("lastObservation"),
        "actualizada": fecha("updatedAt"),
        "prefijo": partes.str[0],
        "concepto": partes.str[2].map(CONCEPTOS_BDE).fillna(partes.str[2]),
    })
    bde["tema"] = bde.prefijo.map(TEMAS_BDE).fillna("Otros")
    bde["subtema"] = ""
    # F022 mezcla tasas, operaciones del BCCh, agregados bancarios y balances por banco. Cada regla
    # pisa a la anterior; el concepto TAS no basta para reconocer una tasa de interés, porque también
    # se usa para razones como la mora de 90 días.
    f022 = bde.prefijo == "F022"
    nombre = bde.nombre.str.lower()
    concepto_tasa = partes.str[2].isin(["TIN", "TIP", "TIS", "TAS", "TPR", "TIM", "TIX", "TIRE"])
    reglas = [
        (f022, "Mercado monetario y liquidez"),
        (f022 & nombre.str.contains("colocaci|depósito|ahorro"), "Colocaciones y depósitos del sistema"),
        (f022 & concepto_tasa & ~nombre.str.contains("mora"), "Tasas de interés"),
        (f022 & nombre.str.contains("licitaci"), "Licitaciones y operaciones del BCCh"),
        (f022 & nombre.str.contains(r"\bcmf\b"), "Indicadores de la CMF por región, sexo o tamaño"),
        (f022 & nombre.str.contains(r"estados? de (?:situaci|resultado)\w* por banco"), "Estados por banco"),
        (f022 & bde.codigo.str.match(r"^F022\.[A-Z0-9]+\.STO\.Z\.B[A-Z]{1,4}\.CLP\.M$"), "Balances por banco"),
    ]
    for condicion, subtema in reglas:
        bde.loc[condicion, "subtema"] = subtema
    bde["vigente"] = _vigente(bde.fin, bde.frecuencia)
    bde["usada_en"] = _proyectos_por_codigo(uso, "BCCh", bde.codigo)
    for columna in ("inicio", "fin", "actualizada"):
        bde[columna] = bde[columna].dt.strftime("%Y-%m-%d").fillna("")
    bde = bde.sort_values(["prefijo", "codigo"]).reset_index(drop=True)
    return bde[["codigo", "nombre", "nombre_ingles", "frecuencia", "inicio", "fin", "actualizada", "tema", "subtema",
                "concepto", "prefijo", "vigente", "usada_en"]]


# ---------------------------------------------------------------------------------------------------------------
# CMF
# ---------------------------------------------------------------------------------------------------------------

def _codigo_institucion(codigo: str) -> str:
    # En las tarjetas no bancarias por marca, el emisor va después de MRC_NUM (MRC no es una institución).
    marca = re.search(r"AGIFI_MRC_[A-Z]+_([A-Z0-9]+)_", codigo)
    if marca:
        return marca.group(1)
    coincidencia = re.search(r"AGIFI_([A-Z0-9]+?)_(?:STO|PORC|MM|FLU|NUM|RAZ)", codigo)
    return coincidencia.group(1) if coincidencia else ""


def _frecuencia_cmf(tag: str) -> str:
    for sufijo, nombre in FRECUENCIAS_CMF.items():
        if re.search(rf"_{sufijo}(_|$)", tag):
            return nombre
    return ""


def catalogo_cmf(uso: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    crudo = pd.read_csv(CRUDO / "cmf_catalogo.csv", sep=";", encoding="utf-8-sig", low_memory=False, dtype=str)
    crudo = crudo.fillna("")
    # Las entidades «Bancos, Cooperativas, ...» agrupan cuadros comparativos entre varios tipos de entidad.
    entidad = crudo.entidad_supervisada.where(~crudo.entidad_supervisada.str.contains(","), "Varias entidades")
    series = pd.DataFrame({
        "codigo": crudo.codigo_serie,
        "nombre": crudo.nombre_serie.str.strip(),
        "cuadro": crudo.tag_cuadro,
        "nombre_cuadro": crudo.nombre_cuadro.str.strip(),
        "entidad": entidad,
        "entidades_detalle": crudo.entidad_supervisada,
        "categoria": crudo.categorias_conceptuales,
        "frecuencia": crudo.tag_cuadro.map(_frecuencia_cmf),
        "unidad": crudo.nombre_cuadro.str.extract(r"\(([^()]*)\)\s*$")[0].fillna(""),
        "institucion": crudo.codigo_serie.map(_codigo_institucion),
    })
    uso_cmf = uso[uso.fuente == "CMF"]
    proyectos_cuadro = uso_cmf.groupby("codigo").proyecto.agg(lambda p: ", ".join(sorted(set(p))))
    series["usada_en"] = series.cuadro.map(proyectos_cuadro).fillna("")
    directas = series.codigo.map(proyectos_cuadro).fillna("")
    series.loc[directas != "", "usada_en"] = directas[directas != ""]
    series = series.sort_values(["entidad", "categoria", "cuadro", "codigo"]).reset_index(drop=True)

    cuadros = series.groupby("cuadro", sort=False).agg(
        nombre=("nombre_cuadro", "first"), entidad=("entidad", "first"), categoria=("categoria", "first"),
        frecuencia=("frecuencia", "first"), unidad=("unidad", "first"), n_series=("codigo", "size"),
        n_instituciones=("institucion", lambda s: s[s != ""].nunique()),
        usada_en=("usada_en", lambda s: ", ".join(sorted({p for v in s for p in v.split(", ") if p}))),
    ).reset_index().rename(columns={"cuadro": "tag"})
    cuadros["por_institucion"] = cuadros.n_instituciones > 0
    return series, cuadros


# ---------------------------------------------------------------------------------------------------------------
# FRED y mindicador
# ---------------------------------------------------------------------------------------------------------------

def catalogo_fred(uso: pd.DataFrame) -> dict[str, pd.DataFrame]:
    tablas: dict[str, pd.DataFrame] = {}
    if (CRUDO / "fred_releases.json").exists():
        publicaciones = pd.DataFrame(_leer("fred_releases.json"))
        tablas["publicaciones"] = pd.DataFrame({
            "id": publicaciones["id"], "nombre": publicaciones["name"], "n_series": publicaciones["n_series"],
            "comunicado_prensa": publicaciones.get("press_release", False),
            "enlace": publicaciones.get("link", "").fillna(""),
        }).sort_values("n_series", ascending=False).reset_index(drop=True)
    if (CRUDO / "fred_categorias.json").exists():
        categorias = pd.DataFrame(_leer("fred_categorias.json"))
        nombres = categorias.set_index("id")["name"]
        tablas["categorias"] = pd.DataFrame({
            "id": categorias["id"], "nivel": categorias["nivel"],
            "categoria_padre": categorias["parent_id"].map(nombres).fillna(""),
            "nombre": categorias["name"],
            "n_subcategorias": categorias.get("n_subcategorias", pd.Series(dtype=float)).fillna(0).astype(int),
            "n_series_directas": categorias.get("n_series_directas", pd.Series(dtype=float)).fillna(0).astype(int),
        })
    if (CRUDO / "fred_fuentes.json").exists():
        fuentes = pd.DataFrame(_leer("fred_fuentes.json"))
        tablas["fuentes"] = pd.DataFrame({"id": fuentes["id"], "nombre": fuentes["name"],
                                          "enlace": fuentes.get("link", "").fillna("")})
    if (CRUDO / "fred_chile.json").exists():
        chile = pd.DataFrame(_leer("fred_chile.json"))
        chile = pd.DataFrame({
            "codigo": chile["id"], "nombre": chile["title"],
            "frecuencia": chile["frequency_short"].map(FRECUENCIAS_FRED).fillna(chile["frequency"]),
            "unidad": chile["units"], "ajuste_estacional": chile["seasonal_adjustment_short"],
            "inicio": chile["observation_start"], "fin": chile["observation_end"],
            "actualizada": chile["last_updated"].str[:10], "popularidad": chile["popularity"],
        })
        chile["vigente"] = _vigente(pd.to_datetime(chile.fin, errors="coerce"), chile.frecuencia)
        tablas["chile"] = chile.sort_values("popularidad", ascending=False).reset_index(drop=True)
    usadas = uso[uso.fuente == "FRED"].groupby("codigo").agg(
        nombre=("nombre", "first"), usada_en=("proyecto", lambda p: ", ".join(sorted(set(p))))).reset_index()
    tablas["usadas"] = usadas
    return tablas


def catalogo_mindicador() -> pd.DataFrame:
    if not (CRUDO / "mindicador.json").exists():
        return pd.DataFrame()
    datos = _leer("mindicador.json")
    filas = [{"codigo": v["codigo"], "nombre": v["nombre"], "unidad": v["unidad_medida"],
              "ultima_fecha": str(v["fecha"])[:10], "ultimo_valor": v["valor"]}
             for v in datos.values() if isinstance(v, dict) and "codigo" in v]
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------------------------------------------
# Resúmenes y documentación
# ---------------------------------------------------------------------------------------------------------------

def _miles(valor) -> str:
    return f"{int(valor):,}".replace(",", ".")


def _tabla_md(tabla: pd.DataFrame) -> str:
    def celda(valor) -> str:
        if isinstance(valor, bool):
            return "sí" if valor else "no"
        if isinstance(valor, (int,)) or (hasattr(valor, "dtype") and str(valor.dtype).startswith("int")):
            return _miles(valor)
        return str(valor).replace("|", "\\|")

    columnas = list(tabla.columns)
    lineas = ["| " + " | ".join(columnas) + " |",
              "|" + "|".join("---:" if pd.api.types.is_numeric_dtype(tabla[c]) else "---" for c in columnas) + "|"]
    for fila in tabla.itertuples(index=False):
        lineas.append("| " + " | ".join(celda(v) for v in fila) + " |")
    return "\n".join(lineas)


def _reemplazar_tablas(ruta: Path, tablas: dict[str, str]) -> None:
    if not ruta.exists():
        return
    texto = ruta.read_text(encoding="utf-8")
    for nombre, contenido in tablas.items():
        patron = re.compile(rf"(<!-- tabla:{nombre} -->\n)(?:.*?\n)?(<!-- fin:{nombre} -->)", re.S)
        texto = patron.sub(lambda m: m.group(1) + contenido + "\n" + m.group(2), texto)
    ruta.write_bytes(texto.encode("utf-8"))  # write_text dejaría CRLF en Windows


def resumenes(bde, cmf_series, cmf_cuadros, fred, mindicador, uso) -> dict[str, str]:
    tablas: dict[str, str] = {}

    # Resumen general por fuente.
    filas = [
        {"Fuente": "Banco Central de Chile (BDE)", "Series": len(bde), "Vigentes": int(bde.vigente.sum()),
         "Agrupación": f"{bde.tema.nunique()} temas", "Usadas en proyectos": int((bde.usada_en != "").sum())},
        {"Fuente": "CMF (API BEST)", "Series": len(cmf_series), "Vigentes": None,
         "Agrupación": f"{len(cmf_cuadros):,} cuadros".replace(",", "."),
         "Usadas en proyectos": int((cmf_series.usada_en != "").sum())},
    ]
    if "chile" in fred:
        filas.append({"Fuente": "FRED (series sobre Chile)", "Series": len(fred["chile"]),
                      "Vigentes": int(fred["chile"].vigente.sum()),
                      "Agrupación": f"{len(fred.get('publicaciones', [])):,} publicaciones".replace(",", "."),
                      "Usadas en proyectos": len(fred["usadas"])})
    if len(mindicador):
        filas.append({"Fuente": "mindicador.cl", "Series": len(mindicador), "Vigentes": len(mindicador),
                      "Agrupación": "indicadores diarios y mensuales", "Usadas en proyectos": 0})
    general = pd.DataFrame(filas)
    general["Vigentes"] = general["Vigentes"].map(lambda v: "—" if pd.isna(v) else _miles(v))
    tablas["fuentes"] = _tabla_md(general)
    _guardar_csv(general, "resumen_fuentes.csv")

    # Banco Central por tema y frecuencia.
    pivote = bde.pivot_table(index=["prefijo", "tema"], columns="frecuencia", values="codigo", aggfunc="count",
                             fill_value=0)
    pivote = pivote.reindex(columns=[f for f in FRECUENCIAS_BDE.values() if f in pivote.columns])
    pivote["Total"] = pivote.sum(axis=1)
    pivote["Vigentes"] = bde.groupby(["prefijo", "tema"]).vigente.sum()
    pivote["Usadas"] = bde.assign(u=bde.usada_en != "").groupby(["prefijo", "tema"]).u.sum()
    pivote = pivote.reset_index().rename(columns={"prefijo": "Prefijo", "tema": "Tema"})
    tablas["bde_temas"] = _tabla_md(pivote)
    _guardar_csv(pivote, "resumen_bde_temas.csv")

    f022 = bde[bde.prefijo == "F022"].groupby("subtema").agg(Series=("codigo", "size"),
                                                             Vigentes=("vigente", "sum")).reset_index()
    tablas["bde_f022"] = _tabla_md(f022.rename(columns={"subtema": "Subtema de F022"}))

    # CMF por entidad y categoría.
    cruce = cmf_series.pivot_table(index="entidad", columns="categoria", values="codigo", aggfunc="count",
                                   fill_value=0)
    cruce["Total"] = cruce.sum(axis=1)
    cruce = cruce.sort_values("Total", ascending=False)
    cruce.loc["Total"] = cruce.sum()
    tablas["cmf_entidades"] = _tabla_md(cruce.reset_index().rename(columns={"entidad": "Entidad"}))
    _guardar_csv(cruce.reset_index(), "resumen_cmf_entidades.csv")

    por_cuadro = cmf_cuadros.groupby(["entidad", "categoria"]).agg(
        Cuadros=("tag", "size"), Por_institucion=("por_institucion", "sum")).reset_index()
    por_cuadro = por_cuadro.rename(columns={"entidad": "Entidad", "categoria": "Categoría",
                                            "Por_institucion": "Por institución"})
    tablas["cmf_cuadros"] = _tabla_md(por_cuadro)

    frecuencia = cmf_cuadros.assign(frecuencia=cmf_cuadros.frecuencia.replace("", "No indicada")).groupby(
        "frecuencia").agg(Cuadros=("tag", "size"), Series=("n_series", "sum")).reset_index()
    tablas["cmf_frecuencias"] = _tabla_md(frecuencia.rename(columns={"frecuencia": "Frecuencia"}))

    instituciones = cmf_series[cmf_series.institucion != ""].groupby("institucion").agg(
        Series=("codigo", "size")).sort_values("Series", ascending=False).head(25)
    tablas["cmf_instituciones"] = _tabla_md(instituciones.reset_index().rename(columns={"institucion": "Código"}))

    # FRED.
    if "publicaciones" in fred:
        top = fred["publicaciones"].head(25)[["id", "nombre", "n_series"]].rename(
            columns={"id": "Id", "nombre": "Publicación", "n_series": "Series"}).astype({"Id": str})
        tablas["fred_publicaciones"] = _tabla_md(top)
    if "categorias" in fred:
        nivel1 = fred["categorias"][fred["categorias"].nivel == 1][["id", "nombre"]]
        hijas = fred["categorias"][fred["categorias"].nivel == 2].groupby("categoria_padre").agg(
            Subcategorías=("nombre", "size"), Ejemplos=("nombre", lambda s: ", ".join(s.head(4))))
        nivel1 = nivel1.merge(hijas, left_on="nombre", right_index=True, how="left").rename(
            columns={"id": "Id", "nombre": "Categoría"})
        nivel1["Subcategorías"] = nivel1["Subcategorías"].fillna(0).astype(int)
        nivel1["Id"] = nivel1["Id"].astype(str)
        tablas["fred_categorias"] = _tabla_md(nivel1)
    if "chile" in fred:
        chile = fred["chile"]
        por_frecuencia = chile.groupby("frecuencia").agg(Series=("codigo", "size"),
                                                         Vigentes=("vigente", "sum")).reset_index()
        tablas["fred_chile_frecuencias"] = _tabla_md(por_frecuencia.rename(columns={"frecuencia": "Frecuencia"}))
        populares = chile.head(20)[["codigo", "nombre", "frecuencia", "inicio", "fin"]].rename(
            columns={"codigo": "Código", "nombre": "Serie", "frecuencia": "Frecuencia", "inicio": "Desde",
                     "fin": "Hasta"})
        tablas["fred_chile_populares"] = _tabla_md(populares)
    if len(fred.get("usadas", [])):
        tablas["fred_usadas"] = _tabla_md(fred["usadas"].rename(
            columns={"codigo": "Código", "nombre": "Serie", "usada_en": "Usada en"}))

    if len(mindicador):
        tablas["mindicador"] = _tabla_md(mindicador[["codigo", "nombre", "unidad"]].rename(
            columns={"codigo": "Código", "nombre": "Indicador", "unidad": "Unidad"}))

    # Uso por proyecto.
    conteo = uso.assign(patron=uso.codigo.str.contains(r"\*", regex=True)).groupby(["proyecto", "fuente"]).agg(
        Series=("codigo", "size"), Patrones=("patron", "sum")).reset_index()
    conteo["Series"] = conteo["Series"] - conteo["Patrones"]
    tablas["uso_proyectos"] = _tabla_md(conteo.rename(columns={
        "proyecto": "Proyecto", "fuente": "Fuente", "Patrones": "Partidas por banco"}))
    return tablas


# ---------------------------------------------------------------------------------------------------------------
# Explorador HTML
# ---------------------------------------------------------------------------------------------------------------

def _codificar(valores: pd.Series, diccionario: list[str], indice: dict[str, int]) -> list[int]:
    salida = []
    for valor in valores.fillna("").astype(str):
        if valor not in indice:
            indice[valor] = len(diccionario)
            diccionario.append(valor)
        salida.append(indice[valor])
    return salida


def explorador(bde, cmf_series, cmf_cuadros, fred, mindicador) -> None:
    """Escribe catalogo/explorador.html con todas las series comprimidas dentro del archivo."""
    diccionario: list[str] = []
    indice: dict[str, int] = {}
    bloques = []

    def bloque(fuente, codigo, nombre, grupo, detalle, frecuencia, inicio, fin, vigente, usada):
        n = len(codigo)
        bloques.append({
            "fuente": fuente,
            "codigo": list(codigo),
            "nombre": list(nombre),
            "grupo": _codificar(grupo, diccionario, indice),
            "detalle": _codificar(detalle, diccionario, indice),
            "frecuencia": _codificar(frecuencia, diccionario, indice),
            "inicio": list(inicio.fillna("")) if inicio is not None else [""] * n,
            "fin": list(fin.fillna("")) if fin is not None else [""] * n,
            "vigente": [int(v) if v is not None else -1 for v in vigente] if vigente is not None else [-1] * n,
            "usada": _codificar(usada, diccionario, indice),
        })

    bloque("BCCh", bde.codigo, bde.nombre, bde.tema, bde.subtema, bde.frecuencia, bde.inicio, bde.fin,
           bde.vigente, bde.usada_en)
    bloque("CMF", cmf_series.codigo, cmf_series.nombre, cmf_series.entidad + " · " + cmf_series.categoria,
           cmf_series.nombre_cuadro, cmf_series.frecuencia.replace("", "No indicada"), None, None, None,
           cmf_series.usada_en)
    if "chile" in fred:
        chile = fred["chile"].merge(fred["usadas"][["codigo", "usada_en"]], on="codigo", how="left")
        bloque("FRED", chile.codigo, chile.nombre, pd.Series(["Series sobre Chile"] * len(chile)), chile.unidad,
               chile.frecuencia, chile.inicio, chile.fin, chile.vigente, chile.usada_en.fillna(""))
        otras = fred["usadas"][~fred["usadas"].codigo.isin(chile.codigo)]
        if len(otras):
            bloque("FRED", otras.codigo, otras.nombre, pd.Series(["Usadas en proyectos"] * len(otras)),
                   pd.Series([""] * len(otras)), pd.Series(["Diaria"] * len(otras)), None, None, None,
                   otras.usada_en)
    if len(mindicador):
        bloque("mindicador", mindicador.codigo, mindicador.nombre, pd.Series(["Indicadores"] * len(mindicador)),
               mindicador.unidad, pd.Series(["Diaria"] * len(mindicador)), None, mindicador.ultima_fecha,
               [1] * len(mindicador), pd.Series([""] * len(mindicador)))

    datos = {"generado": HOY.isoformat(), "diccionario": diccionario, "bloques": bloques,
             "resumen": {"cuadros_cmf": len(cmf_cuadros),
                         "publicaciones_fred": len(fred.get("publicaciones", [])),
                         "categorias_fred": int((fred["categorias"].nivel == 1).sum()) if "categorias" in fred else 0}}
    comprimido = gzip.compress(json.dumps(datos, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), 9)
    html = PLANTILLA.read_text(encoding="utf-8")
    html = html.replace("__DATOS__", base64.b64encode(comprimido).decode("ascii"))
    html = html.replace("__FECHA__", HOY.strftime("%d-%m-%Y"))
    (CATALOGO / "explorador.html").write_bytes(html.encode("utf-8"))
    print(f"explorador.html: {len(html) / 1e6:.1f} MB")


def main() -> None:
    uso = _uso()
    bde = catalogo_bde(uso)
    cmf_series, cmf_cuadros = catalogo_cmf(uso)
    fred = catalogo_fred(uso)
    mindicador = catalogo_mindicador()

    _guardar_csv(bde, "bde_series.csv")
    _guardar_csv(cmf_series.drop(columns=["entidades_detalle"]), "cmf_series.csv")
    _guardar_csv(cmf_cuadros, "cmf_cuadros.csv")
    for nombre, tabla in fred.items():
        _guardar_csv(tabla, f"fred_{nombre if nombre != 'chile' else 'series_chile'}.csv")
    if len(mindicador):
        _guardar_csv(mindicador, "mindicador.csv")
    _guardar_csv(uso, "uso_proyectos.csv")

    tablas = resumenes(bde, cmf_series, cmf_cuadros, fred, mindicador, uso)
    for ruta in [RAIZ / "README.md", *sorted((RAIZ / "docs").glob("*.md"))]:
        _reemplazar_tablas(ruta, tablas)
    if PLANTILLA.exists():
        explorador(bde, cmf_series, cmf_cuadros, fred, mindicador)
    print(f"BDE {len(bde):,} · CMF {len(cmf_series):,} series en {len(cmf_cuadros):,} cuadros · "
          f"FRED Chile {len(fred.get('chile', [])):,} · mindicador {len(mindicador)}")


if __name__ == "__main__":
    main()
