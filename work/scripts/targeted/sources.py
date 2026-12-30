"""Verify the seven authorized public articles. No model or provider requests.

The private directory is inside the git directory, outside versioned paths.
Place the seven public HTML source pages and seven paper PDFs there, each
named <id>.html and <id>.pdf according to the versioned source manifest.
"""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "work/search/targeted"
MANIFEST = EVIDENCE / "sources.json"
PRIVATE = ROOT / ".git/targeted-20261230"
IDS = ("graphrag", "hipporag2", "linearrag", "wikontic", "lightfoot", "specsqa", "bm25")


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Visible(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "iframe", "form", "input"):
            raise ValueError("Unexpected HTML in public abstract")
        if tag in ("p", "br", "div"):
            self.parts.append(" ")


def plain(html):
    parser = Visible()
    parser.feed(html)
    parser.close()
    return " ".join("".join(parser.parts).split())


def extract(page):
    title = plain(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
    if '<blockquote class="abstract mathjax">' in page:
        excerpt = page.split('<blockquote class="abstract mathjax">', 1)[1].split("</blockquote>", 1)[0]
        abstract = plain(excerpt).removeprefix("Abstract:").strip()
    else:
        excerpt = page.split('<div class="card-body acl-abstract">', 1)[1].split("</div>", 1)[0]
        abstract = plain(excerpt.split("</h5>", 1)[1])
    if not 250 <= len(abstract.encode("utf-8")) <= 5000 or re.search(r"[\w.-]+@[\w.-]+\.\w+", abstract):
        raise ValueError("Unexpected size or contact detail")
    return title, abstract


def inspect_source(key):
    html = (PRIVATE / (key + ".html")).read_bytes()
    pdf = (PRIVATE / (key + ".pdf")).read_bytes()
    if not pdf.startswith(b"%PDF") or b"%%EOF" not in pdf[-2048:]:
        raise ValueError("Invalid PDF")
    title, abstract = extract(html.decode("utf-8"))
    encoded = abstract.encode("utf-8")
    return dict(title=title, abstract_sha256=digest(encoded), abstract_bytes=len(encoded),
                pdf_sha256=digest(pdf)), abstract


def inputs():
    articles = json.loads(MANIFEST.read_text())
    if tuple(row["id"] for row in articles) != IDS:
        raise ValueError("Unexpected order, number or identity of articles")
    if len({r["abstract_sha256"] for r in articles}) != len(IDS):
        raise ValueError("Duplicate abstract")
    if sum("code" in row for row in articles) != 5:
        raise ValueError("Unexpected code count")
    result = {}
    for row in articles:
        facts, abstract = inspect_source(row["id"])
        if any(row[k] != v for k, v in facts.items()):
            raise ValueError("Source mismatch for " + row["id"])
        result[row["id"]] = abstract
    return result


if __name__ == "__main__":
    rows = inputs()
    print("Verified public abstracts and PDFs:", len(rows))
    print("Total UTF-8 bytes in normalized abstracts:", sum(len(t.encode()) for t in rows.values()))
