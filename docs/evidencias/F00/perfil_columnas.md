Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Perfil de tipos de valor por columna (datos reales)

Clasifica cada valor de los 14 CSV de raw/ (entero, decimal, porcentaje, vacío, guion, texto) con el módulo csv. Esto demuestra qué formatos aparecen en origen y respalda los contratos de tipos; no demuestra que el parseo de Spark sea correcto (se prueba en F04).

Fecha: 2026-12-03 03:38:21 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter python3 /tmp/perfil.py
```

```text
== teams
Team       ['texto']
GP         ['int']
W          ['int']
L          ['int']
AGT        ['dec', 'int']
K          ['int']
D          ['int']
KD         ['dec']
CKPM       ['dec', 'int']
GPR        ['dec', 'int']
GSPD       ['pct']
EGR        ['dec', 'int']
MLR        ['dec', 'int']
GD15       ['int']
FB%        ['pct']
FT%        ['pct']
F3T%       ['pct']
PPG        ['dec', 'int', 'vacio']
HLD%       ['pct']
GRB%       ['pct', 'vacio']
FD%        ['pct']
DRG%       ['pct']
ELD%       ['pct', 'vacio']
FBN%       ['pct']
BN%        ['pct']
LNE%       ['pct']
JNG%       ['pct']
WPM        ['dec', 'int']
CWPM       ['dec', 'int']
WCPM       ['dec']
== champions
Champion   ['texto']
Pos        ['guion', 'texto']
GP         ['int']
P%         ['pct']
B%         ['pct']
P+B%       ['pct']
W%         ['guion', 'pct']
CTR%       ['guion', 'pct']
K          ['guion', 'int']
D          ['guion', 'int']
A          ['guion', 'int']
KDA        ['dec', 'guion', 'int']
KP         ['guion', 'pct']
DTH%       ['guion', 'pct']
FB%        ['guion', 'pct']
GD10       ['guion', 'int']
XPD10      ['guion', 'int']
CSD10      ['dec', 'guion', 'int']
CSPM       ['dec', 'guion', 'int']
CS%P15     ['guion', 'pct']
DPM        ['guion', 'int']
DMG%       ['guion', 'pct']
GOLD%      ['guion', 'pct']
WPM        ['dec', 'guion', 'int']
WCPM       ['dec', 'guion', 'int']
```
