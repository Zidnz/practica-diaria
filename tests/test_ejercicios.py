"""Corre cada ejercicio que tenga solución. Los que no tienen archivo o siguen en plantilla se marcan como pendientes (skip)."""

import importlib.util
import json
import math
import sqlite3
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from normalizar import codificar, decodificar, iguales  # noqa: E402

CATALOGO = json.loads((RAIZ / "ejercicios" / "catalogo.json").read_text())
DB = RAIZ / "datos" / "ventas.db"


def _cargar_modulo(ruta: Path):
    spec = importlib.util.spec_from_file_location(ruta.stem, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _iguales_fila(a, b):
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if isinstance(y, float) or isinstance(x, float):
            if x is None or y is None or not math.isclose(float(x), float(y), abs_tol=0.011):
                return False
        elif x != y:
            return False
    return True


def probar_sql(ej):
    ruta = RAIZ / ej["archivo"]
    consulta = ruta.read_text().strip() if ruta.exists() else ""
    sin_comentarios = "\n".join(l for l in consulta.splitlines() if not l.strip().startswith("--")).strip()
    if not sin_comentarios:
        pytest.skip("pendiente")
    esperado = json.loads((RAIZ / "esperados" / f"{ej['id']}.json").read_text())
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        cur = con.execute(sin_comentarios.rstrip(";"))
    except sqlite3.Error as exc:
        pytest.fail(f"Error de SQL: {exc}")
    columnas = [d[0] for d in cur.description]
    filas = [list(f) for f in cur.fetchall()]
    assert columnas == esperado["columnas"], f"Columnas: se esperaban {esperado['columnas']}, llegaron {columnas}"
    assert len(filas) == len(esperado["filas"]), f"Se esperaban {len(esperado['filas'])} filas, llegaron {len(filas)}"
    for i, (f, e) in enumerate(zip(filas, esperado["filas"])):
        assert _iguales_fila(f, e), f"Fila {i}: se esperaba {e}, llegó {f}. Revisa también el orden."


def probar_py(ej):
    ruta = RAIZ / ej["archivo"]
    if not ruta.exists():
        pytest.skip("pendiente")
    esperado = json.loads((RAIZ / "esperados" / f"{ej['id']}.json").read_text())
    fn = getattr(_cargar_modulo(ruta), esperado["funcion"], None)
    assert fn is not None, f"No encontré la función {esperado['funcion']} en {ej['archivo']}"
    for n, caso in enumerate(esperado["casos"], 1):
        try:
            res = fn(*decodificar(caso["args"]), **decodificar(caso.get("kwargs", {})))
        except NotImplementedError:
            pytest.skip("pendiente")
        msg = iguales(codificar(res), caso["esperado"], caso.get("tol", 1e-6))
        assert msg is None, f"Caso {n}: {msg}"


@pytest.mark.parametrize("ej", CATALOGO, ids=[e["id"] for e in CATALOGO])
def test_ejercicio(ej):
    (probar_sql if ej["tipo"] == "sql" else probar_py)(ej)
