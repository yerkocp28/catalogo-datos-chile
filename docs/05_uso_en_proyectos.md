# Uso de los datos en los proyectos

Qué pide cada repositorio, cómo se actualiza y dónde se publica. El recorrido completo está en el
diagrama [flujo/flujo_datos.html](../flujo/flujo_datos.html).

## Series por proyecto y fuente

Se leen de los módulos de configuración de cada repositorio con `python -m generar.uso_proyectos`.
La columna «Partidas por banco» cuenta patrones `F022.<partida>.STO.Z.*.CLP.M`; cada patrón se
convierte en una serie por banco. El detalle está en [catalogo/uso_proyectos.csv](../catalogo/uso_proyectos.csv).

<!-- tabla:uso_proyectos -->
| Proyecto | Fuente | Series | Partidas por banco |
|---|---|---:|---:|
| benchmark-bancario-chile | BCCh | 2 | 42 |
| benchmark-bancario-chile | CMF | 17 | 0 |
| finanzas-cuantitativas-banca | BCCh | 35 | 0 |
| finanzas-cuantitativas-banca | FRED | 11 | 0 |
| finanzas-cuantitativas-banca | Reserva Federal | 1 | 0 |
| laboratorio-econometrico-chile | BCCh | 62 | 42 |
| laboratorio-econometrico-chile | CMF | 29 | 0 |
| laboratorio-econometrico-chile | FRED | 13 | 0 |
| monitor-mercado-chile | BCCh | 33 | 0 |
| monitor-mercado-chile | FRED | 11 | 0 |
| simulador-hipotecario | BCCh | 18 | 0 |
| simulador-hipotecario | CMF | 3 | 0 |
<!-- fin:uso_proyectos -->

## Recorrido de los datos

1. **APIs.** El Banco Central (BDE), la CMF (BEST), FRED, la Reserva Federal y mindicador.cl.
2. **Clientes de `dsaplicado`.** `bcch.ClienteBCCh`, `cmf.ClienteCMF`, `datos.cargar_fred` y `datos.cargar_indicador`. Leen las claves sin mostrarlas, respetan los límites de cada API y devuelven tablas de pandas. `cuantbanca.datos` agrega la curva Svensson y los códigos de tasas chilenas.
3. **Actualización.** Cada proyecto tiene un módulo `actualizar` que descarga solo lo que falta y escribe archivos CSV dentro de `datos/`. Las apps leen esos archivos y nunca llaman a las APIs mientras alguien las usa.
4. **GitHub Actions.** Corre la actualización con las claves guardadas como secretos y hace un commit con los datos nuevos.
5. **Publicación.** Posit Connect Cloud vuelve a publicar la app cuando cambia el repositorio.

| Proyecto | Fuentes | Archivos de datos | Actualización automática | Publicación |
|---|---|---|---|---|
| monitor-mercado-chile | BCCh, FRED | `datos/panel.csv`, `actualizacion.json` | Lunes a viernes, 23:30 UTC | Posit Connect Cloud |
| laboratorio-econometrico-chile | BCCh, CMF, FRED | `datos/diario.csv.gz`, `mensual.csv.gz`, `bancos.csv.gz` | Lunes a viernes, 23:45 UTC; la CMF el día 12 de cada mes | Posit Connect Cloud |
| benchmark-bancario-chile | BCCh, CMF | `datos/panel.csv.gz`, `actualizacion.json` | Día 20 de cada mes, 12:00 UTC | GitHub (app Shiny para correr localmente) |
| finanzas-cuantitativas-banca | BCCh, FRED, Reserva Federal | Cachés en `datos/` | Manual, al ejecutar los cuadernos | Cuadernos en GitHub |
| simulador-hipotecario | BCCh, CMF | `datos/bcch/*.csv`, `datos/cmf/*.csv` | Manual | Página HTML autónoma (`dist/`) |

## Ideas a partir del catálogo

Datos disponibles que hoy no usa ningún proyecto y que permitirían nuevos análisis:

- **Encuesta de Crédito Bancario** (BDE, F089.ECB, 415 series trimestrales): oferta y demanda de crédito por segmento. Sirve como variable adelantada para escenarios de estrés.
- **Deuda y morosidad por comuna** (CMF, 608 cuadros): permite un mapa territorial del riesgo de crédito de los hogares.
- **Índice de Stress Local e incertidumbre diaria** (BDE, F029.ISL y F029.IDIE): indicadores diarios de tensión financiera para el monitor.
- **Indicadores de seguros y fondos** (CMF, unas 7.500 series): permiten un benchmark de compañías de seguros o de AGF con la misma lógica que el bancario.
- **Tasas de colocación por plazo y moneda** (BDE, F022 tasa promedio): permiten medir el traspaso de la TPM a las tasas de crédito.
