# FRED: Reserva Federal de St. Louis

FRED reúne 853.620 series de EE.UU. y del mundo, en 340 publicaciones de 128 fuentes. En los
proyectos se usa para la curva del Tesoro de EE.UU. (DGS1MO a DGS30), el VIX y el dólar global.
También tiene series internacionales sobre Chile, por ejemplo de la OCDE, el FMI y el BIS.

- **Servicio:** `https://api.stlouisfed.org/fred/`.
- **Rutas principales:**
  - `series/observations` entrega los datos de una serie;
  - `series/search` busca por texto;
  - `release/series` y `category/series` listan las series de una publicación o de una categoría.
- **Clave:** gratuita, en fredaccount.stlouisfed.org. `dsaplicado.datos.leer_clave_fred` la lee de `FRED_API_KEY` o del `.env`. Sin clave, la descarga directa en CSV fue rechazada para programas desde diciembre de 2026.
- **Límite:** 120 consultas por minuto.
- **Tablas:**
  - [fred_categorias.csv](../catalogo/fred_categorias.csv): las categorías de primer y segundo nivel;
  - [fred_publicaciones.csv](../catalogo/fred_publicaciones.csv): todas las publicaciones con su número de series;
  - [fred_fuentes.csv](../catalogo/fred_fuentes.csv): las instituciones que publican;
  - [fred_series_chile.csv](../catalogo/fred_series_chile.csv): las series que mencionan a Chile;
  - [fred_usadas.csv](../catalogo/fred_usadas.csv): las series que piden los proyectos.

La API no permite listar todas las series de una vez. Este catálogo trae la estructura completa y
las series relevantes para Chile. Para buscar otra cosa, usa `series/search` o el buscador de
fred.stlouisfed.org.

## Categorías

<!-- tabla:fred_categorias -->
| Id | Categoría | Subcategorías | Ejemplos |
|---|---|---:|---|
| 32991 | Money, Banking, & Finance | 7 | Interest Rates, Exchange Rates, Monetary Data, Financial Indicators |
| 10 | Population, Employment, & Labor Markets | 12 | Current Population Survey (Household Survey), Current Employment Statistics (Establishment Survey), ADP Employment, Education |
| 32992 | National Accounts | 4 | National Income & Product Accounts, Federal Government Debt, Flow of Funds, U.S. Trade & International Transactions |
| 1 | Production & Business Activity | 16 | Business Cycle Expansions & Contractions, Business Surveys, Construction, Emissions |
| 32455 | Prices | 8 | Commodities, Consumer Price Indexes (CPI and PCE), Cryptocurrencies, Employment Cost Index |
| 32263 | International Data | 4 | Countries, Geography, Indicators, Institutions |
| 3008 | U.S. Regional Data | 6 | States, Census Regions, BEA Regions, BLS Regions |
| 33060 | Academic Data | 16 | Banking and Monetary Statistics, 1914-1941, Daily Federal Funds Rate, 1928-54, Data on the nominal term structure model from Kim and Wright, Economic Policy Uncertainty |
<!-- fin:fred_categorias -->

## Publicaciones con más series

<!-- tabla:fred_publicaciones -->
| Id | Publicación | Series |
|---|---|---:|
| 346 | Small Area Income and Poverty Estimates | 81.007 |
| 205 | Main Economic Indicators | 80.216 |
| 429 | County Population Estimates By Race And Ethnicity | 65.971 |
| 462 | Housing Inventory Core Metrics | 64.459 |
| 308 | State and Metro Area Employment, Hours, and Earnings | 62.144 |
| 52 | Z.1 Financial Accounts of the United States | 48.690 |
| 397 | Gross Domestic Product by County | 26.806 |
| 116 | Unemployment in States and Local Areas (all other areas) | 26.010 |
| 463 | Market Hotness Index | 26.000 |
| 358 | Number of Exporters and Known Value for All Countries on a State-by-State Basis | 21.379 |
| 140 | Gross Domestic Product by State | 20.520 |
| 490 | Industry Productivity | 19.545 |
| 479 | Consumer Expenditure Surveys | 18.514 |
| 53 | Gross Domestic Product | 12.715 |
| 46 | Producer Price Index | 12.323 |
| 370 | Financial Access Survey | 9.793 |
| 330 | Educational Attainment | 9.741 |
| 328 | Nasdaq Daily Index Data | 9.702 |
| 275 | Global Financial Development | 9.378 |
| 112 | State Employment and Unemployment | 9.014 |
| 362 | Quarterly Census of Employment and Wages | 7.714 |
| 251 | Harmonized Indices of Consumer Prices (HICP) | 7.598 |
| 234 | World Development Indicators | 7.375 |
| 175 | Personal Income by County | 6.689 |
| 289 | Service Annual Survey | 6.302 |
<!-- fin:fred_publicaciones -->

## Series sobre Chile

Son las series que devuelve `series/search` al buscar «Chile», ordenadas por popularidad en FRED.
Incluyen tasas, precios, comercio, mercado laboral y cuentas nacionales, en versiones comparables
entre países.

