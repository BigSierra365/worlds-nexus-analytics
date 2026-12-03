Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F02 — DESCRIBE EXTENDED de wn_ops.pipeline_ejecuciones (tabla gestionada) y de la vista

Esto demuestra que las tablas de ops son MANAGED en el warehouse y que la vista vw_ultima_ejecucion existe.

Fecha: 2026-12-03 03:54:45 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter /opt/spark/bin/spark-sql --conf spark.ui.showConsoleProgress=false -e 'DESCRIBE TABLE EXTENDED wn_ops.pipeline_ejecuciones; DESCRIBE TABLE EXTENDED wn_ops.vw_ultima_ejecucion' 2>&1 | grep -v -E 'NOTE: Picked up|WARN|^Spark Web UI|^Spark master|incubator modules|^Time taken'
```

```text
id_ejecucion        	string              	                    
inicio              	timestamp           	                    
fin                 	timestamp           	                    
duracion_s          	double              	                    
estado              	string              	en_curso, ok, fallida o parada
dataset             	string              	                    
anios               	string              	                    
parametros          	string              	Parámetros de la ejecución en JSON
codigo_salida       	int                 	                    
mensaje_error       	string              	                    
                    	                    	                    
# Detailed Table Information	                    	                    
Name                	spark_catalog.wn_ops.pipeline_ejecuciones	                    
Type                	MANAGED             	                    
Comment             	Una fila por ejecución del pipeline	                    
Location            	file:/opt/datos/warehouse/wn_ops.db/pipeline_ejecuciones	                    
Provider            	delta               	                    
Owner               	spark               	                    
Table Properties    	[delta.minReaderVersion=1,delta.minWriterVersion=2]	                    
id_ejecucion        	string              	                    
inicio              	timestamp           	                    
fin                 	timestamp           	                    
duracion_s          	double              	                    
estado              	string              	en_curso, ok, fallida o parada
dataset             	string              	                    
anios               	string              	                    
parametros          	string              	Parámetros de la ejecución en JSON
codigo_salida       	int                 	                    
mensaje_error       	string              	                    
                    	                    	                    
# Detailed Table Information	                    	                    
Catalog             	spark_catalog       	                    
Database            	wn_ops              	                    
Table               	vw_ultima_ejecucion 	                    
Owner               	spark               	                    
Created Time        	Thu Dec 03 02:53:59 UTC 2026	                    
Last Access         	UNKNOWN             	                    
Created By          	Spark 4.1.4         	                    
Type                	VIEW                	                    
Comment             	Última ejecución del pipeline	                    
View Text           	SELECT * FROM wn_ops.pipeline_ejecuciones ORDER BY inicio DESC LIMIT 1	                    
View Original Text  	SELECT * FROM wn_ops.pipeline_ejecuciones ORDER BY inicio DESC LIMIT 1	                    
View Schema Mode    	COMPENSATION        	                    
View Catalog and Namespace	spark_catalog.default	                    
View Query Output Columns	[`id_ejecucion`, `inicio`, `fin`, `duracion_s`, `estado`, `dataset`, `anios`, `parametros`, `codigo_salida`, `mensaje_error`]	                    
Table Properties    	[transient_lastDdlTime=1796266439]	                    
Serde Library       	org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe	                    
InputFormat         	org.apache.hadoop.mapred.SequenceFileInputFormat	                    
OutputFormat        	org.apache.hadoop.hive.ql.io.HiveSequenceFileOutputFormat	                    
Storage Properties  	[serialization.format=1]	                    
```
