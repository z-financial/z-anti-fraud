"""Build the topic overview from in-place Markdown abstracts. Python 3.10+."""

import argparse
from pathlib import Path
import re
import sys
from urllib.parse import quote

START = "<!-- SUMMARY:START -->"
END = "<!-- SUMMARY:END -->"


def topics(path):
    heading = None
    summary = None
    anchors = set()
    fence = None
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        marker = line.strip()
        where = f"{path}:{number}"
        if fence:
            if marker.startswith(fence) and not marker.strip(fence[0]):
                fence = None
            continue
        if marker.startswith(("```", "~~~")):
            if summary is not None:
                raise ValueError(f"{where} move code examples below the abstract")
            fence = re.match(r"`+|~+", marker).group()
            continue
        if marker == START:
            if summary is not None or not heading:
                raise ValueError(f"{where} expected a unique ## heading before this abstract")
            summary = []
        elif marker == END:
            if summary is None or not any(summary):
                raise ValueError(f"{where} empty or unmatched abstract")
            yield heading, "\n".join(summary).strip()
            summary = None
            heading = None
        elif summary is not None:
            if line.startswith("#") or "](" in line:
                raise ValueError(f"{where} keep headings and links outside abstracts")
            summary.append(line.rstrip())
        elif line.startswith("## "):
            title = line[3:].strip()
            anchor = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            heading = (title, anchor) if anchor and anchor not in anchors else None
            anchors.add(anchor)
        elif marker:
            heading = None
    if summary is not None:
        raise ValueError(f"{path} missing {END}")


def render(root):
    sections = []
    for path in sorted(root.rglob("*.md")):
        relative = path.relative_to(root)
        if relative.parts[0] in {"archive", "abstracts"} or path.name.lower() == "readme.md":
            continue
        for (title, anchor), body in topics(path):
            link = "../" + quote(relative.as_posix()) + "#" + quote(anchor)
            sections.append(f"## [{title}]({link})\n\n{body}")
    if not sections:
        raise ValueError(f"{root} contains no marked abstracts")
    header = ("# Topic abstracts\n\nGenerated from the linked documents. "
              "Follow a heading for details. Edit the source topic to change its abstract.")
    return "\n\n".join([header, *sections]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs", type=Path, default=Path("doc"))
    parser.add_argument("--check", action="store_true", help="report stale output without writing")
    args = parser.parse_args()
    output = args.docs / "abstracts" / "topics.md"
    try:
        content = render(args.docs)
        if args.check:
            if not output.is_file() or output.read_text(encoding="utf-8") != content:
                raise ValueError(f"{output} is missing or stale. Regenerate the overview.")
            print(f"Current: {output}")
        else:
            output.parent.mkdir(exist_ok=True)
            output.write_text(content, encoding="utf-8", newline="\n")
            print(f"Updated {output}")
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
