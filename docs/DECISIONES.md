Estado: Acreditado — decisiones D-01 a D-20 tomadas durante F00–F12

# Decisiones (ADR breves)

Formato: contexto → decisión → consecuencias.

## D-01 — Publicar los datos de origen en `raw/`

- Contexto: el plan inicial era no redistribuir los CSV de Oracle's Elixir y ofrecer solo una
  muestra sintética.
- Decisión (autor, 3/12/2026): los 14 CSV se suben sin modificar, con atribución y SHA-256 en
  `DATA_NOTICE.md`. `.gitattributes` (`*.csv -text`) impide que git cambie sus bytes.
- Consecuencias: el revisor puede reproducir con los datos reales; queda la limitación LIM-05.

## D-02 — Constitución del proyecto v1.0.0

- Contexto: un proyecto con muchas fases y una entrega evaluada necesita reglas comunes antes de
  escribir código.
- Decisión: se adopta una constitución de 9 principios (evidencia antes que afirmación,
  trazabilidad, stack cerrado, idempotencia, calidad explícita, seguridad, operación segura del
  clúster, entrega incremental y simplicidad proporcional).
- Consecuencias: cada fase cierra con ruff, tests, comprobación de privacidad, VALIDATION.md e
  índice de evidencias actualizado.

## D-03 — Ruta de las tablas bronze externas: `/opt/datos/bronze`

- Contexto: el compose monta `data/lake/` en `/opt/datos`; la ruta prevista inicialmente,
  `/opt/datos/lake/bronze`, acabaría en `data/lake/lake/bronze`.
- Decisión: `rutas.bronze: /opt/datos/bronze` en `config/pipeline.yaml` (host: `data/lake/bronze/`).
- Consecuencias: ninguna en la arquitectura; solo cambia la ruta física.

## D-04 — Muestra sintética con prefijo de catálogo propio

- Contexto: `data/sample/` (ficticio, generado con semilla 750) y los datos reales usarían las
  mismas tablas; mezclarlos contaminaría los marts.
- Decisión: la muestra escribe en `wn_muestra_bronze/silver/gold/ops` y los datos reales en
  `wn_bronze/silver/gold/ops` (`catalogo.prefijo` por dataset en `config/pipeline.yaml`).
- Consecuencias: el CI y la reproducción rápida no tocan el catálogo de los datos reales.

## D-05 — Región = liga de origen del equipo

- Contexto: no hay columna de región; desde 2025 PCS, VCS, LJL y LCO compiten unificadas en LCP, y
  LCS y CBLOL formaron la LTA en 2025.
- Decisión: `config/equipos_region.csv` asigna a cada equipo su liga de origen (LCK, LPL, LEC,
  LCS, PCS, VCS, LJL, CBLOL, LCL), con columnas `verificado` y `nota`. Dos equipos de 2026 (`LYON`,
  `LØS`) quedan marcados como `verificado = no`.
- Consecuencias: las comparaciones por región son por liga de origen. Un equipo sin mapeo va a
  cuarentena por R7.

## D-06 — Bases de datos Hive con prefijo como sustituto de Unity Catalog

- Contexto: Spark OSS 4.1.4 con Delta 4.3.0 solo ofrece `spark_catalog` sobre el metastore Hive
  (Derby); un catálogo de tres niveles exigiría Unity Catalog OSS (otro servicio).
- Decisión: catálogo lógico `worlds_nexus` = bases de datos `wn_bronze`, `wn_silver`, `wn_gold`,
  `wn_ops`; correspondencia 1:1 con `worlds_nexus.<capa>.<tabla>`.
- Consecuencias: sin permisos reales (LIM-03) y una sola conexión al metastore a la vez.

## D-07 — Bronze externa; silver, gold y ops gestionadas

- Contexto: el bloque A pide contrastar tablas gestionadas y externas.
- Decisión: bronze con `LOCATION /opt/datos/bronze/<bd>/<tabla>`; el resto en el warehouse.
- Consecuencias: bronze se puede volver a registrar desde su ruta; el resto se reconstruye con
  `--full-refresh`.

## D-08 — Filas de campeones solo baneados

- Contexto: cada año hay entre 2 y 7 filas con `Pos = "-"`, GP = 0 y métricas `"-"` (campeones
  baneados que nunca se eligieron).
