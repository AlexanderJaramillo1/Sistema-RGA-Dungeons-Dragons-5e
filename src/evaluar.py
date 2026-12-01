"""Evaluación del RAG con el set de eval/preguntas.json.

    python -m src.evaluar                         # recuperación + generación (gasta cuota de Gemini)
    python -m src.evaluar --solo-recuperacion     # solo busca fragmentos (solo gasta 1 embedding por pregunta)
    python -m src.evaluar --k 3 --etiqueta k3     # prueba otro top_k y guarda eval/resultados_k3.*
    python -m src.evaluar --ids N3,H1 --etiqueta x # solo algunas preguntas

Genera eval/resultados_<etiqueta>.json y .md (informe con tablas y espacio para su análisis).
Para comparar configuraciones (k, tamaño de chunk, umbral) cambien un parámetro y repitan con otra etiqueta.
"""
import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from . import config

RAIZ = Path(__file__).resolve().parent.parent
NO_INFO_CLAVE = "no encuentro esta información"


def evaluar_pregunta(q: dict, frags: list[dict], respuesta: str | None) -> dict:
    paginas_rec = [f["pagina"] for f in frags]
    esperadas = q.get("paginas_esperadas", [])
    hit = bool(set(paginas_rec) & set(esperadas)) if esperadas else None
    texto = " ".join(f["contenido"] for f in frags).lower()
    kws = q.get("palabras_clave", [])
    kw_frac = (sum(k.lower() in texto for k in kws) / len(kws)) if kws else None
    hit_todas = bool(set(esperadas) <= set(paginas_rec)) if esperadas else None
    error_api = bool(respuesta and respuesta.startswith("[ERROR"))   # fallo de la API, no del sistema
    abstuvo = None if (respuesta is None or error_api) else (NO_INFO_CLAVE in respuesta.lower())
    if respuesta is None or error_api:
        ok = None
    elif q["tipo"] == "sin_respuesta":
        ok = bool(abstuvo)
    else:
        ok = bool(hit) and not abstuvo
    return {
        "id": q["id"], "tipo": q["tipo"], "pregunta": q["pregunta"],
        "respuesta_esperada": q["respuesta_esperada"], "paginas_esperadas": esperadas,
        "paginas_recuperadas": paginas_rec, "hit_pagina": hit, "hit_todas": hit_todas, "error_api": error_api, "palabras_clave_en_fragmentos": kw_frac,
        "sim_max": max((f["similitud"] for f in frags), default=0.0),
        "respuesta": respuesta, "se_abstuvo": abstuvo, "ok_automatico": ok,
        "fragmentos": [{k: f[k] for k in ("pagina", "seccion", "similitud")} | {"vista": f["contenido"][:200].replace("\n", " ")}
                       for f in frags],
    }


def _marca(v):
    return "—" if v is None else ("✅" if v else "❌")


