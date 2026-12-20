# Otras fuentes

Fuentes sin clave que completan las tres APIs principales. Ninguna tiene catálogo propio que valga
la pena descargar entero, así que aquí se describe qué entregan y dónde se usan.

## Curva Svensson de la Reserva Federal

- **Archivo:** `https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv`, actualizado a diario por la Junta de la Reserva Federal (Gürkaynak, Sack y Wright).
- **Contenido:**
  - los seis parámetros de la curva Svensson, `BETA0` a `BETA3`, `TAU1` y `TAU2`;
  - las tasas cero cupón `SVENY01` a `SVENY30`;
  - las tasas par y forward, que no se usan en los proyectos.
- **Cliente:** `cuantbanca.datos.cargar_svensson_fed` guarda los datos desde 2008 en `datos/fed/svensson_fed.csv`.
- **Uso:** comparar la curva ajustada de Chile con la de EE.UU. en finanzas-cuantitativas-banca.

## mindicador.cl

API comunitaria que replica los indicadores diarios del Banco Central y del INE en un formato simple.
Sirve para consultas rápidas sin token. Para series largas o códigos específicos conviene la BDE.

- **Servicio:** `https://mindicador.cl/api/<indicador>/<año>`. La raíz `https://mindicador.cl/api` entrega el último valor de cada indicador.
- **Cliente:** `dsaplicado.datos.cargar_indicador`, con caché en CSV.
- **Tabla:** [catalogo/mindicador.csv](../catalogo/mindicador.csv), con el último valor de cada indicador.

<!-- tabla:mindicador -->
| Código | Indicador | Unidad |
|---|---|---|
| uf | Unidad de fomento (UF) | Pesos |
| ivp | Indice de valor promedio (IVP) | Pesos |
| dolar | Dólar observado | Pesos |
| dolar_intercambio | Dólar acuerdo | Pesos |
| euro | Euro | Pesos |
| ipc | Indice de Precios al Consumidor (IPC) | Porcentaje |
| utm | Unidad Tributaria Mensual (UTM) | Pesos |
| imacec | Imacec | Porcentaje |
| tpm | Tasa Política Monetaria (TPM) | Porcentaje |
| libra_cobre | Libra de Cobre | Dólar |
| tasa_desempleo | Tasa de desempleo | Porcentaje |
| bitcoin | Bitcoin | Dólar |
<!-- fin:mindicador -->

## Yahoo Finanzas

- **Cliente:** `dsaplicado.datos.descargar_precios`, que usa el paquete `yfinance`, y `cargar_precios`, que guarda una caché en CSV.
- **Tickers configurados:**
  - nueve acciones del IPSA con historia completa desde 2019: BCI, Santander, Banco de Chile, Cencosud, CMPC, Copec, Enel Chile, Falabella y SQM-B, con sufijo `.SN`;
  - el ETF It Now IPSA (`CFMITNIPSA.SN`) como referencia.
- **Uso:** los cuadernos de optimización de portafolio y métricas de riesgo de Data_Science_Aplicado.
- **Advertencia:** Yahoo no tiene API oficial. `yfinance` puede dejar de funcionar sin aviso, así que conviene conservar la caché.

## Catálogos sísmicos y conjuntos de datos de los cursos

Sirven a los cuadernos de Data_Science_Aplicado, no a los proyectos financieros.

| Fuente | Cliente | Qué entrega |
|---|---|---|
| Centro Sismológico Nacional | `dsaplicado.sismos.cargar_catalogo_csn` | Catálogo diario de sismos de Chile, leído de las páginas HTML de sismologia.cl |
| USGS | `dsaplicado.sismos.cargar_catalogo_usgs` | Catálogo mundial por la API FDSN, filtrado por magnitud |
| UCI (HTRU2) | `dsaplicado.en_linea.cargar_pulsar` | Candidatos a púlsar, para aprendizaje en línea |
| Zenodo (ALERCE) | `dsaplicado.en_linea.cargar_alerce` | Curvas de luz etiquetadas del broker astronómico ALERCE |