- Decisión: se conservan con `posicion = 'ninguna'`, métricas nulas; cuentan para baneos y
  presencia y quedan fuera de winrate y Wilson. R3 (`GP > 0`) no se les aplica.
- Consecuencias: no se pierden filas (leídas = válidas + cuarentena) ni hay falsos rechazos.

## D-09 — Reglas de parseo y tipos de silver

- Contexto: porcentajes como texto (`"45%"`), vacíos, `"-"` y negativos.
- Decisión: porcentaje = quitar `%`, `try_cast` a `decimal(9,4)` y dividir entre 100;
  `""`/`"-"` → nulo; un valor no vacío que no se puede convertir es un fallo **R2**. Tipos:
  `int`, `decimal(8,2)` y `decimal(9,4)` (algo más anchos que los del contrato inicial, para que
  ningún valor válido se pierda por desbordamiento).
- Consecuencias: el parseo nunca rompe la carga; los errores van a cuarentena con la columna.

## D-10 — Sin UDF de Python

- Contexto: los workers no tienen el paquete `src/`.
- Decisión: solo funciones nativas (`pyspark.sql.functions`, funciones de orden superior como
  `F.filter` y `F.exists`); las funciones del proyecto devuelven expresiones `Column` que se
  construyen en el driver.
- Consecuencias: el plan lo optimiza Catalyst y no hay errores `ModuleNotFoundError` en los
  executors.

## D-11 — Orden y alcance de las reglas R4 y R6

- Contexto: R4 (cruce de partidas) y R6 (rangos) son reglas por año.
- Decisión: se evalúan solo sobre las filas que pasan las reglas por fila (R1, R2, R3, R5, R7);
  si fallan, todas las filas de ese año (de ambas entidades) van a cuarentena.
- Consecuencias: unas pocas filas sucias no invalidan un año entero, pero un año inconsistente
  (como en INC-01) nunca llega a gold.

## D-12 — Fichero corregido y MERGE por hash de negocio

- Contexto: re-ejecutar no debe duplicar y un fichero corregido debe actualizar solo lo que cambia.
- Decisión: silver lee la versión más reciente de cada fichero de bronze; `MERGE` por clave de
  negocio que solo actualiza si cambia `_hash_registro` (SHA-256 de las columnas de negocio).
- Consecuencias: repetir una carga da 0 inserciones y 0 actualizaciones; un fichero corregido
  actualiza solo sus filas modificadas.

## D-13 — Intervalo de Wilson al 95 % para los winrates

- Contexto: en un Worlds un equipo o campeón juega entre 1 y 21 partidas; un 100 % con 1 partida no
  significa lo mismo que con 20.
- Decisión: todos los marts muestran `winrate`, `wilson_inf`, `wilson_sup` (z = 1,96, configurable)
  y las partidas jugadas; los rankings se ordenan por `wilson_inf`. Las victorias de campeones se
  estiman como `round(W% × GP)` porque el origen solo publica el W% redondeado.
- Consecuencias: con 1 partida ganada el intervalo es [0,2065; 1,0]; el ranking no premia muestras
  pequeñas. Alternativas descartadas: aproximación normal (da límites fuera de [0, 1]) y
  Clopper-Pearson (necesita cuantiles beta no nativos).

## D-14 — `mart_rol_anio` muestra el winrate del campeón más jugado

- Contexto: en cada partida hay un ganador por rol, así que el winrate agregado de un rol es ≈ 50 %
  por construcción y no aporta nada.
- Decisión: el mart por rol muestra partidas, diversidad (`campeones_distintos`),
  `concentracion_top3`, medias ponderadas por partidas (KDA, daño y CS por minuto) y el campeón más
  jugado con su winrate e intervalo de Wilson.
- Consecuencias: el mart responde a «¿qué rol está más concentrado?» y «¿qué rinde el pick más
  repetido?».

## D-15 — Dimensiones y marts se reescriben; hechos con MERGE

- Contexto: las dimensiones y los marts son derivados pequeños y completos de silver.
- Decisión: dimensiones y marts con `overwrite`; hechos con `MERGE` por grano (`anio`, `sk_*`) y
  hash del registro. Claves sustitutas deterministas con `xxhash64` del nombre.
