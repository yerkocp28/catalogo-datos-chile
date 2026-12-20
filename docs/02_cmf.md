# CMF: API BEST

La API BEST de la Comisión para el Mercado Financiero entrega las estadísticas del sistema
financiero supervisado:

- bancos, cooperativas, compañías de seguros y administradoras generales de fondos;
- mutuarias hipotecarias;
- emisores y operadores de tarjetas.

Para riesgo bancario es la fuente de los indicadores que el Banco Central no publica por institución:

- solvencia (Basilea III);
- mora de 90 días y cartera deteriorada;
- provisiones, rentabilidad y eficiencia;
- deuda y morosidad por comuna.

- **Servicio:** `https://apibest.cmfchile.cl/api/v1/`, con la clave en la cabecera `x-api-key`.
- **Rutas principales:**
  - `cuadros/data/<tag>/range/<desde>/<hasta>` pide un cuadro completo;
  - `series/data/<código>/range/<desde>/<hasta>` pide una serie;
  - `user/stats` muestra la cuota usada.
- **Clave:** gratuita y personal. `dsaplicado.cmf.leer_clave` la lee de `CMF_API_KEY` o del `.env`.
- **Límites:** 10 consultas por minuto, 100 por día y 3.000 por mes. Cada consulta cubre como máximo 12 meses, así que 10 años de un cuadro son 10 consultas.
- **Catálogo:** archivo público, sin clave ni gasto de cuota: `https://best-sbif-api.azurewebsites.net/public/descargar/archivo-publico/catalogo-csv`.
- **Tablas completas:**
  - [catalogo/cmf_series.csv](../catalogo/cmf_series.csv), una fila por serie;
  - [catalogo/cmf_cuadros.csv](../catalogo/cmf_cuadros.csv), una fila por cuadro, con número de series, frecuencia, unidad y si es por institución.

## Cuadros y series

La unidad de consulta conveniente es el **cuadro** (`tag_cuadro`). Un cuadro agrupa todas las series
de un indicador. En los cuadros por institución hay una serie por banco o entidad, y una sola
consulta trae todas.

| Código | Lectura |
|---|---|
| `CMF_CONT_MOR_90DMAS_CONSOL_COL_AGIFI_STO_RAZ_PORC_MONT` | Mora de 90 días o más, consolidada, sobre colocaciones totales · **AGIFI** por institución · saldo · razón en porcentaje · mensual |
| `CMF_CONT_MOR_90DMAS_CONSOL_COL_AGIFI_BCHI_STO_RAZ_PORC_MONT` | La misma serie para Banco de Chile (**BCHI**) |
| `CMF_BCOS_IND_BASILEA3_PATEFE_APR_AGIFI_STO_RAZ_PORC_MONT` | Patrimonio efectivo sobre activos ponderados por riesgo, por banco |
| `CMF_BCOS_IND_LIQ_LCR_STO_RAZ_PORC_MONT` | LCR del sistema (no hay versión por banco) |

El sufijo del cuadro indica la frecuencia:

- `MONT` es mensual;
- `QUAR` es trimestral;
- `DAYL` es diaria.

Cuando no lleva sufijo, el catálogo no informa la frecuencia; se conoce al consultar el cuadro. La
unidad va entre paréntesis al final del nombre del cuadro.

<!-- tabla:cmf_frecuencias -->
| Frecuencia | Cuadros | Series |
|---|---:|---:|
| Diaria | 23 | 127 |
| Mensual | 4.194 | 21.920 |
| No indicada | 1.009 | 13.143 |
| Trimestral | 147 | 2.819 |
<!-- fin:cmf_frecuencias -->

## Series por entidad y categoría

<!-- tabla:cmf_entidades -->
| Entidad | Actividad | Clientes | Cuentas y medios de pago | Desempeño | Género | Red de atención | Regional | Riesgo | Tasas de interés | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bancos | 3.744 | 1.218 | 3.032 | 348 | 140 | 5.828 | 49 | 10.858 | 753 | 25.970 |
| Administradoras Generales de Fondos | 4.681 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4.681 |
| Administradoras de Mutuos Hipotecarios Endosables | 2.855 | 0 | 0 | 0 | 40 | 0 | 0 | 56 | 3 | 2.954 |
| Compañías de Seguros | 2.434 | 0 | 0 | 231 | 0 | 0 | 0 | 154 | 0 | 2.819 |
| Emisores de Tarjetas de Crédito no Bancarias | 66 | 0 | 180 | 104 | 0 | 0 | 0 | 171 | 22 | 543 |
| Cooperativas | 80 | 66 | 0 | 48 | 24 | 158 | 0 | 78 | 60 | 514 |
| Varias entidades | 236 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 31 | 267 |
| Emisores de Tarjetas de Pago no Bancarias | 0 | 0 | 190 | 0 | 0 | 0 | 0 | 0 | 0 | 190 |
| Otros oferentes de crédito no bancario | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 49 | 49 |
| Operadores de Tarjetas de Pago | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| Mercado de seguros | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 11 |
| Total | 14.096 | 1.284 | 3.413 | 731 | 204 | 5.986 | 49 | 11.317 | 929 | 38.009 |
<!-- fin:cmf_entidades -->

«Varias entidades» reúne los cuadros comparativos entre tipos de entidad, por ejemplo las tasas
máximas convencionales y las tasas por tipo de oferente.

## Cuadros por entidad y categoría

La columna «Por institución» cuenta los cuadros que traen una serie por cada entidad supervisada.

