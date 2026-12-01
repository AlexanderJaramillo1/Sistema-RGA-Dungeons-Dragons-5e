"""Lectura del PDF, limpieza y chunking.

Decisiones de diseño (para sustentar en el video):
  * El SRD está a dos columnas: pypdf respeta bien el orden de lectura.
  * Los títulos se detectan por fuente (GillSans-SemiBold) y tamaño:
        26 pt = capítulo, 18 pt = sección, 14 pt = subsección.
    Cada fragmento guarda su ruta ("Clases > Bárbaro > ...") como metadato.
  * Se corta por secciones y, dentro de cada una, en trozos de CHUNK_SIZE
    caracteres con CHUNK_OVERLAP de solapamiento, cortando en fin de frase.
"""
import re
from bisect import bisect_right
from dataclasses import dataclass

from pypdf import PdfReader

from . import config

HEADING_LEVELS = {26.0: 1, 18.0: 2, 14.0: 3}   # tamaño de fuente -> nivel
HEADER_RE = re.compile(r"^Documento de referencia del sistema")
SOFT_HYPHEN = "\u00ad"
NB_HYPHEN = "\u2011"       # guion "no separable" que usa el PDF para cortar palabras


@dataclass
class Chunk:
    documento: str
    pagina: int
    seccion: str
    chunk_idx: int
    contenido: str

    @property
    def texto_para_embedding(self) -> str:
        """Se antepone la ruta de sección: da contexto al vector."""
        return f"{self.seccion}\n{self.contenido}" if self.seccion else self.contenido


# ---------------------------------------------------------------- extracción
def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace(SOFT_HYPHEN, "")).strip()


def _page_headings(page) -> dict[str, int]:
    """Devuelve {texto_del_título: nivel} usando fuente y tamaño."""
    found: dict[str, int] = {}

    def visitor(text, cm, tm, font_dict, font_size):
        t = _norm(text)
        if not t or "SemiBold" not in str((font_dict or {}).get("/BaseFont", "")):
            return
        size = round(font_size * (tm[3] or 1) * (cm[3] or 1), 1)
        if size in HEADING_LEVELS:
            found[t] = HEADING_LEVELS[size]

    page.extract_text(visitor_text=visitor)
    return found


def _clean_lines(raw: str, page_label: str) -> list[str]:
    lines = []
    for ln in raw.split("\n"):
        ln = ln.replace(SOFT_HYPHEN, "").rstrip()
        s = ln.strip()
        if not s or HEADER_RE.match(s) or s == page_label:
            continue                      # cabecera y número de página
        if "....." in s:
            continue                      # líneas del índice (puntos de relleno)
        lines.append(ln)
    return lines


# ------------------------------------------------------------------ chunking
def _split_text(text: str, size: int, overlap: int) -> list[tuple[int, str]]:
    """Trocea `text` en ventanas de ~size caracteres con solapamiento.
    Devuelve [(offset_inicio, trozo)]. Intenta cortar en fin de frase."""
    out, pos, n = [], 0, len(text)
    while pos < n:
        end = min(pos + size, n)
        if end < n:
            window = text[pos:end]
            cut = max(window.rfind(". "), window.rfind(": "), window.rfind("; "))
            if cut < size // 2:                       # sin fin de frase razonable
                cut = window.rfind(" ")
            if cut > size // 2:
                end = pos + cut + 1
        piece = text[pos:end].strip()
        if piece:
            out.append((pos, piece))
        if end >= n:
            break
        nxt = end - overlap
        sp = text.find(" ", nxt)                      # no empezar a mitad de palabra
        nxt = sp + 1 if 0 <= sp < end else end
        pos = max(nxt, pos + 1)
    return out


def load_and_chunk(pdf_path: str | None = None) -> list[Chunk]:
    pdf_path = pdf_path or config.PDF_PATH
    reader = PdfReader(pdf_path)
    doc_name = pdf_path.replace("\\", "/").split("/")[-1]

    chunks: list[Chunk] = []
    path = ["", "", ""]                 # capítulo, sección, subsección vigentes
    buf = ""                            # texto acumulado de la sección actual
    offsets: list[tuple[int, int]] = [] # (offset en buf, página)
    join_no_space = False
    prev_heading = 0                    # nivel del título de la línea anterior (0 = texto)

    def flush():
        nonlocal buf, offsets
        text = buf.strip()
        if text:
            label = " > ".join(p for p in path if p)
            starts = [o for o, _ in offsets]
            for off, piece in _split_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP):
                page = offsets[max(bisect_right(starts, off) - 1, 0)][1] if offsets else 0
                chunks.append(Chunk(doc_name, page, label, len(chunks), piece))
        buf, offsets = "", []

    for pi, page in enumerate(reader.pages):
        page_no = pi + 1
        label_no = reader.page_labels[pi] if pi < len(reader.page_labels) else str(page_no)
        headings = _page_headings(page)
        for ln in _clean_lines(page.extract_text() or "", label_no):
            s = _norm(ln)
            level = headings.get(s)
            if level and level == prev_heading:          # título partido en 2 líneas
                if s != path[level - 1]:                 # (si se repite igual, se ignora)
                    path[level - 1] = f"{path[level - 1]} {s}"
                    buf = buf[:-2] + " " + s + ". "      # buf termina en ". " (ver abajo)
                continue
            if level:                                    # línea de título
                prev_heading = level
                if len(buf.strip()) >= config.MIN_SECTION_CHARS:
                    flush()
                path[level - 1] = s
                for k in range(level, 3):
                    path[k] = ""
                offsets.append((len(buf), page_no))
                buf += ("" if not buf or buf.endswith(" ") else " ") + s + ". "
                join_no_space = False
                continue
            prev_heading = 0
            # texto normal: unir líneas arreglando palabras cortadas con guion
            cut_word = s.endswith(NB_HYPHEN)
            s = s.rstrip(NB_HYPHEN).rstrip() if cut_word else s
            offsets.append((len(buf), page_no))
            if join_no_space or not buf or buf.endswith(" "):
                buf += s
            else:
                buf += " " + s
            join_no_space = cut_word
    flush()

    for c in chunks:                                    # guion no separable -> normal
        c.contenido = c.contenido.replace(NB_HYPHEN, "-")
        c.seccion = c.seccion.replace(NB_HYPHEN, "-")
    return chunks
