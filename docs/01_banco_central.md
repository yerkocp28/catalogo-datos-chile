# Banco Central de Chile: Base de Datos Estadísticos (BDE)

La BDE es la fuente más amplia: cuentas nacionales, precios, tasas de interés, sector externo,
finanzas públicas, encuestas y los balances mensuales de cada banco. Todo se pide por código de serie.

- **Servicio:** `https://si3.bcentral.cl/SieteRestWS/SieteRestWS.ashx`
- **Funciones:**
  - `SearchSeries` lista el catálogo de una frecuencia;
  - `GetSeries` entrega los datos de una serie entre dos fechas.
- **Clave:** token personal y gratuito. `dsaplicado.bcch.leer_token` lo busca en la variable `BCCH_TOKEN`, en el `.env` o en `api_banco_central.txt`, sin mostrarlo.
- **Límite:** no hay uno publicado. `ClienteBCCh` espera entre 0,3 y 1 segundo entre consultas.
- **Tabla completa:** [catalogo/bde_series.csv](../catalogo/bde_series.csv), con una fila por serie y estas columnas:
  - código y nombre en español e inglés;
  - frecuencia y fechas del primer y del último dato;
  - tema, subtema y concepto;
  - vigencia y proyectos que la usan.

## Cómo leer un código

Los códigos tienen segmentos separados por puntos. El primero es el tema, el segundo la variable
y el tercero lo que se mide. El último segmento es siempre la frecuencia.

| Código | Lectura |
|---|---|
| `F022.TPM.TIN.D001.NO.Z.D` | **F022** tasas · **TPM** política monetaria · **TIN** tasa · **D001** a 1 día · **NO** nominal en pesos · **D** diaria |
| `F022.SPC.TIN.AN02.NO.Z.D` | Swap promedio cámara en pesos a 2 años, diaria |
| `F022.BUF.TIS.AN05.UF.Z.D` | Bonos en UF a 5 años en mercado secundario (**TIS**), diaria |
| `F022.COL.STO.Z.BSAN.CLP.M` | **COL** colocaciones · **STO** saldo · **BSAN** Banco Santander · en pesos · mensual |
| `F073.UFF.PRE.Z.D` | Valor de la UF (**PRE** precio), diaria |

Las partidas por banco siguen el patrón `F022.<partida>.STO.Z.<banco>.CLP.M`:

- Los bancos vigentes usan los códigos BDCH, BSAN, BEST, BBCI, BIYC, BSCO, BBIC, BCON, BINT, BFAL, BRIP, BTAN, BTPO, BBTG, BHS, BJPM, BCHI y BCC.
- Cuidado con BCHI: en la BDE es Bank of China, y Banco de Chile es BDCH. En la CMF, en cambio, BCHI es Banco de Chile.
- Los bancos que ya desaparecieron conservan su historia: BBVA, BCOR, BPEN, BSEC y otros.
- El sistema completo usa `Z` en lugar del código de banco. En algunas partidas esa serie no coincide con la suma de los bancos; el benchmark bancario calcula el sistema como esa suma.

## Temas

El tema sale del prefijo del código. Se asignó leyendo los títulos de las series de cada prefijo.

<!-- tabla:bde_temas -->
| Prefijo | Tema | Diaria | Mensual | Trimestral | Anual | Total | Vigentes | Usadas |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F012 | Indicadores internacionales (FMI) | 0 | 0 | 0 | 1 | 1 | 1 | 0 |
| F013 | Estabilidad financiera: volatilidad e índices bursátiles | 0 | 8 | 0 | 0 | 8 | 8 | 0 |
| F019 | Economía internacional y materias primas | 57 | 156 | 29 | 70 | 312 | 280 | 9 |
| F021 | Agregados monetarios | 25 | 179 | 3 | 5 | 212 | 133 | 0 |
| F022 | Tasas de interés, operaciones del BCCh y balances bancarios | 741 | 2.002 | 6 | 66 | 2.815 | 1.762 | 1.370 |
| F029 | Mercado cambiario formal, derivados e indicadores de estrés | 14 | 317 | 10 | 0 | 341 | 299 | 0 |
| F032 | Cuentas nacionales: PIB por actividad e Imacec | 0 | 274 | 1.345 | 365 | 1.984 | 474 | 4 |
| F033 | Cuentas nacionales: gasto, demanda e inversión | 0 | 0 | 1.547 | 993 | 2.540 | 552 | 0 |
| F034 | Indicadores sectoriales, vivienda y comercio | 38 | 843 | 72 | 313 | 1.266 | 1.123 | 5 |
| F035 | PIB regional | 0 | 194 | 432 | 2.731 | 3.357 | 1.964 | 0 |
| F038 | Cuentas nacionales por sector institucional | 0 | 0 | 4.024 | 0 | 4.024 | 1.537 | 0 |
| F039 | Stock de capital | 0 | 0 | 0 | 232 | 232 | 82 | 0 |
| F049 | Mercado laboral y población | 0 | 479 | 54 | 302 | 835 | 525 | 1 |
| F051 | Finanzas públicas | 0 | 412 | 278 | 132 | 822 | 656 | 0 |
| F061 | Balanza de pagos | 0 | 237 | 119 | 359 | 715 | 0 | 0 |
| F062 | Posición de inversión internacional y reservas | 1 | 9 | 57 | 0 | 67 | 41 | 0 |
| F065 | Deuda externa | 0 | 124 | 91 | 0 | 215 | 1 | 0 |
| F068 | Comercio exterior | 126 | 465 | 326 | 218 | 1.135 | 1.007 | 0 |
| F072 | Tipos de cambio por moneda | 125 | 0 | 0 | 0 | 125 | 118 | 6 |
| F073 | Tipo de cambio multilateral, UF e índices de precios externos | 7 | 32 | 0 | 29 | 68 | 33 | 4 |
| F074 | Índice de precios al consumidor (IPC) | 0 | 359 | 0 | 1 | 360 | 61 | 2 |
| F075 | Índice de precios del productor (IPP) | 0 | 554 | 0 | 0 | 554 | 5 | 0 |
| F076 | Índice de precios al por mayor (IPM) | 0 | 1.047 | 0 | 0 | 1.047 | 0 | 0 |
| F089 | Encuestas: expectativas, crédito bancario y empresas | 36 | 201 | 426 | 0 | 663 | 553 | 7 |
| F099 | Derivados cambiarios: transacciones y saldos | 704 | 1.252 | 0 | 0 | 1.956 | 1.947 | 0 |
| G034 | Indicadores sectoriales de gremios | 0 | 10 | 0 | 0 | 10 | 2 | 0 |
| G049 | Índices de remuneraciones (INE) | 0 | 108 | 0 | 0 | 108 | 86 | 0 |
| G073 | Medidas de inflación subyacente | 1 | 48 | 0 | 0 | 49 | 25 | 4 |
| G089 | Índice mensual de confianza empresarial (IMCE) | 0 | 54 | 0 | 0 | 54 | 54 | 0 |
<!-- fin:bde_temas -->

