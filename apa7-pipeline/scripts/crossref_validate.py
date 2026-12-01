#!/usr/bin/env python3
"""Valida e completa metadados bibliográficos via CrossRef / DOI.org."""

from __future__ import annotations

import html
import json
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests

USER_AGENT = "APA7-Pipeline/1.0 (mailto:antonioandradepy@gmail.com)"
CROSSREF = "https://api.crossref.org/works"


def clean(text: str | None) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


_NAME_PARTICLES = {"da", "de", "do", "dos", "das", "e"}


def initials(given: str) -> str:
    text = given
    for dash in ("-", "\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2212"):
        text = text.replace(dash, " ")
    parts = []
    for part in text.split():
        letters = re.sub(r"[^A-Za-zÀ-ÿ]", "", part)
        # "de"/"da" numa partícula; a inicial "E." não é partícula.
        if not letters or (letters.lower() in _NAME_PARTICLES and len(letters) > 1):
            continue
        parts.append(part)
    return " ".join(f"{p[0].upper()}." for p in parts)


def dedupe_authors(authors: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for author in authors:
        if author in seen:
            continue
        seen.add(author)
        out.append(author)
    return out


def format_authors_apa(authors: list[dict[str, Any]]) -> list[str]:
    out: list[str] = []
    for author in authors:
        family = clean(author.get("family", ""))
        given = clean(author.get("given", ""))
        if not family:
            continue
        ini = initials(given)
        out.append(f"{family}, {ini}".strip() if ini else family)
    return out


def author_string(authors: list[str]) -> str:
    """APA 7: até 20 autores por extenso; 21 ou mais → 19 primeiros, reticências, último.

    Repetições consecutivas de consórcio (mesmo nome listado várias vezes pela CrossRef)
    não entram nos 19 primeiros. O último nome é o da lista original.
    """
    if not authors:
        return ""
    if len(authors) >= 21:
        head: list[str] = []
        seen: set[str] = set()
        for author in authors:
            if author in seen:
                continue
            seen.add(author)
            head.append(author)
            if len(head) == 19:
                break
        return ", ".join(head) + ", ... " + authors[-1]
    if len(authors) == 1:
        return authors[0]
    if len(authors) == 2:
        return f"{authors[0]}, & {authors[1]}"
    return ", ".join(authors[:-1]) + f", & {authors[-1]}"


def extract_year(item: dict[str, Any]) -> int | None:
    for key in ("published-print", "published-online", "issued"):
        parts = (item.get(key) or {}).get("date-parts", [[None]])[0]
        if parts and parts[0]:
            return int(parts[0])
    return None


def cite_key(authors: list[str], year: int | None) -> str:
    if authors:
        family = authors[0].split(",")[0]
        family = re.sub(r"^de\s+", "", family, flags=re.I)
        family = re.sub(r"[^A-Za-zÀ-ÿ]", "", family)
    else:
        family = "Anonymous"
    return f"{family.lower()}{year or 'nd'}"


def _cochrane_article(doi: str) -> str | None:
    match = re.search(r"(cd\d+)", doi or "", flags=re.I)
    if match and "14651858" in (doi or ""):
        return match.group(1).upper()
    return None


def apa_journal_reference(meta: dict[str, Any]) -> str:
    authors = meta["authors"]
    year = meta["year"] or "n.d."
    title = meta["title"]
    journal = meta["journal"]
    volume = meta.get("volume")
    issue = meta.get("issue")
    page = meta.get("page")
    doi = meta["doi"]

    if title and title[-1] not in ".?!":
        title = f"{title}."
    ref = f"{author_string(meta.get('authors_raw') or authors)} ({year}). {title}"
    if journal:
        ref += f" *{journal}*"
        if volume:
            ref += f", *{volume}*"
            if issue and str(issue) not in {"0", "null", "None"}:
                ref += f"({issue})"
        if page:
            ref += f", {page}"
        elif (art := _cochrane_article(doi)):
            ref += f", Article {art}"
        ref += "."
    ref += f" https://doi.org/{doi}"
    return ref


# Divergências conferidas em dezembro de 2026. A lista APA segue o PubMed quando
# a CrossRef troca a ordem da byline ou omite a paginação.
_PUBMED_CORRECTIONS = {
    "10.4103/0973-6247.150941": {
        "authors": ["Kotwal, U.", "Doda, V.", "Arora, S.", "Bhardwaj, S."],
        "page": "18-22",
        "note": (
            "CrossRef lista Doda como primeiro autor e página 18. "
            "PubMed PMID 25722567 e Europe PMC trazem Kotwal como primeiro autor "
            "e páginas 18-22. A referência segue o PubMed."
        ),
    },
    "10.1186/s12913-022-08103-1": {
        "page": "761",
        "note": (
            "CrossRef não informou página. PubMed PMID 35689219 registra "
            "e-location 761."
        ),
    },
}


def apply_pubmed_corrections(meta: dict[str, Any]) -> dict[str, Any]:
    fix = _PUBMED_CORRECTIONS.get(meta.get("doi") or "")
    if not fix or not meta.get("located"):
        return meta
    if fix.get("authors"):
        meta["authors"] = list(fix["authors"])
        meta["authors_raw"] = list(fix["authors"])
        meta["cite_key"] = cite_key(meta["authors"], meta.get("year"))
    if fix.get("page"):
        meta["page"] = fix["page"]
    meta["metadata_note"] = fix["note"]
    meta["apa"] = apa_journal_reference(meta)
    return meta


def fetch_doi(doi: str) -> dict[str, Any]:
    doi = doi.strip().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    url = f"{CROSSREF}/{quote(doi, safe='/')}"
    response = None
    for attempt in range(6):
        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
        if response.status_code != 429 and response.status_code < 500:
            break
        time.sleep(min(2 ** attempt, 20))
    if response is None or response.status_code != 200:
        return {
            "doi": doi,
            "doi_valid": False,
            "error": f"HTTP {response.status_code}",
            "located": False,
        }
    item = response.json()["message"]
    authors_raw = format_authors_apa(item.get("author") or [])
    authors = dedupe_authors(authors_raw)
    year = extract_year(item)
    meta = {
        "doi": doi,
        "doi_valid": True,
        "located": True,
        "title": clean(" ".join(item.get("title") or [])),
        "authors": authors,
        "authors_raw": authors_raw,
        "journal": clean(" ".join(item.get("container-title") or [])),
        "year": year,
        "volume": item.get("volume"),
        "issue": item.get("issue"),
        "page": item.get("page"),
        "type": item.get("type"),
        "url": f"https://doi.org/{doi}",
        "cite_key": cite_key(authors, year),
    }
    meta["apa"] = apa_journal_reference(meta)
    return apply_pubmed_corrections(meta)


def validate_dois(dois: list[str]) -> list[dict[str, Any]]:
    refs: list[dict[str, Any]] = []
    key_counts: dict[str, int] = {}
    for doi in dois:
        time.sleep(0.4)
        meta = fetch_doi(doi)
        if meta.get("located"):
            base = meta["cite_key"]
            key_counts[base] = key_counts.get(base, 0) + 1
            if key_counts[base] > 1:
                meta["cite_key"] = f"{base}{chr(96 + key_counts[base])}"
            # first duplicate becomes ...a / ...b — fix first occurrence too
        refs.append(meta)

    # normalize duplicate keys: thijsen2021, thijsen2021b → thijsen2021a, thijsen2021b
    groups: dict[str, list[int]] = {}
    for idx, ref in enumerate(refs):
        if not ref.get("located"):
            continue
        base = re.sub(r"[a-z]$", "", ref["cite_key"]) if re.search(r"\d{4}[a-z]$", ref["cite_key"]) else ref["cite_key"]
        # recompute clean base
        base = cite_key(ref.get("authors") or [], ref.get("year"))
        groups.setdefault(base, []).append(idx)
    for base, idxs in groups.items():
        if len(idxs) == 1:
            refs[idxs[0]]["cite_key"] = base
        else:
            for n, idx in enumerate(idxs):
                refs[idx]["cite_key"] = f"{base}{chr(97 + n)}"
                refs[idx]["apa"] = apa_journal_reference(refs[idx])
    return refs


def save_refs(refs: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(refs, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    import sys

    dois = sys.argv[1:]
    if not dois:
        print("Uso: crossref_validate.py DOI [DOI ...]")
        raise SystemExit(1)
    out = validate_dois(dois)
    print(json.dumps(out, indent=2, ensure_ascii=False))
