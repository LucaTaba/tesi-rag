"""Ingestione del corpus: estrazione del testo e suddivisione in passaggi.

I regolamenti universitari sono organizzati per articoli ("Art. 5 - ..."),
quindi il chunking segue prima la struttura per articoli e solo dopo, se un
articolo è troppo lungo, lo divide in finestre con sovrapposizione.
In questo modo ogni passaggio è citabile in modo leggibile (documento + articolo).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from bs4 import BeautifulSoup
from pypdf import PdfReader

from .schema import Passage

ARTICLE_RE = re.compile(
    r"^\s*(Art(?:icolo|\.)?\s*\d+[\w\-]*(?:\s*(?:bis|ter|quater))?)\b\s*[\.\-–—:]?\s*(.*)$",
    re.IGNORECASE | re.MULTILINE,
)


def _read_pdf(path: Path) -> list[tuple[int, str]]:
    # pypdfium2 estrae il testo dei regolamenti UniPD senza spezzare le parole;
    # pypdf resta come alternativa se pypdfium2 non è installato.
    try:
        import pypdfium2 as pdfium

        doc = pdfium.PdfDocument(str(path))
        return [(i + 1, doc[i].get_textpage().get_text_range()) for i in range(len(doc))]
    except ImportError:
        reader = PdfReader(str(path))
        return [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]


def _read_html(path: Path) -> list[tuple[int | None, str]]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return [(None, soup.get_text("\n"))]


def _read_text(path: Path) -> list[tuple[int | None, str]]:
    return [(None, path.read_text(encoding="utf-8", errors="ignore"))]


READERS = {".pdf": _read_pdf, ".html": _read_html, ".htm": _read_html, ".txt": _read_text, ".md": _read_text}


TOC_LINE_RE = re.compile(r"(\.{3,}|…{2,})\s*\d+\s*$")  # riga di indice: "Art. 1 - ... ..... 3"


def _clean(text: str) -> str:
    text = text.replace("\u00ad", "").replace("\r", "").replace("\u00a0", " ")  # trattini morbidi, ritorni a capo Windows
    text = re.sub(r"^\s*\d{1,3}\s*$", "", text, flags=re.MULTILINE)  # numeri di pagina isolati
    text = re.sub(r"^.*(\.{5,}|…{3,}).*$", "", text, flags=re.MULTILINE)  # righe dell'indice
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)      # parole spezzate a fine riga
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _split_window(text: str, max_chars: int, overlap: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    parts, start = [], 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        if end < len(text):  # taglia su un confine di frase o di riga, se possibile
            cut = max(text.rfind(". ", start, end), text.rfind("\n", start, end))
            if cut > start + max_chars // 2:
                end = cut + 1
        parts.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
        space = text.find(" ", start, end)  # la sovrapposizione inizia a inizio parola
        if space != -1:
            start = space + 1
    return [p for p in parts if p]


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def split_document(doc_id: str, title: str, pages: list[tuple[int | None, str]],
                   max_chars: int = 1500, overlap: int = 200) -> list[Passage]:
    # Unisce le pagine ricordando a quale pagina inizia ogni offset
    full, page_starts = "", []
    for page_no, txt in pages:
        page_starts.append((len(full), page_no))
        full += _clean(txt) + "\n\n"

    def page_at(offset: int) -> int | None:
        current = None
        for start, p in page_starts:
            if start <= offset:
                current = p
        return current

    # Le righe dell'indice ("Art. 5 - ... ..... 7") non sono inizi di articolo
    matches = [m for m in ARTICLE_RE.finditer(full) if not TOC_LINE_RE.search(m.group(0))]
    sections: list[tuple[str | None, int, str]] = []
    if not matches:
        sections.append((None, 0, full))
    else:
        if full[: matches[0].start()].strip():
            sections.append(("Premessa", 0, full[: matches[0].start()]))
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(full)
            heading = m.group(1).strip()
            if m.group(2).strip():
                heading += " - " + m.group(2).strip()
            sections.append((heading, m.start(), full[m.start():end]))

    # Un titolo d'indice andato a capo può sembrare l'inizio di un articolo: se lo stesso
    # articolo compare più volte, scarta le occorrenze quasi vuote.
    keys = Counter(_slug(h.split(" - ")[0]) for h, _, _ in sections if h)
    sections = [(h, o, b) for h, o, b in sections
                if not (h and keys[_slug(h.split(" - ")[0])] > 1 and len(b.strip()) < 300)]

    passages: list[Passage] = []
    for heading, offset, body in sections:
        body = body.strip()
        if not body:
            continue
        sec_key = _slug(heading.split(" - ")[0]) if heading else "testo"
        for j, chunk in enumerate(_split_window(body, max_chars, overlap), start=1):
            pid = f"{doc_id}#{sec_key}#{j}"
            # evita collisioni (es. articoli con lo stesso numero in allegati diversi)
            n = 2
            while any(p.id == pid for p in passages):
                pid = f"{doc_id}#{sec_key}_{n}#{j}"
                n += 1
            passages.append(Passage(id=pid, doc_id=doc_id, title=title, section=heading,
                                    page=page_at(offset), text=chunk, article_text=body))
    return passages


def ingest_dir(input_dir: str | Path, max_chars: int = 1500, overlap: int = 200) -> list[Passage]:
    input_dir = Path(input_dir)
    passages: list[Passage] = []
    for path in sorted(input_dir.rglob("*")):
        reader = READERS.get(path.suffix.lower())
        if not reader or not path.is_file() or path.stem.upper() in ("FONTI", "README"):
            continue  # FONTI.md / README.md descrivono il corpus, non ne fanno parte
        doc_id = _slug(path.stem) or "doc"
        title = path.stem.replace("_", " ").strip()
        passages.extend(split_document(doc_id, title, reader(path), max_chars, overlap))
    return passages


def save_passages(passages: list[Passage], index_dir: str | Path) -> Path:
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    out = index_dir / "passages.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for p in passages:
            f.write(p.model_dump_json() + "\n")
    return out


def load_passages(index_dir: str | Path) -> list[Passage]:
    with open(Path(index_dir) / "passages.jsonl", encoding="utf-8") as f:
        return [Passage(**json.loads(line)) for line in f if line.strip()]
