"""Conversión de entradas y salidas para comparar soluciones contra los resultados esperados.

Formato de los casos en esperados/<id>.json:
    {"casos": [{"args": [...], "kwargs": {...}, "esperado": ..., "tol": 1e-6}]}

Codificación especial dentro de args, kwargs y esperado:
    {"df": [{col: valor, ...}, ...], "columnas": [...]}  -> pandas.DataFrame
    {"serie": [...]}                                    -> pandas.Series
"""

from __future__ import annotations

import math
from datetime import date, datetime

import numpy as np
import pandas as pd


def decodificar(x):
    if isinstance(x, dict) and "df" in x:
        return pd.DataFrame(x["df"], columns=x.get("columnas"))
    if isinstance(x, dict) and "serie" in x:
        return pd.Series(x["serie"], dtype="object" if any(isinstance(v, str) or v is None for v in x["serie"]) else None)
    if isinstance(x, list):
        return [decodificar(v) for v in x]
    if isinstance(x, dict):
        return {k: decodificar(v) for k, v in x.items()}
    return x


def _escalar(v):
    if v is None:
        return None
    if isinstance(v, (pd.Timestamp, datetime)):
        return v.strftime("%Y-%m-%d") if (v.hour, v.minute, v.second) == (0, 0, 0) else v.isoformat()
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, (np.bool_, bool)):
        return bool(v)
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        f = float(v)
        return None if math.isnan(f) else f
    if v is pd.NaT or (not isinstance(v, (str, list, dict, tuple)) and pd.isna(v)):
        return None
    return v


def codificar(x):
    """Convierte la salida de una solución a estructuras JSON comparables."""
    if isinstance(x, pd.DataFrame):
        df = x.reset_index(drop=True)
        return {"columnas": [str(c) for c in df.columns],
                "df": [{str(k): _escalar(v) for k, v in fila.items()} for fila in df.to_dict("records")]}
    if isinstance(x, pd.Series):
        return {"serie": [_escalar(v) for v in x.tolist()]}
    if isinstance(x, np.ndarray):
        return [codificar(v) for v in x.tolist()]
    if isinstance(x, (list, tuple)):
        return [codificar(v) for v in x]
    if isinstance(x, dict):
        return {str(k): codificar(v) for k, v in x.items()}
    return _escalar(x)


def iguales(a, b, tol=1e-6, ruta="resultado"):
    """Compara recursivamente; devuelve None si son iguales o un mensaje con la primera diferencia."""
    if isinstance(b, dict):
        if not isinstance(a, dict):
            return f"{ruta}: se esperaba un dict, llegó {type(a).__name__}"
        if set(a) != set(b):
            return f"{ruta}: llaves distintas. Esperadas {sorted(b)}, recibidas {sorted(a)}"
        if "columnas" in b and a.get("columnas") != b["columnas"]:
            return f"{ruta}: columnas distintas. Esperadas {b['columnas']}, recibidas {a.get('columnas')}"
        for k in b:
            m = iguales(a[k], b[k], tol, f"{ruta}.{k}")
            if m:
                return m
        return None
    if isinstance(b, list):
        if not isinstance(a, list):
            return f"{ruta}: se esperaba una lista, llegó {type(a).__name__}"
        if len(a) != len(b):
            return f"{ruta}: se esperaban {len(b)} elementos, llegaron {len(a)}"
        for i, (x, y) in enumerate(zip(a, b)):
            m = iguales(x, y, tol, f"{ruta}[{i}]")
            if m:
                return m
        return None
    if isinstance(b, float) or (isinstance(b, int) and not isinstance(b, bool) and isinstance(a, float)):
        if a is None or isinstance(a, (str, bool)):
            return f"{ruta}: se esperaba {b}, llegó {a!r}"
        if not math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol):
            return f"{ruta}: se esperaba {b}, llegó {a}"
        return None
    if a != b:
        return f"{ruta}: se esperaba {b!r}, llegó {a!r}"
    return None
