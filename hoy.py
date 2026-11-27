"""Tu ejercicio del día.

Uso:
    python hoy.py              muestra el siguiente ejercicio pendiente y crea su archivo de solución
    python hoy.py --progreso   muestra cuántos llevas por tema
    python hoy.py s05          abre un ejercicio específico

Un ejercicio cuenta como resuelto cuando pasa su prueba (pytest -k <id>).
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CATALOGO = json.loads((RAIZ / "ejercicios" / "catalogo.json").read_text())
CARPETA = {"sql": "sql", "estadistica": "estadistica", "python": "python"}


def resueltos() -> set[str]:
    """Corre pytest en silencio y devuelve los ids que pasan."""
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "--no-header", "-p", "no:cacheprovider"],
                       cwd=RAIZ, capture_output=True, text=True)
    return {e["id"] for e in CATALOGO if f"PASSED tests/test_ejercicios.py::test_ejercicio[{e['id']}]" in r.stdout}


def abrir(ej: dict) -> None:
    destino = RAIZ / ej["archivo"]
    if not destino.exists():
        shutil.copy(RAIZ / "plantillas" / Path(ej["archivo"]).name, destino)
        estado = "creado"
    else:
        estado = "ya existía"
    enunciado = RAIZ / "ejercicios" / CARPETA[ej["tipo"]] / f"{ej['id']}.md"
    print(f"\n  {ej['id'].upper()} · {ej['titulo']}  ({ej['tipo']})\n")
    print("  " + enunciado.read_text().replace("\n", "\n  "))
    print(f"  Archivo de solución: {ej['archivo']} ({estado})")
    print(f"  Cuando termines:     pytest -k {ej['id']}")
    print(f"  Y luego:             git add . && git commit -m \"{ej['id']}: {ej['titulo'].lower()}\" && git push\n")


def progreso() -> None:
    ok = resueltos()
    print(f"\n  Resueltos: {len(ok)} de {len(CATALOGO)}\n")
    for tipo in ("sql", "estadistica", "python"):
        ids = [e["id"] for e in CATALOGO if e["tipo"] == tipo]
        barra = "".join("#" if i in ok else "." for i in ids)
        print(f"  {tipo:<12} {barra}  {sum(i in ok for i in ids)}/{len(ids)}")
    print()


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "--progreso":
        return progreso()
    if args:
        ej = next((e for e in CATALOGO if e["id"] == args[0].lower()), None)
        if not ej:
            sys.exit(f"No existe el ejercicio {args[0]}")
        return abrir(ej)
    ok = resueltos()
    pendiente = next((e for e in CATALOGO if e["id"] not in ok), None)
    if pendiente is None:
        print("Terminaste los 30 ejercicios. Agrega nuevos en ejercicios/ o sube la dificultad.")
        return
    abrir(pendiente)


if __name__ == "__main__":
    main()
