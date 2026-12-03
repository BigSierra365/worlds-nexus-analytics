Estado: Acreditado — refresco del modelo y consultas DAX ejecutados; salida literal (Observado)

# Evidencia — Carga de datos del proyecto Power BI (`.pbip`)

Fecha: 2026-12-03 · Rama `001-f12-dashboard`

## Problema

Al abrir `powerbi/worlds_nexus.pbip` en Power BI Desktop, el informe mostraba las 6 páginas con el tema y la tabla `_Medidas`, pero todos los objetos visuales estaban vacíos, las tarjetas indicaban "(En blanco)" y aparecía el aviso "Algunas de las tablas tienen datos incompletos o no tienen datos. Actualizar ahora".

Causa: un proyecto `.pbip` guarda la definición del modelo (TMDL) y del informe (PBIR), pero no los datos. Hasta que se actualiza el modelo por primera vez, las tablas están vacías. No es un error del modelo ni de las medidas.

## Solución aplicada

Se lanzó una actualización completa (TMSL `{"refresh":{"type":"full",...}}`) contra el motor local de Analysis Services que abre Power BI Desktop (puerto leído de `msmdsrv.port.txt` del espacio de trabajo). Después se comprobaron los valores con consultas DAX sobre el mismo modelo. Equivale a pulsar Inicio > Actualizar en Power BI Desktop.

## Salida literal

```text
Base de datos: cf4c39a3-30cf-4bc6-9497-9bd791ae7419
Refresco completo: OK
[Ediciones]=7 | [Partidas]=556 | [Equipos]=43 | [Campeones]=156
[WR]=0,6571428571428571 | [Inf]=0,4915164687273671 | [Sup]=0,7916850471731107
[tabla]=dim_anio | [filas]=7
[tabla]=dim_equipo | [filas]=43
[tabla]=dim_campeon | [filas]=156
[tabla]=dim_rol | [filas]=6
[tabla]=fact_equipo_anio | [filas]=112
[tabla]=fact_campeon_anio | [filas]=708
[tabla]=mart_equipo_anio | [filas]=112
[tabla]=mart_campeon_anio | [filas]=708
[tabla]=mart_rol_anio | [filas]=35
[tabla]=mart_region_anio | [filas]=43
```

La segunda línea DAX filtra `dim_equipo[region] = "LCK"` y `dim_anio[anio] = 2020`: 65,7 % con IC 95 % de 49,2 % a 79,2 %, los mismos valores que `mart_region_anio`. Los recuentos coinciden con los valores esperados de `powerbi/README.md` (7 ediciones, 556 partidas, 43 equipos, 156 campeones).

## Límites

- Lo comprobado es el modelo semántico: carga de las 10 tablas y valores de las medidas. El aspecto de los objetos visuales con datos se acredita con las capturas del informe, que siguen *Pendiente*.
- Los datos quedan en la caché local (`.pbi/cache.abf`, ignorada por Git) al guardar el proyecto, o en el `.pbix` si se guarda como tal. Quien abra el `.pbip` en otro equipo debe actualizar una vez y, si su ruta es distinta, cambiar el parámetro `RutaDatos`.
