Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F02 — DESCRIBE EXTENDED de wn_bronze.teams_raw (tabla externa)

Muestra columnas, ubicación y tipo de la tabla bronze. Esto demuestra que es EXTERNAL con LOCATION en /opt/datos/bronze; no demuestra permisos (LIM-03).

Fecha: 2026-12-03 03:54:34 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter /opt/spark/bin/spark-sql --conf spark.ui.showConsoleProgress=false -e 'DESCRIBE TABLE EXTENDED wn_bronze.teams_raw' 2>&1 | grep -v -E 'NOTE: Picked up|WARN|^Spark Web UI|^Spark master|incubator modules|^Time taken' | grep -E -A40 '# Detailed Table Information|^team|^_'
```

```text
team                	string              	                    
gp                  	string              	                    
w                   	string              	                    
l                   	string              	                    
agt                 	string              	                    
k                   	string              	                    
d                   	string              	                    
kd                  	string              	                    
ckpm                	string              	                    
gpr                 	string              	                    
gspd                	string              	                    
egr                 	string              	                    
mlr                 	string              	                    
gd15                	string              	                    
fb_pct              	string              	                    
ft_pct              	string              	                    
f3t_pct             	string              	                    
ppg                 	string              	                    
hld_pct             	string              	                    
grb_pct             	string              	                    
fd_pct              	string              	                    
drg_pct             	string              	                    
eld_pct             	string              	                    
fbn_pct             	string              	                    
bn_pct              	string              	                    
lne_pct             	string              	                    
jng_pct             	string              	                    
wpm                 	string              	                    
cwpm                	string              	                    
wcpm                	string              	                    
_dataset            	string              	real o sample       
_fichero_origen     	string              	Nombre del CSV de origen
_hash_fichero       	string              	SHA-256 del fichero de origen
_fecha_ingesta      	timestamp           	Momento de la ingesta
_id_ejecucion       	string              	Identificador de la ejecución del pipeline
                    	                    	                    
# Detailed Table Information	                    	                    
Name                	spark_catalog.wn_bronze.teams_raw	                    
Type                	EXTERNAL            	                    
Comment             	Team Stats de Oracle's Elixir tal cual (todo texto) con columnas técnicas	                    
Location            	file:/opt/datos/bronze/wn_bronze/teams_raw	                    
Provider            	delta               	                    
Owner               	spark               	                    
Table Properties    	[delta.minReaderVersion=1,delta.minWriterVersion=2]	                    
```
