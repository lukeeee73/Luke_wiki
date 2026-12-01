#!/usr/bin/env python3
"""Validate the Obsidian vault structure for Luke Wiki (notes · entities · concepts + routine news).

This is intentionally lightweight: it catches structural drift without trying to
parse every markdown nuance. Run from the repository root.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_TOP_LEVEL = {
    ".gitignore",
    "CLAUDE.md",
    "README.md",
}
ALLOWED_TOP_LEVEL_DIRS = {
    ".git",
    ".obsidian",
    "_templates",
    "archive",
    "raw",
    "scripts",
    "wiki",
}
ALLOWED_WIKI_ENTRIES = {"index.md", "log.md", "notes", "entities", "concepts", "news"}
NOTE_NAME_RE = re.compile(r"(\d{4}-\d{2}-\d{2}) .+\.md")
MY_VIEW_RE = re.compile(r"^## 내 생각\s*$(.*?)(?=^## |\Z)", re.DOTALL | re.MULTILINE)
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
SIGNAL_NAME_RE = re.compile(r"\d{4}-\d{2}-\d{2}\.md")


def markdown_files(base: Path) -> list[Path]:
    return sorted(p for p in base.rglob("*.md") if ".git" not in p.parts)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def frontmatter(path: Path) -> str:
    match = FRONTMATTER_RE.match(path.read_text(encoding="utf-8"))
    return match.group(1) if match else ""


def has_frontmatter(path: Path) -> bool:
    return bool(frontmatter(path))


def frontmatter_field(fm: str, name: str) -> str:
    match = re.search(rf"^{re.escape(name)}:\s*(.*)$", fm, re.MULTILINE)
    return match.group(1).strip() if match else ""


def frontmatter_tags(fm: str) -> list[str]:
    raw = frontmatter_field(fm, "tags")
    if raw.startswith("[") and raw.endswith("]"):
        return [tag.strip().strip('"\'') for tag in raw[1:-1].split(",") if tag.strip()]
    return []


def ticker_tag(fm: str) -> str | None:
    for tag in frontmatter_tags(fm):
        if tag not in {"routine-news", "watchlist", "dashboard", "meta", "market-summary", "signals"}:
            return tag
    return None


def has_company_intro(path: Path) -> bool:
    """신규 편입 스켈레톤 허용 조건 — 회사 소개 섹션에 본문이 있으면 유효."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^## 회사 소개\n+(.+?)(?=\n>|\n##|\Z)", text, re.DOTALL | re.MULTILINE)
    return bool(match and match.group(1).strip())


def marked_section(text: str, start: str, end: str) -> str:
    if start not in text or end not in text:
        return ""
    return text.split(start, 1)[1].split(end, 1)[0].strip()


