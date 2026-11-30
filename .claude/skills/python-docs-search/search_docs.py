import argparse
import contextlib
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from sphinx.cmd.build import build_main
from sphinx.search.en import SearchEnglish

ROOT: Path = Path(__file__).resolve().parents[3]
DOCS_DIR: Path = ROOT / "docs"
GENERATED_DIR: Path = DOCS_DIR / "api"
OUT_DIR: Path = DOCS_DIR / "_build" / "json"
STAMP_PATH: Path = DOCS_DIR / "_build" / "python-docs-search.sha256"
TAG_RE: re.Pattern[str] = re.compile(r"<[^>]+>")
SPACE_RE: re.Pattern[str] = re.compile(r"\s+")
TITLE_WEIGHT: int = 3
BODY_WEIGHT: int = 1
SNIPPET_RADIUS: int = 100


def source_files() -> list[Path]:
    found: list[Path] = []
    for pattern in ["docs/conf.py", "docs/**/*.rst", "packages/*/src/**/*.py"]:
        found.extend(ROOT.glob(pattern))
    kept: list[Path] = [
        path
        for path in found
        if path.is_file() and not path.is_relative_to(GENERATED_DIR)
    ]
    return sorted(set(kept))


def fingerprint() -> str:
    chunks: list[bytes] = []
    for path in source_files():
        chunks.append(str(path.relative_to(ROOT)).encode("utf-8"))
        chunks.append(path.read_bytes())
    return hashlib.sha256(b"\0".join(chunks)).hexdigest()


def build() -> int:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    with contextlib.redirect_stdout(sys.stderr):
        status: int = build_main(
            ["-b", "json", "-E", "-a", str(DOCS_DIR), str(OUT_DIR)]
        )
    return status


def refresh() -> int:
    current: str = fingerprint()
    stamped: str = (
        STAMP_PATH.read_text(encoding="utf-8") if STAMP_PATH.is_file() else ""
    )
    if stamped == current and (OUT_DIR / "searchindex.json").is_file():
        return 0
    status: int = build()
    if status == 0:
        STAMP_PATH.write_text(current, encoding="utf-8")
    return status


def doc_ids(term: str, table: dict[str, Any]) -> set[int]:
    value: Any = table.get(term)
    if value is None:
        return set()
    if isinstance(value, int):
        return {value}
    return set(value)


def page_text(markup: str) -> str:
    plain: str = TAG_RE.sub(" ", markup)
    return SPACE_RE.sub(" ", html.unescape(plain)).strip()


def snippet(text: str, words: list[str]) -> str:
    lowered: str = text.lower()
    found: list[int] = []
    for word in words:
        position: int = lowered.find(word)
        if position != -1:
            found.append(position)
    first: int = min(found) if found else 0
    start: int = max(first - SNIPPET_RADIUS, 0)
    end: int = min(start + 2 * SNIPPET_RADIUS, len(text))
    return text[start:end]


def search(words: list[str], limit: int) -> int:
    status: int = refresh()
    if status != 0:
        print(json.dumps({"error": "docs build failed; see stderr"}), file=sys.stderr)
        return status

    index_path: Path = OUT_DIR / "searchindex.json"
    index: dict[str, Any] = json.loads(index_path.read_text(encoding="utf-8"))
    docnames: list[str] = [str(name) for name in index["docnames"]]
    lang: SearchEnglish = SearchEnglish({})

    stems: list[tuple[str, str]] = []
    for word in words:
        for token in lang.split(word):
            lowered: str = token.lower()
            stem: str = lang.stem(lowered)
            if lang.word_filter(stem):
                stems.append((lowered, stem))

    if not stems:
        print(
            json.dumps(
                {"error": "no searchable terms; stop words and numbers are ignored"}
            ),
            file=sys.stderr,
        )
        return 1

    per_term: list[tuple[set[int], set[int]]] = []
    for _, stem in stems:
        body_hits: set[int] = doc_ids(stem, index["terms"])
        title_hits: set[int] = doc_ids(stem, index["titleterms"])
        per_term.append((body_hits, title_hits))

    candidates: set[int] = set(range(len(docnames)))
    for body_hits, title_hits in per_term:
        candidates = candidates & (body_hits | title_hits)

    scored: list[tuple[int, str]] = []
    for doc_id in candidates:
        score: int = 0
        for _, title_hits in per_term:
            score = score + (TITLE_WEIGHT if doc_id in title_hits else BODY_WEIGHT)
        scored.append((score, docnames[doc_id]))
    scored.sort(key=lambda item: (-item[0], item[1]))

    tokens: list[str] = [token for token, _ in stems]
    results: list[dict[str, Any]] = []
    for score, docname in scored[:limit]:
        fjson_path: Path = OUT_DIR / f"{docname}.fjson"
        page: dict[str, Any] = json.loads(fjson_path.read_text(encoding="utf-8"))
        text: str = page_text(page["body"])
        results.append(
            {
                "docname": docname,
                "title": page_text(page["title"]),
                "score": score,
                "path": str(fjson_path),
                "snippet": snippet(text, tokens),
            }
        )

    output: dict[str, Any] = {
        "query": " ".join(words),
        "terms": [stem for _, stem in stems],
        "total": len(scored),
        "results": results,
    }
    print(json.dumps(output, indent=2))
    return 0


def main() -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(prog="python-docs-search")
    parser.add_argument("words", nargs="+")
    parser.add_argument("--limit", type=int, default=10)
    args: argparse.Namespace = parser.parse_args()
    return search(args.words, args.limit)


if __name__ == "__main__":
    sys.exit(main())
