# Catálogo de datos de las APIs configuradas

Mapa de toda la información disponible en las cuatro fuentes de datos de los proyectos relacionados
(monitor de mercado, laboratorio econométrico, benchmark bancario, finanzas cuantitativas y simulador
hipotecario): el Banco Central de Chile, la CMF, FRED y mindicador.cl. Indica qué hay en cada una, cómo
se pide y qué parte ya usa cada proyecto.

**Ver en línea:**
- [Explorador del catálogo](https://yerkocp28.github.io/catalogo-datos-chile/catalogo/explorador.html)
- [Diagrama del flujo de datos](https://yerkocp28.github.io/catalogo-datos-chile/flujo/flujo_datos.html)

## Qué incluye

| Pieza | Para qué sirve |
|---|---|
| [catalogo/explorador.html](catalogo/explorador.html) ([en línea](https://yerkocp28.github.io/catalogo-datos-chile/catalogo/explorador.html)) | Buscador de todas las series en una sola página. También funciona descargado, sin servidor ni internet. Filtra por fuente, tema, frecuencia, vigencia y uso. |
| [flujo/flujo_datos.html](flujo/flujo_datos.html) ([en línea](https://yerkocp28.github.io/catalogo-datos-chile/flujo/flujo_datos.html)) | Diagrama del recorrido de los datos: APIs → clientes de `dsaplicado` → cachés → proyectos → apps y reportes. |
| [catalogo/](catalogo/) | Tablas CSV con una fila por serie, cuadro, publicación o categoría. Se abren en Excel con tildes correctas. |
| [docs/](docs/) | Guía de cada fuente: acceso, límites, cómo leer los códigos, qué temas cubre y ejemplos en Python. |

## Resumen

<!-- tabla:fuentes -->
| Fuente | Series | Vigentes | Agrupación | Usadas en proyectos |
|---|---:|---|---|---:|
| Banco Central de Chile (BDE) | 25.875 | 13.329 | 29 temas | 1.412 |
| CMF (API BEST) | 38.009 | — | 5.373 cuadros | 390 |
| FRED (series sobre Chile) | 2.459 | 1.337 | 340 publicaciones | 13 |
| mindicador.cl | 12 | 12 | indicadores diarios y mensuales | 0 |
<!-- fin:fuentes -->

En la tabla:

- **Vigentes** son las series con un dato reciente según su frecuencia: 180 días para las diarias, 1 año para las mensuales, 18 meses para las trimestrales y 3 años para las anuales.
- **Usadas en proyectos** son las series que piden hoy esos proyectos. Las partidas por banco cuentan una serie por cada banco.
- **La CMF no tiene vigencia** porque su catálogo no informa fechas.
- **FRED** tiene 853.620 series en 340 publicaciones de 128 fuentes, y su API no permite listarlas todas. El catálogo trae la estructura completa (categorías, publicaciones y fuentes), las series que mencionan a Chile y las que usan los proyectos.

## Guías por fuente

1. [Banco Central de Chile (BDE)](docs/01_banco_central.md): tasas, balances por banco, cuentas nacionales, precios, sector externo y encuestas.
2. [CMF, API BEST](docs/02_cmf.md): indicadores de bancos, cooperativas, seguros, fondos, mutuarias y emisores de tarjetas, muchos por institución y por comuna.
3. [FRED](docs/03_fred.md): Tesoro de EE.UU., mercados globales y series internacionales sobre Chile.
4. [Otras fuentes](docs/04_otras_fuentes.md): curva Svensson de la Reserva Federal, mindicador.cl, Yahoo Finanzas y catálogos sísmicos.
5. [Uso en los proyectos](docs/05_uso_en_proyectos.md): qué pide cada repositorio, cada cuánto se actualiza y dónde se publica.

## Claves de acceso

| Fuente | Clave | Dónde se lee | Límite |
|---|---|---|---|
| Banco Central (BDE) | Token gratuito, con registro en si3.bcentral.cl | Variable `BCCH_TOKEN`, línea del `.env` o `api_banco_central.txt` en Data_Science_Aplicado | Sin límite publicado; los clientes esperan entre 0,3 y 1 segundo entre consultas |
| CMF (API BEST) | Clave gratuita, con registro en best.cmfchile.cl | Variable `CMF_API_KEY` o `.env` | 10 por minuto, 100 por día, 3.000 por mes; cada consulta cubre hasta 12 meses |
| FRED | Clave gratuita, en fredaccount.stlouisfed.org | Variable `FRED_API_KEY` o `.env` | 120 por minuto |
| mindicador.cl, Reserva Federal, Yahoo | No requieren clave | — | Uso razonable |

Las claves nunca se guardan en este repositorio ni aparecen en los archivos generados. En GitHub
Actions se cargan como secretos del repositorio.

## Cómo regenerar el catálogo

Se necesita Python con `pandas`, `requests` y el paquete `dsaplicado` (de Data_Science_Aplicado),
y para el registro de uso también `cuantbanca` (de finanzas-cuantitativas-banca). El entorno virtual
del monitor ya tiene los tres.

```bash
python -m generar.descargar          # baja los catálogos a generar/crudo (lo que falte)
python -m generar.descargar --todo   # o vuelve a bajarlo todo
python -m generar.uso_proyectos      # lee qué series pide cada proyecto
python -m generar.construir          # escribe catalogo/, el explorador y las tablas de docs/
```

La descarga completa toma unos 10 minutos, casi todo en FRED por su límite de consultas. No gasta
consultas de la CMF: su catálogo es un archivo público. Las tablas de este README y de `docs/` se
actualizan solas entre las marcas `<!-- tabla:... -->`.

## Estructura

```
catalogo/            tablas CSV y explorador.html (generados)
docs/                guías por fuente (texto escrito a mano, tablas generadas)
flujo/               diagrama del flujo de datos (archify)
generar/
  descargar.py       consulta las APIs y guarda las respuestas en generar/crudo/
  uso_proyectos.py   registra las series que pide cada repositorio
  construir.py       normaliza, resume y escribe las salidas
  plantilla_explorador.html
```

## Licencia

El código está bajo licencia MIT. Los datos y catálogos pertenecen a sus fuentes: Banco Central de
Chile, Comisión para el Mercado Financiero, Reserva Federal de St. Louis y mindicador.cl.