<!-- tabla:cmf_cuadros -->
| Entidad | Categoría | Cuadros | Por institución |
|---|---|---:|---:|
| Administradoras Generales de Fondos | Actividad | 207 | 0 |
| Administradoras de Mutuos Hipotecarios Endosables | Actividad | 188 | 0 |
| Administradoras de Mutuos Hipotecarios Endosables | Género | 10 | 0 |
| Administradoras de Mutuos Hipotecarios Endosables | Riesgo | 2 | 0 |
| Administradoras de Mutuos Hipotecarios Endosables | Tasas de interés | 1 | 0 |
| Bancos | Actividad | 280 | 174 |
| Bancos | Clientes | 108 | 46 |
| Bancos | Cuentas y medios de pago | 232 | 106 |
| Bancos | Desempeño | 13 | 11 |
| Bancos | Género | 45 | 0 |
| Bancos | Red de atención | 1.139 | 467 |
| Bancos | Regional | 35 | 25 |
| Bancos | Riesgo | 2.676 | 1.883 |
| Bancos | Tasas de interés | 67 | 9 |
| Compañías de Seguros | Actividad | 125 | 91 |
| Compañías de Seguros | Desempeño | 12 | 6 |
| Compañías de Seguros | Riesgo | 10 | 4 |
| Cooperativas | Actividad | 14 | 12 |
| Cooperativas | Clientes | 23 | 0 |
| Cooperativas | Desempeño | 8 | 6 |
| Cooperativas | Género | 12 | 0 |
| Cooperativas | Red de atención | 36 | 34 |
| Cooperativas | Riesgo | 15 | 12 |
| Cooperativas | Tasas de interés | 6 | 0 |
| Emisores de Tarjetas de Crédito no Bancarias | Actividad | 6 | 4 |
| Emisores de Tarjetas de Crédito no Bancarias | Cuentas y medios de pago | 4 | 3 |
| Emisores de Tarjetas de Crédito no Bancarias | Desempeño | 6 | 4 |
| Emisores de Tarjetas de Crédito no Bancarias | Riesgo | 15 | 8 |
| Emisores de Tarjetas de Crédito no Bancarias | Tasas de interés | 3 | 0 |
| Emisores de Tarjetas de Pago no Bancarias | Cuentas y medios de pago | 24 | 20 |
| Mercado de seguros | Tasas de interés | 4 | 0 |
| Operadores de Tarjetas de Pago | Cuentas y medios de pago | 4 | 0 |
| Otros oferentes de crédito no bancario | Tasas de interés | 14 | 0 |
| Varias entidades | Actividad | 19 | 0 |
| Varias entidades | Tasas de interés | 10 | 0 |
<!-- fin:cmf_cuadros -->

## Instituciones con más series

Códigos de institución que aparecen dentro de los códigos de serie, después de `AGIFI_`:

- La lista incluye bancos que ya no existen, como BBVA, BCORP, BDES y BPARI, porque sus series históricas siguen publicadas.
- `TOT` es el total del sistema.

<!-- tabla:cmf_instituciones -->
| Código | Series |
|---|---:|
| BECH | 2.675 |
| BCHI | 1.447 |
| BSANT | 1.391 |
| BCI | 1.311 |
| BSCOT | 1.072 |
| BITAUCORP | 964 |
| BBVA | 962 |
| BCORP | 892 |
| BITAU | 671 |
| BDES | 659 |
| BICE | 582 |
| BSEC | 536 |
| BRIPL | 517 |
| BINTE | 462 |
| BPARI | 419 |
| BFALA | 370 |
| BCON | 352 |
| RBANK | 322 |
| HSBC | 213 |
| BBRA | 147 |
| BNARG | 146 |
| BBTGP | 130 |
| ABNAMRO | 120 |
| TANNERBD | 118 |
| JPMGC | 117 |
<!-- fin:cmf_instituciones -->

## Qué hay para riesgo bancario

| Necesidad | Dónde buscar en cmf_cuadros.csv |
|---|---|
| Solvencia por banco | Tags `CMF_BCOS_IND_BASILEA3_*`: patrimonio efectivo, capital básico y nivel 1 sobre APR |
| Mora y cartera deteriorada por banco y cartera | Tags `CMF_CONT_MOR_90DMAS_*` y `CMF_CONT_CARDETER_*`, para comercial (CCO), consumo (CCS), vivienda (CHV) y total |
| Provisiones | Tags `CMF_CONT_RIESGOCRED_PROV_*`, por cartera y banco |
| Rentabilidad y eficiencia | Categoría «Desempeño»: ROA y ROE antes y después de impuestos, gastos operacionales y gasto en pérdidas crediticias por institución |
| Liquidez | LCR y NSFR, solo para el sistema |
| Deuda y morosidad por territorio | 608 cuadros por comuna: 600 en la categoría «Riesgo» y 8 en «Regional» |
| Tasas de interés | Categoría «Tasas de interés»: por producto y tramo de monto. Solo 9 cuadros son por institución |
| Red de atención, cuentas y clientes | Sucursales, cajeros, cuentas corrientes y vista, tarjetas y número de deudores |
| Otras industrias | Seguros (actividad, desempeño, riesgo), AGF (inversiones de fondos), mutuarias y cooperativas |

## Ejemplo en Python

```python
from datetime import date
from dsaplicado import cmf

cliente = cmf.ClienteCMF()                       # lee la clave sin mostrarla
mora = cliente.cuadro("CMF_CONT_MOR_90DMAS_CONSOL_COL_AGIFI_STO_RAZ_PORC_MONT",
                      date(2024, 1, 1), date(2024, 12, 31))   # una consulta: 12 meses, todos los bancos
mora["institucion"] = mora.codigo_serie.map(cmf.codigo_institucion)

# Buscar cuadros sin gastar cuota:
import pandas as pd
cuadros = pd.read_csv("catalogo/cmf_cuadros.csv", encoding="utf-8-sig")
cuadros[cuadros.por_institucion & cuadros.nombre.str.contains("rentabilidad", case=False)]
```
