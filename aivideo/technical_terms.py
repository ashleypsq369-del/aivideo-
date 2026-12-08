"""Pair selected technical terms with consistent beginner definitions."""
import re

DEFINITIONS = {
    "DNS resolver":"A service that looks up answers to domain name queries.",
    "IP address":"A network address devices use to send and receive data.",
    "lexical analysis":"The compiler step that groups characters into tokens.",
    "abstract syntax tree":"A tree that shows how the parts of the code fit together.",
    "cache miss":"The requested data is absent from the cache being checked.",
    "DOCTYPE":"The declaration that asks a browser to use standards mode.",
    "DevTools":"The browser tools for inspecting a page, its files and errors.",
    "working directory":"The folder a terminal command starts from.",
    "href":"For a link, the address it opens when clicked.",
    "src":"The address of a file the page loads, such as an image.",
    "alt text":"A text alternative that conveys what an image contributes.",
    "relative path":"An address interpreted from the document's location.",
}


def glossary_definitions(lines):
    """Read concise reviewed glossary entries from a lesson manuscript."""
    entries = {}
    for line in lines:
        term, separator, definition = line.partition(":")
        if separator and 1 <= len(term.split()) <= 4 and 4 <= len(definition.split()) <= 35:
            meaning = definition.strip()
            meaning = re.sub(r"^" + re.escape(term.strip()) + r"\s+", "", meaning, flags=re.I)
            entries[term.strip()] = meaning[:1].upper() + meaning[1:]
    return entries


def attach_terms(plan, extra_definitions=None):
    """Explain each selected term once, then give the renderer its label and cue."""
    covered = {entry["term"] for scene in plan.scenes for entry in scene.visual.get("term_cards", [])}
    for scene in plan.scenes:
        if scene.kind!="teaching" or scene.teaching_role not in ("explain","worked_example","orientation","misconception"):
            continue
        if scene.title == "What you will learn":
            continue
        text=scene.narration
        matches=[]
        for term,definition in {**DEFINITIONS, **(extra_definitions or {})}.items():
            if term in covered:
                continue
            ending = r"s?(?!\w)" if term=="relative path" else r"(?!\w)"
            match=re.search(r"(?<!\w)"+re.escape(term)+ending,text,re.I)
            if match:
                matches.append((match.start(),term,definition))
        if not matches:
            continue
        chosen=sorted(matches)[:2]
        # Keep the original sentence intact so authored browser cues still match.
        for start,term,definition in reversed(chosen):
            if scene.visual.get("desktop_steps") or scene.visual.get("actions"):
                continue  # Authored speech is timed to the actions.
            if definition.rstrip(".").casefold() in text.casefold():
                continue
            end=re.search(r"[.!?](?=\s|$)",text[start:])
            offset = start + end.end() if end else len(text)
            sentence = text[start:offset]
            if re.match(re.escape(term) + r"\s+(?:is|means|refers to|stands for)\b", sentence, re.I):
                continue
            explanation = definition[0].lower() + definition[1:]
            punctuation = "" if end else "."
            text = text[:offset] + f"{punctuation} {term} means {explanation}" + text[offset:]
        scene.narration=text
        scene.visual["term_cards"]=[{"term":term,"definition":definition} for _,term,definition in chosen]
        covered.update(term for _,term,_ in chosen)