def is_empty_routine_scaffold(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    sections = [
        marked_section(text, "<!-- OPEN_CLAIMS_START -->", "<!-- OPEN_CLAIMS_END -->"),
        marked_section(text, "<!-- FACTS_START -->", "<!-- FACTS_END -->"),
        marked_section(text, "<!-- DAILY_START -->", "<!-- DAILY_END -->"),
    ]
    meaningful = [
        re.sub(r"_\([^)]*비어 있음[^)]*\)_", "", section).strip()
        for section in sections
    ]
    return not any(meaningful)


def my_view_is_empty(text: str) -> bool:
    match = MY_VIEW_RE.search(text)
    if not match:
        return True
    body = re.sub(r"<!--.*?-->", "", match.group(1), flags=re.DOTALL)
    body = re.sub(r"^###.*$", "", body, flags=re.MULTILINE)
    body = body.replace("(Luke 작성 대기)", "")
    return not re.sub(r"[-\s]", "", body)


def check_knowledge_layer(errors: list[str], warnings: list[str]) -> None:
    wiki = ROOT / "wiki"
    for child in wiki.iterdir():
        if child.name not in ALLOWED_WIKI_ENTRIES:
            errors.append(f"Unexpected entry in wiki/: {rel(child)} (notes/entities/concepts/news만 허용)")
    for path in sorted((wiki / "notes").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(path)
        name = NOTE_NAME_RE.fullmatch(path.name)
        captured = frontmatter_field(fm, "captured")
        if not name:
            errors.append(f"Note must be named 'YYYY-MM-DD 제목.md': {rel(path)}")
        if not captured:
            errors.append(f"Note missing 'captured' date: {rel(path)}")
        elif name and not captured.startswith(name.group(1)):
            errors.append(f"Note filename date != captured ({captured}): {rel(path)}")
        if not MY_VIEW_RE.search(text):
            errors.append(f"Note missing '## 내 생각' section: {rel(path)}")
        elif my_view_is_empty(text):
            warnings.append(f"내 생각이 비어 있음: {rel(path)}")
    for folder, field in (("entities", "type"), ("concepts", "kind")):
        for path in sorted((wiki / folder).glob("*.md")):
            if not frontmatter_field(frontmatter(path), field):
                errors.append(f"{folder} page missing '{field}': {rel(path)}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    for child in ROOT.iterdir():
        if child.name.startswith(".") and child.name not in {".git", ".gitignore", ".obsidian"}:
            continue
        if child.is_dir() and child.name not in ALLOWED_TOP_LEVEL_DIRS:
            errors.append(f"Unexpected top-level directory: {child.name}/")
        if child.is_file() and child.name not in ALLOWED_TOP_LEVEL:
            errors.append(f"Unexpected top-level file: {child.name}")

    news_dir = ROOT / "wiki" / "news"
    ticker_paths: dict[str, str] = {}
    for path in markdown_files(ROOT):
        fm = frontmatter(path)
        relative = rel(path)

        if path.name == ".gitkeep":
            errors.append(f"Unnecessary empty Obsidian-visible placeholder: {relative}")
            continue

        if "routine-news" in fm and not relative.startswith("wiki/news/"):
            errors.append(f"routine-news frontmatter tag outside wiki/news: {relative}")

        if relative.startswith("wiki/news/") and path.name not in {
            "README.md",
            "_dashboard.md",
            "FORMAT.md",
            "glossary.md",
        }:
            if relative.startswith("wiki/news/markets/"):
                # 시장 노드 종합: wiki/news/markets/{map_id}/{market_id}.md (+ README)
                parts = Path(relative).parts
                if len(parts) != 5:
                    errors.append(
                        f"Market summary must live at wiki/news/markets/{{map_id}}/{{market_id}}.md: {relative}"
                    )
                if "market-summary" not in frontmatter_tags(fm):
                    errors.append(f"Market summary missing 'market-summary' tag: {relative}")
                continue
            if relative.startswith("wiki/news/signals/"):
                # 날짜별 시그널: wiki/news/signals/YYYY-MM-DD.md — 하루 한 파일이라
                # 루틴과 사람이 같은 파일을 동시에 고칠 일이 없다 (머지 충돌 방지).
                if not SIGNAL_NAME_RE.fullmatch(path.name):
                    errors.append(
                        f"Signal note must be named YYYY-MM-DD.md: {relative}"
                    )
                if "signals" not in frontmatter_tags(fm):
                    errors.append(f"Signal note missing 'signals' tag: {relative}")
                continue
            if not relative.startswith("wiki/news/tickers/"):
                errors.append(f"Ticker news log must live under wiki/news/tickers/: {relative}")
            if (
                "routine-news" in fm
                and is_empty_routine_scaffold(path)
                and not has_company_intro(path)
            ):
                errors.append(f"Empty routine-news scaffold should be deleted: {relative}")
            ticker = ticker_tag(fm)
            if ticker:
                if ticker in ticker_paths:
                    errors.append(
                        f"Duplicate routine-news ticker tag {ticker}: {ticker_paths[ticker]} and {relative}"
                    )
                ticker_paths[ticker] = relative

        if relative.startswith("wiki/"):
            if not has_frontmatter(path):
                errors.append(f"Missing YAML frontmatter: {relative}")

    if not news_dir.exists():
        errors.append("Missing routine news folder: wiki/news/")
    elif not (news_dir / "README.md").exists():
        errors.append("Missing news folder guide: wiki/news/README.md")
    elif not (news_dir / "tickers").is_dir():
        errors.append("Missing ticker news folder: wiki/news/tickers/")

    check_knowledge_layer(errors, warnings)

    for item in warnings:
        print(f"warning: {item}")

    if errors:
        print("Vault validation failed:\n")
        for item in errors:
            print(f"- {item}")
        return 1

    print("Vault validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