- Consecuencias: una reconstrucción produce las mismas claves; el historial de los hechos muestra las
  inserciones y actualizaciones de cada carga.

## D-16 — Orquestación con un lanzador Python y registro en Delta

- Contexto: sin Lakeflow Jobs en local.
- Decisión: `run_pipeline.py` ejecuta las 5 tareas en una sola sesión Spark, con reintentos por
  tarea, `--fallo-forzado` (solo falla el primer intento), códigos de salida distintos por tipo de
  error y registro en `<p>ops`. La programación se documenta con el Programador de tareas.
- Consecuencias: un único comando reproduce el job; no hay UI de jobs ni alertas.

## D-17 — Segunda carga preparada y carpeta de entrada que sustituye ficheros

- Contexto: no hay una segunda descarga real; hay que demostrar año nuevo, corrección, duplicado y
  filas sucias sin tocar `raw/`.
- Decisión: `scripts/preparar_carga_incremental.py` crea `data/lake/entrada/carga2/` con
  `teams_2026` (+3 filas sucias), `champions_2026`, `teams_2025` corregido (AGT de 100 Thieves
  30,8 → 30,9) y, en la carga 2a, `teams_2027` (copia de `teams_2025`). Con `--entrada`, un fichero
  de esa carpeta sustituye al de `raw/` con el mismo nombre.
- Consecuencias: la demostración es reproducible y deja un manifiesto con SHA-256.

## D-18 — Optimización: qué se aplica y qué no

- Contexto: consulta representativa sobre ~700 filas (`sql/04_optimizacion.sql`), medida en F09.
- Decisión: se mantiene AQE y el broadcast automático de las dimensiones (desactivarlos multiplicó
  el tiempo por 1,83 y las tareas de 157 a 955); `spark.sql.shuffle.partitions = 6` se documenta como
  ajuste para este volumen (0,82 del tiempo inicial en la observación); `OPTIMIZE ... ZORDER BY
  (anio)` se demuestra pero no aporta con 1 fichero; `VACUUM` solo en `DRY RUN` con 168 h.
- Consecuencias: el valor por defecto del pipeline no cambia (`spark.shuffle_partitions: null` en la
  configuración) porque la mejora es pequeña y depende del volumen.

## D-19 — Dashboard y Power BI sobre una exportación CSV de Gold

- Contexto: los marts deben poder consumirse fuera de Spark, en un dashboard (Streamlit con
  Plotly) y en Power BI; el metastore Derby solo admite una sesión Spark, `streamlit`
  no está en la imagen y Power BI Desktop no lee Delta de un metastore Hive dentro de Docker.
- Decisión: `scripts/exportar_gold.py` exporta las 10 tablas de `wn_gold` a CSV en una sola sesión
  Spark (cerrada con `spark.stop()`), con un manifiesto de filas y SHA-256. El dashboard se ejecuta en
  el host sin Spark y Power BI usa los mismos CSV. No se tocan los pipelines, los notebooks ni la
  imagen Docker.
- Consecuencias: el consumo es una instantánea y hay que repetir la exportación tras cada carga. El
  winrate de Power BI se recalcula con DAX (Wilson con z = 1,96, igual que el pipeline) para respetar
  los filtros. En Databricks, el equivalente sería un dashboard de Databricks SQL o Power BI
  conectado al SQL warehouse.

## D-20 — Informe Power BI como proyecto `.pbip` generado por código

- Contexto: un `.pbix` es binario, no se puede revisar en un PR y guarda rutas absolutas del
  equipo donde se creó.
- Decisión: `powerbi/generar_pbip.py` escribe un proyecto Power BI (`.pbip`) en texto: modelo TMDL,
  informe PBIR de 6 páginas validado contra los esquemas de Microsoft, tema y `medidas.dax`. Todas
  las medidas viven en la tabla `_Medidas` (INC-06). Como Power Query no admite rutas relativas, el
  script calcula `<raíz del proyecto>/powerbi/datos/` en cada equipo; en el repositorio el
  parámetro `RutaDatos` lleva un valor genérico.
- Consecuencias: el informe es versionable y reproducible, y cualquier cambio de medida o de
  maquetación se hace en el generador. Tras abrir el proyecto hay que actualizar el modelo una vez,
  porque el `.pbip` no guarda datos.