<!-- tabla:fred_chile_frecuencias -->
| Frecuencia | Series | Vigentes |
|---|---:|---:|
| Anual | 894 | 426 |
| Diaria | 39 | 36 |
| Mensual | 703 | 450 |
| Quinquenal | 4 | 0 |
| Semanal | 2 | 0 |
| Trimestral | 817 | 425 |
<!-- fin:fred_chile_frecuencias -->

Las más consultadas:

<!-- tabla:fred_chile_populares -->
| Código | Serie | Frecuencia | Desde | Hasta |
|---|---|---|---|---|
| GEPUCURRENT | Global Economic Policy Uncertainty Index: Current Price Adjusted GDP | Mensual | 1997-01-01 | 2026-11-01 |
| TWEXB | Trade Weighted U.S. Dollar Index: Broad, Goods (DISCONTINUED) | Semanal | 1995-01-04 | 2020-01-01 |
| CCUSMA02CLM618N | Currency Conversions: US Dollar Exchange Rate: Average of Daily Rates: National Currency: USD for Chile | Mensual | 1957-01-01 | 2026-11-01 |
| IRLTLT01CLM156N | Interest Rates: Long-Term Government Bond Yields: 10-Year: Main (Including Benchmark) for Chile | Mensual | 2004-07-01 | 2026-11-01 |
| GEPUPPP | Global Economic Policy Uncertainty Index: PPP-Adjusted GDP | Mensual | 1997-01-01 | 2026-11-01 |
| FPCPITOTLZGCHL | Inflation, consumer prices for Chile | Anual | 1971-01-01 | 2025-01-01 |
| IRSTCI01CLM156N | Interest Rates: Immediate Rates (< 24 Hours): Call Money/Interbank Rate: Total for Chile | Mensual | 1996-01-01 | 2026-10-01 |
| TWEXBPA | Real Broad Dollar Index (Goods Only) (DISCONTINUED) | Mensual | 1973-01-01 | 2019-12-01 |
| IR3TIB01CLM156N | Interest Rates: 3-Month or 90-Day Rates and Yields: Interbank Rates: Total for Chile | Mensual | 1997-07-01 | 2026-11-01 |
| NYGDPPCAPKDCHL | Constant GDP per capita for Chile | Anual | 1960-01-01 | 2025-01-01 |
| CCUSMA02CLA618N | Currency Conversions: US Dollar Exchange Rate: Average of Daily Rates: National Currency: USD for Chile | Anual | 1957-01-01 | 2025-01-01 |
| MKTGDPCLA646NWDB | Gross Domestic Product for Chile | Anual | 1960-01-01 | 2025-01-01 |
| NAEXKP01CLQ652S | National Accounts: GDP by Expenditure: Constant Prices: Gross Domestic Product: Total for Chile | Trimestral | 1996-01-01 | 2023-07-01 |
| SIPOVGINICHL | GINI Index for Chile | Anual | 1987-01-01 | 2024-01-01 |
| RGDPNACLA666NRUG | Real GDP at Constant National Prices for Chile | Anual | 1951-01-01 | 2023-01-01 |
| FXRATECLA618NUPN | Exchange Rate to U.S. Dollar for Chile | Anual | 1951-01-01 | 2010-01-01 |
| POPTOTCLA647NWDB | Population, Total for Chile | Anual | 1960-01-01 | 2025-01-01 |
| PCAGDPCLA646NWDB | Gross Domestic Product Per Capita for Chile | Anual | 1960-01-01 | 2025-01-01 |
| RBCLBIS | Real Broad Effective Exchange Rate for Chile | Mensual | 1994-01-01 | 2026-11-01 |
| CCUSSP02CLM650N | Currency Conversions: US Dollar Exchange Rate: Spot, End of Period: National Currency: USD for Chile | Mensual | 1960-01-01 | 2023-12-01 |
<!-- fin:fred_chile_populares -->

## Series que usan los proyectos

<!-- tabla:fred_usadas -->
| Código | Serie | Usada en |
|---|---|---|
| DGS1 | Tesoro EE.UU. 1 año | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS10 | Tesoro EE.UU. 10 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS1MO | Tesoro EE.UU. 1 mes | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS2 | Tesoro EE.UU. 2 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS20 | Tesoro EE.UU. 20 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS3 | Tesoro EE.UU. 3 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS30 | Tesoro EE.UU. 30 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS3MO | Tesoro EE.UU. 3 meses | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS5 | Tesoro EE.UU. 5 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS6MO | Tesoro EE.UU. 6 meses | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DGS7 | Tesoro EE.UU. 7 años | finanzas-cuantitativas-banca, laboratorio-econometrico-chile, monitor-mercado-chile |
| DTWEXBGS | Dólar global, índice amplio | laboratorio-econometrico-chile |
| VIXCLS | VIX, volatilidad implícita del S&P 500 | laboratorio-econometrico-chile |
<!-- fin:fred_usadas -->

## Ejemplo en Python

```python
from dsaplicado.datos import cargar_fred

ust10 = cargar_fred("DGS10", "datos/fred", actualizar=True)   # usa FRED_API_KEY si está disponible
```
