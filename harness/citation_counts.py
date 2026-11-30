import argparse
import re
import sys
from datetime import datetime, timezone

from harness.check_wikilint import PAPERS
from harness.search_related import OpenAlex, identifier, title_key, wiki_pages


INDEX = PAPERS.parent / "index.md"
ENTRY = re.compile(r"^(- \[[^\]]+\]\(papers/\d{4}/([^)/]+)\.md\) — .*?)(?: · Cited by\b[^·]*)?$")


def find_work(meta, client):
    if identifier(meta["source"]["url"]):
        try:
            return client.resolve(meta["source"]["url"])
        except ValueError as exc:
            if str(exc) != "no matching OpenAlex work":
                raise
    query = re.sub(r"[^\w\s-]", " ", meta["title"])
    results = client.get(filter=f"title.search:{query}", per_page=20).get("results", [])
    matches = [work for work in results if title_key(work.get("display_name") or "") == title_key(meta["title"])]
    return max(matches, key=lambda work: work.get("cited_by_count") or 0, default={})


def citation_label(meta, client, today):
    count = find_work(meta, client).get("cited_by_count")
    if not isinstance(count, int):
        return f" · Cited by: not found in OpenAlex ({today})"
    return f" · Cited by {count:,} (OpenAlex, {today})"


def update_index(text, client, pages, ids=None, today=None):
    today = today or datetime.now(timezone.utc).date().isoformat()
    metas = {meta["id"]: meta for _, meta in pages}
    lines = []
    for line in text.splitlines():
        match = ENTRY.match(line)
        if match and match[2] in metas and (not ids or match[2] in ids):
            line = match[1] + citation_label(metas[match[2]], client, today)
        lines.append(line)
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Add OpenAlex citation counts to wiki/index.md entries.")
    parser.add_argument("ids", nargs="*", help="Wiki IDs to update (default: every indexed paper)")
    args = parser.parse_args(argv)
    pages = wiki_pages()
    unknown = set(args.ids) - {meta["id"] for _, meta in pages}
    if unknown:
        parser.error("unknown wiki ID: " + ", ".join(sorted(unknown)))
    try:
        updated = update_index(INDEX.read_text(encoding="utf-8"), OpenAlex(), pages, set(args.ids))
    except ValueError as exc:
        print(f"citation update failed; index unchanged: {exc}", file=sys.stderr)
        return 1
    INDEX.write_text(updated, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
