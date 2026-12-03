Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F09 — Optimización medida (salidas del notebook)

Plan inicial (explain formatted), tiempos y tareas por escenario con el mismo método, DESCRIBE DETAIL antes y después de OPTIMIZE ZORDER, y VACUUM en DRY RUN con 168 h. Tiempos: observación con ~700 filas, no benchmark.

Notebook: `notebooks/07_optimizacion.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
spark.sql.shuffle.partitions = 200
spark.sql.adaptive.enabled   = true
autoBroadcastJoinThreshold   = 10485760b

+--------+-----------+
|numFiles|sizeInBytes|
+--------+-----------+
|       1|      93386|
+--------+-----------+


== Physical Plan ==
AdaptiveSparkPlan (19)
+- HashAggregate (18)
   +- Exchange (17)
      +- HashAggregate (16)
         +- HashAggregate (15)
            +- Exchange (14)
               +- HashAggregate (13)
                  +- Project (12)
                     +- BroadcastHashJoin Inner BuildRight (11)
                        :- Project (7)
                        :  +- BroadcastHashJoin Inner BuildRight (6)
                        :     :- Filter (2)
                        :     :  +- Scan parquet spark_catalog.wn_gold.fact_campeon_anio (1)
                        :     +- BroadcastExchange (5)
                        :        +- Filter (4)
                        :           +- Scan parquet spark_catalog.wn_gold.dim_campeon (3)
                        +- BroadcastExchange (10)
                           +- Filter (9)
                              +- Scan parquet spark_catalog.wn_gold.dim_rol (8)


(1) Scan parquet spark_catalog.wn_gold.fact_campeon_anio
Output [5]: [anio#441, sk_campeon#442L, rol#443, partidas#444, kda#453]
Batched: true
Location: PreparedDeltaFileIndex [file:/opt/datos/warehouse/wn_gold.db/fact_campeon_anio]
PushedFilters: [IsNotNull(rol), Not(EqualTo(rol,ninguna)), IsNotNull(sk_campeon)]
ReadSchema: struct<anio:int,sk_campeon:bigint,rol:string,partidas:int,kda:decimal(8,2)>

(2) Filter
Input [5]: [anio#441, sk_campeon#442L, rol#443, partidas#444, kda#453]
Condition : ((isnotnull(rol#443) AND NOT (rol#443 = ninguna)) AND isnotnull(sk_campeon#442L))

(3) Scan parquet spark_catalog.wn_gold.dim_campeon
Output [2]: [sk_campeon#469L, campeon#470]
Batched: true
Location: PreparedDeltaFileIndex [file:/opt/datos/warehouse/wn_gold.db/dim_campeon]
PushedFilters: [IsNotNull(sk_campeon)]
ReadSchema: struct<sk_campeon:bigint,campeon:string>

(4) Filter
Input [2]: [sk_campeon#469L, campeon#470]
Condition : isnotnull(sk_campeon#469L)

(5) BroadcastExchange
Input [2]: [sk_campeon#469L, campeon#470]
Arguments: HashedRelationBroadcastMode(List(input[0, bigint, false]),false), [plan_id=400]

(6) BroadcastHashJoin
Left keys [1]: [sk_campeon#442L]
Right keys [1]: [sk_campeon#469L]
Join type: Inner
Join condition: None

(7) Project
Output [5]: [anio#441, rol#443, partidas#444, kda#453, campeon#470]
Input [7]: [anio#441, sk_campeon#442L, rol#443, partidas#444, kda#453, sk_campeon#469L, campeon#470]

(8) Scan parquet spark_catalog.wn_gold.dim_rol
Output [2]: [rol#473, nombre_rol#474]
Batched: true
Location: PreparedDeltaFileIndex [file:/opt/datos/warehouse/wn_gold.db/dim_rol]
PushedFilters: [Not(EqualTo(rol,ninguna)), IsNotNull(rol)]
ReadSchema: struct<rol:string,nombre_rol:string>

(9) Filter
Input [2]: [rol#473, nombre_rol#474]
Condition : (NOT (rol#473 = ninguna) AND isnotnull(rol#473))

(10) BroadcastExchange
Input [2]: [rol#473, nombre_rol#474]
Arguments: HashedRelationBroadcastMode(List(input[0, string, false]),false), [plan_id=404]

(11) BroadcastHashJoin
Left keys [1]: [rol#443]
Right keys [1]: [rol#473]
Join type: Inner
Join condition: None

(12) Project
Output [5]: [anio#441, partidas#444, kda#453, campeon#470, nombre_rol#474]
Input [7]: [anio#441, rol#443, partidas#444, kda#453, campeon#470, rol#473, nombre_rol#474]

(13) HashAggregate
Input [5]: [anio#441, partidas#444, kda#453, campeon#470, nombre_rol#474]
Keys [3]: [anio#441, nombre_rol#474, campeon#470]
Functions [2]: [partial_sum(partidas#444), partial_sum((kda#453 * cast(partidas#444 as decimal(10,0))))]
Aggregate Attributes [2]: [sum(partidas#444)#477L, sum((kda#453 * cast(partidas#444 as decimal(10,0))))#482]
Results [6]: [anio#441, nombre_rol#474, campeon#470, sum#1078L, sum#1081, isEmpty#1082]

(14) Exchange
Input [6]: [anio#441, nombre_rol#474, campeon#470, sum#1078L, sum#1081, isEmpty#1082]
Arguments: hashpartitioning(anio#441, nombre_rol#474, campeon#470, 200), ENSURE_REQUIREMENTS, [plan_id=409]

(15) HashAggregate
Input [6]: [anio#441, nombre_rol#474, campeon#470, sum#1078L, sum#1081, isEmpty#1082]
Keys [3]: [anio#441, nombre_rol#474, campeon#470]
Functions [2]: [merge_sum(partidas#444), merge_sum((kda#453 * cast(partidas#444 as decimal(10,0))))]
Aggregate Attributes [2]: [sum(partidas#444)#477L, sum((kda#453 * cast(partidas#444 as decimal(10,0))))#482]
Results [6]: [anio#441, nombre_rol#474, campeon#470, sum#1078L, sum#1081, isEmpty#1082]

(16) HashAggregate
Input [6]: [anio#441, nombre_rol#474, campeon#470, sum#1078L, sum#1081, isEmpty#1082]
Keys [2]: [anio#441, nombre_rol#474]
Functions [3]: [merge_sum(partidas#444), merge_sum((kda#453 * cast(partidas#444 as decimal(10,0)))), partial_count(distinct campeon#470)]
Aggregate Attributes [3]: [sum(partidas#444)#477L, sum((kda#453 * cast(partidas#444 as decimal(10,0))))#482, count(campeon#470)#476L]
Results [6]: [anio#441, nombre_rol#474, sum#1078L, sum#1081, isEmpty#1082, count#1085L]

(17) Exchange
Input [6]: [anio#441, nombre_rol#474, sum#1078L, sum#1081, isEmpty#1082, count#1085L]
Arguments: hashpartitioning(anio#441, nombre_rol#474, 200), ENSURE_REQUIREMENTS, [plan_id=413]

(18) HashAggregate
Input [6]: [anio#441, nombre_rol#474, sum#1078L, sum#1081, isEmpty#1082, count#1085L]
Keys [2]: [anio#441, nombre_rol#474]
Functions [3]: [sum(partidas#444), sum((kda#453 * cast(partidas#444 as decimal(10,0)))), count(distinct campeon#470)]
Aggregate Attributes [3]: [sum(partidas#444)#477L, sum((kda#453 * cast(partidas#444 as decimal(10,0))))#482, count(campeon#470)#476L]
Results [5]: [anio#441, nombre_rol#474, count(campeon#470)#476L AS campeones#438L, sum(partidas#444)#477L AS partidas#439L, round((sum((kda#453 * cast(partidas#444 as decimal(10,0))))#482 / cast(sum(partidas#444)#477L as decimal(20,0))), 2) AS kda_ponderado#440]

(19) AdaptiveSparkPlan
Output [5]: [anio#441, nombre_rol#474, campeones#438L, partidas#439L, kda_ponderado#440]
Arguments: isFinalPlan=false



{'escenario': '1. por defecto (200 particiones de shuffle, AQE activo)', 'mediana_s': 3.425, 'min_s': 3.346, 'tareas_por_ejecucion': 157.0, 'filas': 35}

== Physical Plan ==
*(11) HashAggregate(keys=[anio#2330, nombre_rol#2363], functions=[sum(partidas#2333), sum((kda#2342 * cast(partidas#2333 as decimal(10,0)))), count(distinct campeon#2359)])
+- Exchange hashpartitioning(anio#2330, nombre_rol#2363, 200), ENSURE_REQUIREMENTS, [plan_id=2145]
   +- *(10) HashAggregate(keys=[anio#2330, nombre_rol#2363], functions=[merge_sum(partidas#2333), merge_sum((kda#2342 * cast(partidas#2333 as decimal(10,0)))), partial_count(distinct campeon#2359)])
      +- *(10) HashAggregate(keys=[anio#2330, nombre_rol#2363, campeon#2359], functions=[merge_sum(partidas#2333), merge_sum((kda#2342 * cast(partidas#2333 as decimal(10,0))))])
         +- Exchange hashpartitioning(anio#2330, nombre_rol#2363, campeon#2359, 200), ENSURE_REQUIREMENTS, [plan_id=2140]
            +- *(9) HashAggregate(keys=[anio#2330, nombre_rol#2363, campeon#2359], functions=[partial_sum(partidas#2333), partial_sum((kda#2342 * cast(partidas#2333 as decimal(10,0))))])
               +- *(9) Project [anio#2330, partidas#2333, kda#2342, campeon#2359, nombre_rol#2363]
                  +- *(9) SortMergeJoin [rol#2332], [rol#2362], Inner
                     :- *(6) Sort [rol#2332 ASC NULLS FIRST], false, 0
                     :  +- Exchange hashpartitioning(rol#2332, 200), ENSURE_REQUIREMENTS, [plan_id=2122]
                     :     +- *(5) Project [anio#2330, rol#2332, partidas#2333, kda#2342, campeon#2359]
                     :        +- *(5) SortMergeJoin [sk_campeon#2331L], [sk_campeon#2358L], Inner
                     :           :- *(2) Sort [sk_campeon#2331L ASC NULLS FIRST], false, 0
                     :           :  +- Exchange hashpartitioning(sk_campeon#2331L, 200), ENSURE_REQUIREMENTS, [plan_id=2105]
                     :           :     +- *(1) Filter ((isnotnull(rol#2332) AND NOT (rol#2332 = ninguna)) AND isnotnull(sk_campeon#2331L))
                     :           :        +- *(1) ColumnarToRow
                     :           :           +- FileScan parquet spark_catalog.wn_gold.fact_campeon_anio[anio#2330,sk_campeon#2331L,rol#2332,partidas#2333,kda#2342] Batched: true, DataFilters: [isnotnull(rol#2332), NOT (rol#2332 = ninguna), isnotnull(sk_campeon#2331L)], Format: Parquet, Location: PreparedDeltaFileIndex(1 paths)[file:/opt/datos/warehouse/wn_gold.db/fact_campeon_anio], PartitionFilters: [], PushedFilters: [IsNotNull(rol), Not(EqualTo(rol,ninguna)), IsNotNull(sk_campeon)], ReadSchema: struct<anio:int,sk_campeon:bigint,rol:string,partidas:int,kda:decimal(8,2)>
                     :           +- *(4) Sort [sk_campeon#2358L ASC NULLS FIRST], false, 0
                     :              +- Exchange hashpartitioning(sk_campeon#2358L, 200), ENSURE_REQUIREMENTS, [plan_id=2114]
                     :                 +- *(3) Filter isnotnull(sk_campeon#2358L)
                     :                    +- *(3) ColumnarToRow
                     :                       +- FileScan parquet spark_catalog.wn_gold.dim_campeon[sk_campeon#2358L,campeon#2359] Batched: true, DataFilters: [isnotnull(sk_campeon#2358L)], Format: Parquet, Location: PreparedDeltaFileIndex(1 paths)[file:/opt/datos/warehouse/wn_gold.db/dim_campeon], PartitionFilters: [], PushedFilters: [IsNotNull(sk_campeon)], ReadSchema: struct<sk_campeon:bigint,campeon:string>
                     +- *(8) Sort [rol#2362 ASC NULLS FIRST], false, 0
                        +- Exchange hashpartitioning(rol#2362, 200), ENSURE_REQUIREMENTS, [plan_id=2131]
                           +- *(7) Filter (NOT (rol#2362 = ninguna) AND isnotnull(rol#2362))
                              +- *(7) ColumnarToRow
                                 +- FileScan parquet spark_catalog.wn_gold.dim_rol[rol#2362,nombre_rol#2363] Batched: true, DataFilters: [NOT (rol#2362 = ninguna), isnotnull(rol#2362)], Format: Parquet, Location: PreparedDeltaFileIndex(1 paths)[file:/opt/datos/warehouse/wn_gold.db/dim_rol], PartitionFilters: [], PushedFilters: [Not(EqualTo(rol,ninguna)), IsNotNull(rol)], ReadSchema: struct<rol:string,nombre_rol:string>



{'escenario': '2. sin AQE ni broadcast (contraste)', 'mediana_s': 6.268, 'min_s': 6.112, 'tareas_por_ejecucion': 955.0, 'filas': 35}

{'escenario': '3. shuffle.partitions = 6', 'mediana_s': 2.816, 'min_s': 2.78, 'tareas_por_ejecucion': 157.0, 'filas': 35}

+--------+-----------+
|numFiles|sizeInBytes|
+--------+-----------+
|       1|      93386|
+--------+-----------+


+-------------+---------------+
|numFilesAdded|numFilesRemoved|
+-------------+---------------+
|            1|              1|
+-------------+---------------+


+--------+-----------+
|numFiles|sizeInBytes|
+--------+-----------+
|       1|      93386|
+--------+-----------+


{'escenario': '4. shuffle = 6 + OPTIMIZE ZORDER', 'mediana_s': 3.146, 'min_s': 3.094, 'tareas_por_ejecucion': 157.0, 'filas': 35}

escenario                                                  mediana s   mín s  tareas    vs 1
1. por defecto (200 particiones de shuffle, AQE activo)        3.425   3.346     157    1.00
2. sin AQE ni broadcast (contraste)                            6.268   6.112     955    1.83
3. shuffle.partitions = 6                                      2.816    2.78     157    0.82
4. shuffle = 6 + OPTIMIZE ZORDER                               3.146   3.094     157    0.92

+----+
|path|
+----+
+----+


Sesión cerrada

```
