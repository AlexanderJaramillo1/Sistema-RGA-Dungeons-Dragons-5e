"""Consola de preguntas.

    python -m src.ask "¿Qué es la ventaja?"           # una pregunta
    python -m src.ask                                 # modo interactivo
    python -m src.ask "pregunta" --k 8                # cambia cuántos fragmentos recupera
    python -m src.ask "pregunta" --solo-fragmentos    # solo recuperación (no llama al LLM)
"""
import argparse
import sys

from . import config
from .retriever import buscar


def responder(pregunta: str, k: int, solo_fragmentos: bool):
    fragmentos = buscar(pregunta, k)
    print(f"\n=== Fragmentos recuperados (top {len(fragmentos)}, similitud coseno) ===")
    for i, f in enumerate(fragmentos, 1):
        vista = f["contenido"][:220].replace("\n", " ")
        print(f"[{i}] sim={f['similitud']:.3f} | pág. {f['pagina']} | {f['seccion']}\n    {vista}...")
    if solo_fragmentos:
        return
    from .generator import generar          # import tardío: --solo-fragmentos no lo necesita
    print("\n=== Respuesta ===")
    print(generar(pregunta, fragmentos))
    print("\n=== Fuentes ===")
    for i, f in enumerate(fragmentos, 1):
        print(f"[{i}] {f['documento']}, pág. {f['pagina']} ({f['seccion']})")


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # evita errores de tildes en la consola de Windows
    ap = argparse.ArgumentParser()
    ap.add_argument("pregunta", nargs="?")
    ap.add_argument("--k", type=int, default=config.TOP_K)
    ap.add_argument("--solo-fragmentos", action="store_true")
    a = ap.parse_args()
    if a.pregunta:
        responder(a.pregunta, a.k, a.solo_fragmentos)
        return
    print("Modo interactivo (línea vacía o 'salir' para terminar).")
    while True:
        q = input("\nPregunta> ").strip()
        if q.lower() in ("", "salir", "exit"):
            break
        responder(q, a.k, a.solo_fragmentos)


if __name__ == "__main__":
    main()
