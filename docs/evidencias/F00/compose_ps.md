Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Estado del clúster

Contenedores del proyecto Compose `worlds-nexus` al empezar F00. Esto demuestra que los 5 contenedores estaban en marcha; no demuestra que Spark funcione (smoke test en F01).

```bash
cd docker && docker compose ps
```

```text
NAME             IMAGE                     COMMAND                  SERVICE          CREATED       STATUS       PORTS
nexus-jupyter    spark-curso:4.1.4-delta   "/opt/entrypoint.sh …"   jupyter          2 hours ago   Up 2 hours   127.0.0.1:4040-4041->4040-4041/tcp, 127.0.0.1:8888->8888/tcp
nexus-master     spark-curso:4.1.4-delta   "/opt/entrypoint.sh …"   spark-master     2 hours ago   Up 2 hours   127.0.0.1:8080->8080/tcp
nexus-worker-1   spark-curso:4.1.4-delta   "/opt/entrypoint.sh …"   spark-worker-1   2 hours ago   Up 2 hours   127.0.0.1:8081->8081/tcp
nexus-worker-2   spark-curso:4.1.4-delta   "/opt/entrypoint.sh …"   spark-worker-2   2 hours ago   Up 2 hours   127.0.0.1:8082->8081/tcp
nexus-worker-3   spark-curso:4.1.4-delta   "/opt/entrypoint.sh …"   spark-worker-3   2 hours ago   Up 2 hours   127.0.0.1:8083->8081/tcp
```
