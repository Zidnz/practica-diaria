"""E08 · Bootstrap de la mediana

Enunciado: ejercicios/estadistica/e08.md
Prueba:    pytest -k e08
"""
import math

import numpy as np
from scipy import stats


def bootstrap_mediana(datos: list[float], n_boot: int = 5000, semilla: int = 42) -> tuple[float, float]:
    raise NotImplementedError("Escribe tu solución aquí")
