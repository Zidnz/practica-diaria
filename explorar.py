"""Corre una consulta contra datos/ventas.db y muestra el resultado como tabla.

Uso:
    python explorar.py "SELECT * FROM pedidos LIMIT 5"
    python explorar.py soluciones/s01.sql
"""

import sqlite3
import sys
from pathlib import Path

import pandas as pd

DB = Path(__file__).resolve().parent / "datos" / "ventas.db"

if len(sys.argv) < 2:
    print(__doc__)
    sys.exit(1)
arg = sys.argv[1]
consulta = Path(arg).read_text() if arg.endswith(".sql") and Path(arg).exists() else arg
with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as con:
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)
    print(pd.read_sql_query(consulta, con).to_string(index=False))
