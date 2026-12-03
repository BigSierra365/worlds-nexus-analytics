Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F01 — Workers registrados en el master

Estado del master según su API JSON (http://localhost:8080/json/) sin aplicaciones en marcha. Esto demuestra 3 workers vivos con 2 núcleos y 2 GB cada uno; no demuestra que sean máquinas físicas distintas (son contenedores).

Fecha: 2026-12-03 03:47:13 +0100 · Código de salida: 0

```bash
curl -s http://localhost:8080/json/ | python -c "import json,sys;d=json.load(sys.stdin);print('status:',d['status'],'| workers vivos:',d['aliveworkers'],'| cores:',d['cores'],'| memoria MB:',d['memory']);[print(' ',w['host'],w['state'],'cores',w['cores'],'mem',w['memory']) for w in d['workers']];print('apps activas:',len(d['activeapps']),'| apps completadas:',len(d['completedapps']))"
```

```text
status: ALIVE | workers vivos: 3 | cores: 6 | memoria MB: 6144
  172.19.0.4 ALIVE cores 2 mem 2048
  172.19.0.5 ALIVE cores 2 mem 2048
  172.19.0.3 ALIVE cores 2 mem 2048
apps activas: 0 | apps completadas: 3
```