def construir_md(res: list[dict], meta: dict) -> str:
    L = [f"# Informe de evaluación — {meta['etiqueta']}", "",
         f"- Fecha: {meta['fecha']}  |  top_k = {meta['k']}  |  chunk = {config.CHUNK_SIZE} / solapamiento {config.CHUNK_OVERLAP}",
         f"- Modelos generativos (orden): {', '.join(config.GEN_MODELS)}  |  Embeddings: {config.EMBED_MODEL} ({config.EMBED_DIM} dims)",
         f"- Generación: {'no (solo recuperación)' if meta['solo_recuperacion'] else 'sí'}", "",
         "## Resumen", "",
         "| ID | Tipo | Páginas esperadas | Páginas recuperadas | Hit (alguna) | Hit (todas) | Sim. máx. | Se abstuvo | OK auto |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['id']} | {r['tipo']} | {r['paginas_esperadas'] or '—'} | {r['paginas_recuperadas']} | "
                 f"{_marca(r['hit_pagina'])} | {_marca(r['hit_todas'])} | {r['sim_max']:.3f} | "
                 f"{'⚠️ error API' if r['error_api'] else _marca(r['se_abstuvo'])} | {_marca(r['ok_automatico'])} |")
    con = [r for r in res if r["tipo"] != "sin_respuesta"]
    sin = [r for r in res if r["tipo"] == "sin_respuesta"]
    L += ["", "## Métricas", ""]
    if con:
        L.append(f"- **Hit de recuperación** (alguna página esperada entre los top-{meta['k']}): "
                 f"{sum(bool(r['hit_pagina']) for r in con)}/{len(con)}")
        L.append(f"- Similitud máxima promedio, preguntas **con** respuesta: "
                 f"{sum(r['sim_max'] for r in con) / len(con):.3f}")
    if sin:
        L.append(f"- Similitud máxima promedio, preguntas **sin** respuesta: "
                 f"{sum(r['sim_max'] for r in sin) / len(sin):.3f}")
        if not meta["solo_recuperacion"]:
            L.append(f"- **Abstención correcta** en preguntas sin respuesta: "
                     f"{sum(bool(r['se_abstuvo']) for r in sin)}/{len(sin)}")
    L += ["", "> Si la similitud máxima de las preguntas sin respuesta es claramente menor que la de las preguntas con respuesta, "
          "un **umbral de similitud** permitiría descartarlas antes de llamar al LLM.", "", "## Detalle por pregunta"]
    for r in res:
        L += ["", f"### {r['id']} · {r['tipo']}", f"**Pregunta:** {r['pregunta']}", "",
              f"**Respuesta esperada:** {r['respuesta_esperada']}", "",
              "| # | Sim. | Pág. | Sección |", "|---|---|---|---|"]
        for i, f in enumerate(r["fragmentos"], 1):
            L.append(f"| {i} | {f['similitud']:.3f} | {f['pagina']} | {f['seccion']} |")
        L += ["", f"**Respuesta del sistema:**", "", (r["respuesta"] or "_(no se generó)_"), "",
              "**Veredicto del grupo:** ☐ Correcta  ☐ Parcial  ☐ Incorrecta", "",
              "**Análisis (¿recuperó lo correcto? ¿citó bien? ¿inventó algo? ¿por qué falló?):**", "", "_…_"]
    return "\n".join(L) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=config.TOP_K)
    ap.add_argument("--solo-recuperacion", action="store_true")
    ap.add_argument("--etiqueta", default="base")
    ap.add_argument("--pausa", type=float, default=None, help="segundos entre preguntas (def.: 13 con generación, 0 sin ella)")
    ap.add_argument("--ids", default=None, help="solo estas preguntas, separadas por coma (ej. N3,H1)")
    ap.add_argument("--preguntas", default=str(RAIZ / "eval" / "preguntas.json"))
    a = ap.parse_args()
    pausa = a.pausa if a.pausa is not None else (0 if a.solo_recuperacion else 13)

    from .retriever import buscar
    generar = None
    if not a.solo_recuperacion:
        from .generator import generar

    preguntas = json.loads(Path(a.preguntas).read_text(encoding="utf-8"))
    if a.ids:
        quiero = {x.strip().upper() for x in a.ids.split(",")}
        preguntas = [q for q in preguntas if q["id"].upper() in quiero]
    resultados = []
    for i, q in enumerate(preguntas, 1):
        print(f"\n[{i}/{len(preguntas)}] {q['id']}: {q['pregunta']}")
        frags = buscar(q["pregunta"], a.k)
        resp = None
        if generar:
            try:
                resp = generar(q["pregunta"], frags)
            except Exception as e:                       # no se pierde el resto de la evaluación
                resp = f"[ERROR {type(e).__name__}: {str(e)[:150]}]"
        r = evaluar_pregunta(q, frags, resp)
        resultados.append(r)
        print(f"    sim_max={r['sim_max']:.3f}  páginas={r['paginas_recuperadas']}  hit={_marca(r['hit_pagina'])}  todas={_marca(r['hit_todas'])}  OK auto={_marca(r['ok_automatico'])}")
        if i < len(preguntas) and pausa:
            time.sleep(pausa)

    meta = {"etiqueta": a.etiqueta, "k": a.k, "solo_recuperacion": a.solo_recuperacion,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")}
    out = RAIZ / "eval"
    (out / f"resultados_{a.etiqueta}.json").write_text(
        json.dumps({"meta": meta, "resultados": resultados}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / f"resultados_{a.etiqueta}.md").write_text(construir_md(resultados, meta), encoding="utf-8")
    print(f"\nListo. Informe en eval/resultados_{a.etiqueta}.md")


if __name__ == "__main__":
    main()
