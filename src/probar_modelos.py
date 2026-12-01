"""Mide cuánto tarda cada modelo generativo en una petición mínima.
Uso: python -m src.probar_modelos            (gasta 1 petición por modelo)
"""
import sys
import time

from . import config
from .embeddings import _get_client

sys.stdout.reconfigure(encoding="utf-8")
CANDIDATOS = list(dict.fromkeys(config.GEN_MODELS + ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]))

for m in CANDIDATOS:
    t0 = time.time()
    try:
        r = _get_client().models.generate_content(model=m, contents="Responde solo con la palabra: OK")
        print(f"✅ {m:28s} {time.time() - t0:5.1f} s -> {(r.text or '').strip()[:30]}")
    except Exception as e:
        print(f"❌ {m:28s} {time.time() - t0:5.1f} s -> {type(e).__name__}: {str(e)[:110]}")
