# Práctica diaria · SQL, estadística y Python

[![Pruebas](https://github.com/Zidnz/practica-diaria/actions/workflows/pruebas.yml/badge.svg)](https://github.com/Zidnz/practica-diaria/actions/workflows/pruebas.yml)

Un ejercicio al día, 15 minutos, un commit. Son 30 ejercicios con contexto de negocio, del tipo que piden en entrevistas para Data Scientist / Data Analyst junior: consultas SQL sobre una base de ventas B2B, estadística aplicada (pruebas A/B, intervalos, Bayes, bootstrap) y limpieza y preparación de datos con pandas. Cada ejercicio tiene pruebas automáticas, así que sabes al instante si tu solución es correcta.

## Rutina

```bash
python hoy.py          # muestra el ejercicio del día y crea el archivo de solución
# ... escribes tu solución en soluciones/ ...
pytest -k s01          # compruebas
git add . && git commit -m "s01: clientes por ciudad" && git push
```

`python hoy.py --progreso` muestra cuántos llevas por tema. Para explorar la base: `python explorar.py "SELECT * FROM pedidos LIMIT 5"`.

## Reglas

1. **15 minutos de reloj.** Si no sale, haz commit de tu intento igual y retómalo mañana. Un intento fallido también es práctica.
2. **Sin copiar soluciones,** ni de IA ni de internet. Si te atoras, pide una pista, no la respuesta.
3. **Mira `esperados/` solo después de intentar.** Ver la salida esperada antes le quita la mitad del valor al ejercicio.
4. **Antes de pasar al siguiente, explica tu solución en voz alta** como si fuera una entrevista. Si no puedes explicarla, no la entendiste.

## Ejercicios

Se intercalan por día: SQL, estadística, Python.

| Día | Id | Tema | Ejercicio |
|---|---|---|---|
| 1 | `s01` | SQL | Clientes por ciudad |
| 2 | `e01` | Estadística | Tendencia central a mano |
| 3 | `p01` | Python | Limpiar nombres de columnas |
| 4 | `s02` | SQL | Ingreso total entregado |
| 5 | `e02` | Estadística | Dispersión a mano |
| 6 | `p02` | Python | Montos de texto a número |
| 7 | `s03` | SQL | Top 5 productos |
| 8 | `e03` | Estadística | Outliers con IQR |
| 9 | `p03` | Python | Quedarse con el registro más reciente |
| 10 | `s04` | SQL | Clientes sin compras |
| 11 | `e04` | Estadística | Z-scores |
| 12 | `p04` | Python | Tabla pivote de ventas |
| 13 | `s05` | SQL | Ingreso mensual 2025 |
| 14 | `e05` | Estadística | Correlación de Pearson |
| 15 | `p05` | Python | Pedidos huérfanos |
| 16 | `s06` | SQL | Ticket promedio por segmento |
| 17 | `e06` | Estadística | Intervalo de confianza de la media |
| 18 | `p06` | Python | Imputar con la mediana del grupo |
| 19 | `s07` | SQL | Cancelaciones por vendedor |
| 20 | `e07` | Estadística | Prueba A/B de proporciones |
| 21 | `p07` | Python | Promedio móvil por tienda |
| 22 | `s08` | SQL | Top 2 por categoría |
| 23 | `e08` | Estadística | Bootstrap de la mediana |
| 24 | `p08` | Python | Outliers por grupo |
| 25 | `s09` | SQL | Crecimiento mes contra mes |
| 26 | `e09` | Estadística | Regresión lineal simple |
| 27 | `p09` | Python | Variables de fecha |
| 28 | `s10` | SQL | Clientes recurrentes |
| 29 | `e10` | Estadística | Bayes y alertas de fraude |
| 30 | `p10` | Python | Baseline con partición temporal |

## Estructura

```
ejercicios/   enunciados (.md) y catálogo
plantillas/   archivo inicial de cada ejercicio (hoy.py lo copia a soluciones/)
soluciones/   tus soluciones
esperados/    resultados que usan las pruebas
datos/        ventas.db (SQLite) y el script que la genera
tests/        pruebas automáticas
```

Las consultas corren en SQLite, que soporta CTEs y funciones de ventana con la misma sintaxis que PostgreSQL para estos ejercicios. Los datos son sintéticos y reproducibles (`python datos/generar_db.py`).

## Instalación

```bash
pip install -r requirements.txt
```
