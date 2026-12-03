Estado: Acreditado — manifiesto generado por scripts/preparar_carga_incremental.py (Observado)

# F06 — Manifiesto de la carga 2b

Copia de `data/lake/entrada/carga2/manifiesto.json` (data/lake no se versiona).

```json
{
  "dataset": "real",
  "modo": "carga2",
  "ficheros": {
    "teams_2026_main_event.csv": {
      "entidad": "teams",
      "filas": 19,
      "sha256": "1182897dbb0a4ce068920862d06985c46169a9544d1d02bb6d111cc7b15bff60",
      "origen": "teams/teams_2026_main_event.csv",
      "cambio": "3 filas sucias añadidas (R2, R3, R7)"
    },
    "champions_2026_main_event.csv": {
      "entidad": "champions",
      "filas": 108,
      "sha256": "3543256cf51c859043a5a697a34da47580533bd946cdd2cff9121836706172f2",
      "origen": "champions/champions_2026_main_event.csv",
      "cambio": "copia exacta"
    },
    "teams_2025_main_event.csv": {
      "entidad": "teams",
      "filas": 16,
      "sha256": "eb4b27c36cd7a196bb2f68367b23357c6315279342f955980f32bde9f38b4224",
      "origen": "teams/teams_2025_main_event.csv",
      "cambio": "corregido AGT de \"100 Thieves\": 30.8 -> 30.9"
    }
  }
}
```
