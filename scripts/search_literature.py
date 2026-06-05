#!/usr/bin/env python3
"""Search journal literature via OpenAlex and Crossref.

This helper intentionally focuses on metadata retrieval. It does not summarize
papers; Codex uses the exported bibliography as input for review synthesis.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, asdict
from typing import Any


OPENALEX = "https://api.openalex.org"
CROSSREF = "https://api.crossref.org"


@dataclass
class Paper:
    title: str = ""
    authors: str = ""
    publication_date: str = ""
    year: str = ""
    journal: str = ""
    volume: str = ""
    issue: str = ""
    pages: str = ""
    doi: str = ""
    url: str = ""
    pdf_url: str = ""
    is_open_access: str = ""
    abstract: str = ""
    source_api: str = ""
    openalex_id: str = ""
    crossref_url: str = ""


def request_json(url: str, timeout: int = 30, retries: int = 2) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "literature-review-skill/0.1"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 - script should report network/API errors cleanly
            last_error = exc
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Request failed: {url}\n{last_error}")


def normalize_doi(doi: str) -> str:
    doi = (doi or "").strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.I)
    return doi.lower()


def title_key(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (title or "").lower())


def reconstruct_abstract(inv: dict[str, list[int]] | None) -> str:
    if not inv:
        return ""
    positions: list[tuple[int, str]] = []
    for word, indexes in inv.items():
        for idx in indexes:
            positions.append((idx, word))
    positions.sort()
    return " ".join(word for _, word in positions)


def find_openalex_source(journal: str, mailto: str = "") -> dict[str, Any] | None:
    params = {"search": journal, "per-page": "5"}
    if mailto:
        params["mailto"] = mailto
    url = f"{OPENALEX}/sources?{urllib.parse.urlencode(params)}"
    data = request_json(url)
    results = data.get("results", [])
    if not results:
        return None
    exact = [r for r in results if (r.get("display_name") or "").lower() == journal.lower()]
    return exact[0] if exact else results[0]


def openalex_search(args: argparse.Namespace) -> list[Paper]:
    source = find_openalex_source(args.journal, args.mailto)
    if not source:
        return []
    filters = [
        f"primary_location.source.id:{source['id']}",
        f"from_publication_date:{args.from_date}",
        f"to_publication_date:{args.to_date}",
        "type:article",
    ]
    params = {
        "filter": ",".join(filters),
        "per-page": "200",
        "cursor": "*",
        "sort": "publication_date:asc",
    }
    if args.mailto:
        params["mailto"] = args.mailto
    if args.query:
        params["search"] = args.query

    papers: list[Paper] = []
    while True:
        url = f"{OPENALEX}/works?{urllib.parse.urlencode(params)}"
        data = request_json(url)
        for w in data.get("results", []):
            loc = w.get("primary_location") or {}
            src = loc.get("source") or {}
            oa = w.get("open_access") or {}
            biblio = w.get("biblio") or {}
            authors = []
            for au in w.get("authorships", []):
                author = au.get("author") or {}
                if author.get("display_name"):
                    authors.append(author["display_name"])
            papers.append(Paper(
                title=w.get("title") or "",
                authors="; ".join(authors),
                publication_date=w.get("publication_date") or "",
                year=str(w.get("publication_year") or ""),
                journal=src.get("display_name") or source.get("display_name") or args.journal,
                volume=str(biblio.get("volume") or ""),
                issue=str(biblio.get("issue") or ""),
                pages=str(biblio.get("first_page") or ""),
                doi=normalize_doi(w.get("doi") or ""),
                url=loc.get("landing_page_url") or w.get("doi") or w.get("id") or "",
                pdf_url=loc.get("pdf_url") or oa.get("oa_url") or "",
                is_open_access=str(bool(oa.get("is_oa"))),
                abstract=reconstruct_abstract(w.get("abstract_inverted_index")),
                source_api="openalex",
                openalex_id=w.get("id") or "",
            ))
            if len(papers) >= args.max_results:
                return papers[:args.max_results]
        next_cursor = (data.get("meta") or {}).get("next_cursor")
        if not next_cursor or next_cursor == params["cursor"]:
            break
        params["cursor"] = next_cursor
    return papers[:args.max_results]


def crossref_search(args: argparse.Namespace) -> list[Paper]:
    params = {
        "query.container-title": args.journal,
        "filter": f"from-pub-date:{args.from_date},until-pub-date:{args.to_date},type:journal-article",
        "rows": str(min(args.max_results, 1000)),
        "sort": "published",
        "order": "asc",
    }
    if args.query:
        params["query.bibliographic"] = args.query
    if args.mailto:
        params["mailto"] = args.mailto
    url = f"{CROSSREF}/works?{urllib.parse.urlencode(params)}"
    data = request_json(url)
    papers: list[Paper] = []
    for item in (data.get("message") or {}).get("items", []):
        titles = item.get("title") or []
        containers = item.get("container-title") or []
        authors = []
        for au in item.get("author", []):
            name = " ".join(x for x in [au.get("given", ""), au.get("family", "")] if x)
            if name:
                authors.append(name)
        date_parts = (((item.get("published-print") or item.get("published-online") or item.get("issued") or {}).get("date-parts")) or [[]])[0]
        pub_date = "-".join(f"{int(x):02d}" for x in date_parts) if date_parts else ""
        papers.append(Paper(
            title=titles[0] if titles else "",
            authors="; ".join(authors),
            publication_date=pub_date,
            year=str(date_parts[0]) if date_parts else "",
            journal=containers[0] if containers else args.journal,
            volume=str(item.get("volume") or ""),
            issue=str(item.get("issue") or ""),
            pages=str(item.get("page") or ""),
            doi=normalize_doi(item.get("DOI") or ""),
            url=item.get("URL") or "",
            abstract=re.sub(r"<[^>]+>", "", item.get("abstract") or ""),
            source_api="crossref",
            crossref_url=item.get("URL") or "",
        ))
    return papers[:args.max_results]


def dedupe(papers: list[Paper]) -> list[Paper]:
    seen: set[str] = set()
    out: list[Paper] = []
    for p in papers:
        key = f"doi:{p.doi}" if p.doi else f"title:{title_key(p.title)}"
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def write_json(papers: list[Paper], output: str) -> None:
    data = [asdict(p) for p in papers]
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_csv(papers: list[Paper], output: str) -> None:
    fields = list(asdict(Paper()).keys())
    with open(output, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for p in papers:
            writer.writerow(asdict(p))


def write_xlsx(papers: list[Paper], output: str) -> None:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError as exc:
        raise SystemExit("openpyxl is required for --format xlsx. Install with: python -m pip install openpyxl") from exc
    fields = list(asdict(Paper()).keys())
    wb = Workbook()
    ws = wb.active
    ws.title = "papers"
    ws.append(fields)
    for p in papers:
        ws.append([getattr(p, field) for field in fields])
    fill = PatternFill("solid", fgColor="1F4E78")
    for cell in ws[1]:
        cell.fill = fill
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        width = min(max(len(str(ws.cell(row=1, column=col).value)) + 2, 12), 42)
        ws.column_dimensions[letter].width = width
    wb.save(output)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search journal papers with OpenAlex/Crossref.")
    parser.add_argument("--journal", required=True, help="Journal/source name, e.g. Remote Sensing of Environment")
    parser.add_argument("--from-date", required=True, help="Start date YYYY-MM-DD")
    parser.add_argument("--to-date", required=True, help="End date YYYY-MM-DD")
    parser.add_argument("--query", default="", help="Optional topic keyword query")
    parser.add_argument("--source", choices=["openalex", "crossref", "both"], default="openalex")
    parser.add_argument("--format", choices=["json", "csv", "xlsx"], default="xlsx")
    parser.add_argument("--output", required=True, help="Output file path")
    parser.add_argument("--max-results", type=int, default=300)
    parser.add_argument("--mailto", default="", help="Email for polite API usage")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    papers: list[Paper] = []
    if args.source in {"openalex", "both"}:
        papers.extend(openalex_search(args))
    if args.source in {"crossref", "both"}:
        papers.extend(crossref_search(args))
    papers = dedupe(papers)
    if args.format == "json":
        write_json(papers, args.output)
    elif args.format == "csv":
        write_csv(papers, args.output)
    else:
        write_xlsx(papers, args.output)
    print(f"Wrote {len(papers)} papers to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
