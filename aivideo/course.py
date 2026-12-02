"""Extract ordered, complete lesson briefs from a course DOCX."""
from io import BytesIO
import re
from xml.etree import ElementTree
from zipfile import ZipFile


def read_course(data):
    with ZipFile(BytesIO(data)) as document:
        entry = document.getinfo("word/document.xml")
        if entry.file_size > 8_000_000:
            raise ValueError("The DOCX document is too large.")
        root = ElementTree.fromstring(document.read(entry))
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    prefix = "{" + ns["w"] + "}"
    lessons = []
    lines = None
    for paragraph in root.findall(".//w:body//w:p", ns):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", ns)).strip()
        if not text:
            continue
        style = paragraph.find("w:pPr/w:pStyle", ns)
        name = style.get(prefix + "val", "").casefold() if style is not None else ""
        lesson = re.fullmatch(r"Lesson\s+(\d+)\s*[:.\-–]\s*(.+)", text, re.I)
        if lesson:
            number, title = lesson.groups()
            lines = [text]
            lessons.append((int(number), title, lines))
        elif name == "heading1":
            lines = None
        elif lines is not None:
            lines.append(text)
    if not lessons:
        raise ValueError("Use numbered headings such as Lesson 1: Introduction in the course DOCX.")
    return [(number, title, "\n".join(lines)) for number, title, lines in lessons]
