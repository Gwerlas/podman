"""Every relative link of README.md and docs/ leads to a file, and to a heading
when it names one. Nothing is fetched: a link to another site is not checked.

A link to this project's own files on GitLab, the form that Ansible Galaxy
needs in the README, is read from the working tree: its "main" is this branch.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OWN = "https://gitlab.com/yoanncolin/ansible/roles/podman/-/"
INLINE = re.compile(r"\]\(([^)\s]+)\)")
REFERENCE = re.compile(r"^\[[^\]]+\]:\s*(\S+)", re.MULTILINE)
FENCE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
CODE_SPAN = re.compile(r"`[^`\n]*`")
ATX = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
SETEXT = re.compile(r"^(=+|-+)\s*$")


def slug(heading):
    """The anchor GitLab gives a heading."""
    text = re.sub(r"[`*_]|\[([^\]]*)\]\([^)]*\)", r"\1", heading).lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(path):
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    lines = text.splitlines()
    found = set()
    for number, line in enumerate(lines):
        heading = None
        if ATX.match(line):
            heading = ATX.match(line).group(1)
        elif number and SETEXT.match(line) and lines[number - 1].strip():
            heading = lines[number - 1]
        if heading is not None:
            base = slug(heading)
            candidate, count = base, 0
            while candidate in found:
                count += 1
                candidate = f"{base}-{count}"
            found.add(candidate)
    return found


def targets(path):
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    text = CODE_SPAN.sub("", text)
    return INLINE.findall(text) + REFERENCE.findall(text)


def problem(source, link):
    """What is wrong with a link, or None."""
    base = source.parent
    for prefix in ("blob/main/", "tree/main/"):
        if link.startswith(OWN + prefix):
            link, base = link[len(OWN + prefix):], ROOT
    if re.match(r"[a-z][a-z0-9+.-]*:", link):
        return None
    name, _, fragment = link.partition("#")
    target = source if not name else (base / name).resolve()
    if not target.exists():
        return "no such file"
    if fragment and target.suffix == ".md" and fragment not in anchors(target):
        return "no such heading"
    return None


class LinksTest(unittest.TestCase):
    def test_every_relative_link_resolves(self):
        pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("**/*.md"))]
        for page in pages:
            for link in targets(page):
                with self.subTest(page=page.relative_to(ROOT).as_posix(),
                                  link=link):
                    self.assertIsNone(problem(page, link))


if __name__ == "__main__":
    unittest.main()