Algunas series trimestrales y anuales aparecen como no vigentes:

- 1.708 series trimestrales terminan en 2021. Son versiones antiguas de las cuentas nacionales, casi todas de F038, F032 y F033 con referencia 2013 o publicadas antes de 2022. Suelen tener una versión actual en el mismo tema, con otro código.
- Algunas series anuales llegan a 2030, 2035 o 2070 porque son proyecciones.

### Dentro de F022

F022 reúne casi todo lo bancario y monetario. Se divide así:

<!-- tabla:bde_f022 -->
| Subtema de F022 | Series | Vigentes |
|---|---:|---:|
| Balances por banco | 1.290 | 774 |
| Colocaciones y depósitos del sistema | 200 | 182 |
| Indicadores de la CMF por región, sexo o tamaño | 297 | 297 |
| Licitaciones y operaciones del BCCh | 387 | 66 |
| Mercado monetario y liquidez | 416 | 260 |
| Tasas de interés | 225 | 183 |
<!-- fin:bde_f022 -->

## Series más útiles para riesgo financiero y banca

| Necesidad | Dónde buscar | Ejemplos |
|---|---|---|
| Curva en pesos y UF | F022, concepto tasa | TPM `F022.TPM.TIN.D001.NO.Z.D`, swaps `F022.SPC.TIN.*`, bonos `F022.BCLP.TIS.*` y `F022.BUF.TIS.*` |
| Inflación y UF | F074, G073, F073 | IPC 12 meses `F074.IPC.V12.Z.EP23.C.M`, IPC sin volátiles en G073, UF `F073.UFF.PRE.Z.D` |
| Balance y resultados por banco | F022, subtema «Balances por banco» | 42 partidas × 30 bancos desde 2008: activos, colocaciones por cartera, depósitos, margen, gasto en provisiones |
| Mora del sistema | F022 y F029 | Índices de mora por cartera `F022.IM1.IND.Z.Z.Z.M` a `IM4`; indicadores de solidez `F029.ISF01.POR.Z.T` en adelante |
| Mora por región | F022, subtema «Indicadores de la CMF…» | Deuda con mora de 90 días o más en las 16 regiones, mensual desde 2008, para consumo (`F022.DCS90*`), comercial (`F022.DCM90*`) y vivienda (`F022.DV90*`). Son datos de la CMF que la BDE republica |
| Tasas de colocación | F022, concepto tasa promedio | Comerciales, consumo y vivienda por plazo y moneda (`F022.COM.TIP.*`, `F022.VIV.TIP.*`) |
| Crédito hipotecario | F022 y F034 | Plazo de los créditos `F022.PZCHV.*`, LTV `F034.RPV.*`, índice de precios de vivienda `F034.IPV.*` |
| Condiciones de crédito | F089, encuesta ECB | 415 series trimestrales de la Encuesta de Crédito Bancario: oferta, demanda y factores, para personas y empresas |
| Expectativas | F089 (EEE y EOF) | Inflación, TPM, tipo de cambio y tasas esperadas, en mediana |
| Estrés e incertidumbre | F029 | Índice de Stress Local `F029.ISL.IND.TOT.D`, incertidumbre diaria `F029.IDIE.IND.TOT.D` |
| Actividad | F032, F035 | Imacec por sector `F032.IMC.*` y PIB regional |
| Empleo | F049, G049 | Fuerza de trabajo, desocupación por región, remuneraciones |
| Derivados y mercado cambiario | F029, F099 | Posiciones y suscripciones de forwards por contraparte |

## Ejemplo en Python

```python
from datetime import date
from dsaplicado import bcch

cliente = bcch.ClienteBCCh()                     # lee el token sin mostrarlo
tpm = cliente.serie("F022.TPM.TIN.D001.NO.Z.D", date(2015, 1, 1), date.today())

# Buscar en el catálogo local en vez de la API:
import pandas as pd
bde = pd.read_csv("catalogo/bde_series.csv", encoding="utf-8-sig")
bde[bde.nombre.str.contains("swap", case=False) & bde.vigente]
```
