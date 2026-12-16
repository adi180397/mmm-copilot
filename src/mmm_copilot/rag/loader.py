"""Read the downloaded Markdown files, clean them, and attach source information."""
import csv
import re
from pathlib import Path

from langchain_core.documents import Document

from ..data.config import ROOT

SKIP_FILES = {"documentation_map.md"}      # an index of the docs, not documentation itself


def clean_markdown(text: str) -> str:
    """Remove web-page leftovers but keep headings, tables, code and maths."""
    text = text.replace("\r\n", "\n")
    # header lines some doc systems put at the very top ("Project: /x/_project.yaml", "Book: ...")
    text = re.sub(r"\A(?:(?:Project|Book|Title|Description|Source|Last updated):[^\n]*\n)+\s*", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)                 # html comments
    text = re.sub(r"\{%.*?%\}|\{#.*?#\}", "", text, flags=re.S)        # template tags
    text = re.sub(r"<<[^>\n]*>>", "", text)                            # include directives
    text = re.sub(r"</?[A-Za-z][^>\n]*>", "", text)                    # html tags (keeps the text inside)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)              # images -> alt text
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)               # links  -> link text
    text = re.sub(r"^\s*>\s*\[!(\w+)\]\s*$", lambda m: f"{m.group(1).title()}:", text, flags=re.M)  # > [!NOTE]
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)                   # block-quote markers
    text = re.sub(r"[ \t]+\n", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _title(text: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", text, flags=re.M)
    return m.group(1).strip() if m else fallback


def _url_lookup(kb_dir: Path, root: Path) -> dict[str, str]:
    """file path (relative to the project) -> original web address, from the downloader's manifest.csv files."""
    lookup = {}
    for manifest in kb_dir.rglob("manifest.csv"):
        with open(manifest, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("status") == "success" and row.get("local_file"):
                    lookup[row["local_file"].replace("\\", "/")] = row["source_url"]
    return lookup


def load_documents(kb_dir: Path, root: Path = ROOT) -> list[Document]:
    kb_dir, root = Path(kb_dir), Path(root)
    urls = _url_lookup(kb_dir, root)
    docs = []
    for path in sorted(kb_dir.rglob("*.md")):
        if path.name in SKIP_FILES:
            continue
        text = clean_markdown(path.read_text(encoding="utf-8", errors="ignore"))
        if len(text) < 50:
            continue
        rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix()
        docs.append(Document(page_content=text, metadata={
            "source": urls.get(rel, rel),                       # the web address when we know it
            "file": rel,
            "title": _title(text, path.stem.replace("-", " ").title()),
            "section": path.parent.name,
        }))
    return docs