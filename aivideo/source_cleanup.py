"""Conservative cleanup shared by lesson and plain text planning."""
from __future__ import annotations

import re

URL = re.compile(r"https?://[^\s\])}>]+", re.I)
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
REF = re.compile(r"^\s*\[\d+\]\s*:\s*https?://\S+.*$", re.I)


def clean_teaching_source(value: str) -> tuple[str, list[str]]:
    """Remove citation URLs and markup while preserving claims and headings."""
    references: list[str] = []
    output: list[str] = []
    for raw in str(value or "").replace("\r\n", "\n").splitlines():
        line = raw.strip()
        if not line:
            if output and output[-1]:
                output.append("")
            continue
        if REF.match(line):
            references.extend(URL.findall(line))
            continue

        def link(match: re.Match) -> str:
            references.append(match.group(2))
            return "" if match.group(1).strip().isdigit() else match.group(1)

        line = LINK.sub(link, line)
        # Citation bundles commonly use [1](url), or bare [1] markers.
        line = re.sub(r"\[\d+\]\(https?://[^)]+\)", "", line)
        line = re.sub(r"\[(?:\s*\d+\s*,?\s*)+\]", "", line)
        line = re.sub(r"\[\d+\](?=\s*(?:[,.;]|$))", "", line)
        urls = URL.findall(line)
        references.extend(urls)
        line = URL.sub("", line)
        line = re.sub(r"^\s{0,3}#{1,6}\s*", "", line)
        line = re.sub(r"^\s*[-*+]\s+", "", line)
        line = re.sub(r"^\s*\d+[.)]\s+", "", line)
        line = re.sub(r"\*\*(.*?)\*\*|__(.*?)__|~~(.*?)~~|`([^`]*)`", 
                      lambda m: next((g for g in m.groups() if g is not None), ""), line)
        line = re.sub(r"(?<!\w)[*_]([^*_]+)[*_](?!\w)", r"\1", line)
        line = re.sub(r"[ \t]{2,}", " ", line).strip()
        if line:
            output.append(line)
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(output)).strip()
    return text, list(dict.fromkeys(references))
