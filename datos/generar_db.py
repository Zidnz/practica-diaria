"""Genera datos/ventas.db: una base SQLite de ventas B2B con datos sintéticos reproducibles.

Uso:
    python datos/generar_db.py

Tablas:
    clientes(id, nombre, ciudad, segmento, fecha_alta)
    productos(id, nombre, categoria, precio_lista)
    pedidos(id, cliente_id, fecha, estado, vendedor)
    detalle(pedido_id, producto_id, cantidad, precio_unitario, descuento)
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

RUTA = Path(__file__).resolve().parent / "ventas.db"
SEMILLA = 2026

CIUDADES = ["CDMX", "Monterrey", "Guadalajara", "Puebla", "Querétaro", "Mérida", "Tijuana", "León"]
PESOS_CIUDAD = [30, 18, 16, 8, 8, 7, 7, 6]
SEGMENTOS = ["PyME", "Corporativo", "Gobierno"]
PESOS_SEGMENTO = [60, 30, 10]
VENDEDORES = ["Ana", "Bruno", "Carla", "Diego", "Elena"]
PRODUCTOS = [
    ("Análisis de agua básico", "Laboratorio", 1800), ("Análisis de agua completo", "Laboratorio", 5200),
    ("Muestreo de aire", "Laboratorio", 3900), ("Filtro industrial F200", "Equipo", 12500),
    ("Filtro industrial F500", "Equipo", 27800), ("Bomba dosificadora", "Equipo", 15400),
    ("Sensor de pH", "Equipo", 4300), ("Contrato mantenimiento mensual", "Servicio", 8900),
    ("Auditoría ambiental", "Servicio", 22000), ("Capacitación normativa", "Servicio", 6500),
    ("Recolección de residuos", "Servicio", 7400), ("Reactivo cloro 20L", "Consumible", 950),
    ("Reactivo coagulante 20L", "Consumible", 1350), ("Kit de reposición", "Consumible", 2100),
]
NOMBRES = ["Agua", "Grupo", "Industrias", "Servicios", "Comercial", "Planta", "Corporativo", "Distribuidora"]
APELLIDOS = ["del Norte", "Azteca", "Sol", "Pacífico", "Central", "Bajío", "Maya", "Sierra", "Valle", "Río"]


def generar(ruta: Path = RUTA) -> Path:
    rnd = random.Random(SEMILLA)
    if ruta.exists():
        ruta.unlink()
    con = sqlite3.connect(ruta)
    cur = con.cursor()
    cur.executescript(
        """
        CREATE TABLE clientes (id INTEGER PRIMARY KEY, nombre TEXT, ciudad TEXT, segmento TEXT, fecha_alta TEXT);
        CREATE TABLE productos (id INTEGER PRIMARY KEY, nombre TEXT, categoria TEXT, precio_lista REAL);
        CREATE TABLE pedidos (id INTEGER PRIMARY KEY, cliente_id INTEGER REFERENCES clientes(id), fecha TEXT, estado TEXT, vendedor TEXT);
        CREATE TABLE detalle (pedido_id INTEGER REFERENCES pedidos(id), producto_id INTEGER REFERENCES productos(id),
                              cantidad INTEGER, precio_unitario REAL, descuento REAL);
        """
    )
    for i, (nombre, cat, precio) in enumerate(PRODUCTOS, start=1):
        cur.execute("INSERT INTO productos VALUES (?,?,?,?)", (i, nombre, cat, precio))

    n_clientes = 180
    inicio = date(2023, 1, 1)
    clientes = []
    for i in range(1, n_clientes + 1):
        alta = inicio + timedelta(days=rnd.randint(0, 900))
        cli = (i, f"{rnd.choice(NOMBRES)} {rnd.choice(APELLIDOS)} {i:03d}",
               rnd.choices(CIUDADES, PESOS_CIUDAD)[0], rnd.choices(SEGMENTOS, PESOS_SEGMENTO)[0], alta.isoformat())
        clientes.append(cli)
        cur.execute("INSERT INTO clientes VALUES (?,?,?,?,?)", cli)

    fin = date(2025, 12, 31)
    pid = 0
    for cid, _, _, segmento, alta in clientes:
        if rnd.random() < 0.08:  # algunos clientes nunca compran
            continue
        actividad = {"PyME": 6, "Corporativo": 11, "Gobierno": 4}[segmento]
        for _ in range(rnd.randint(1, actividad)):
            f_alta = date.fromisoformat(alta)
            if f_alta > fin:
                continue
            fecha = f_alta + timedelta(days=rnd.randint(0, (fin - f_alta).days))
            pid += 1
            vendedor = rnd.choice(VENDEDORES)
            p_cancel = {"Ana": .05, "Bruno": .12, "Carla": .07, "Diego": .18, "Elena": .09}[vendedor]
            r = rnd.random()
            estado = "cancelado" if r < p_cancel else ("pendiente" if fecha > date(2025, 12, 10) else "entregado")
            cur.execute("INSERT INTO pedidos VALUES (?,?,?,?,?)", (pid, cid, fecha.isoformat(), estado, vendedor))
            for prod in rnd.sample(range(1, len(PRODUCTOS) + 1), rnd.randint(1, 4)):
                lista = PRODUCTOS[prod - 1][2]
                cantidad = rnd.randint(1, 20) if PRODUCTOS[prod - 1][1] == "Consumible" else rnd.randint(1, 3)
                descuento = rnd.choice([0, 0, 0, .05, .10, .15]) if segmento != "PyME" else rnd.choice([0, 0, .05])
                precio = round(lista * rnd.uniform(.95, 1.05), 2)
                cur.execute("INSERT INTO detalle VALUES (?,?,?,?,?)", (pid, prod, cantidad, precio, descuento))
    con.commit()
    con.close()
    return ruta


if __name__ == "__main__":
    print(f"Base generada en {generar()}")
