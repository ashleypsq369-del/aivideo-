"""Derive editable Template Studio diagrams from values present in a narration."""
import re


def narrated_visuals(speech):
    phrases = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", speech.strip())
    steps = []
    for phrase in phrases:
        array = re.search(r"\b(?:array|list)\b[^.?!\[]*\[([\d\s.,-]+)\]", phrase, re.I)
        grid = re.search(r"\b([1-6])[- ]columns?\b", phrase, re.I)
        stages = re.search(r"\b(?:cycle|process|sequence)\s*[:—]\s*(.+)", phrase, re.I)
        if array:
            values=[v.strip() for v in array[1].split(",")]
            if 1<=len(values)<=9 and all(re.fullmatch(r"-?\d+(?:\.\d+)?",v) for v in values):
                steps.append(dict(op="template",template="array",heading="Array elements",
                                  fields={"values":values,"mark":0,"note":""},say=phrase))
                continue
        if grid and re.search(r"\bgrid\b",phrase,re.I):
            cols=int(grid[1])
            steps.append(dict(op="template",template="grid",heading="Grid columns",
                              fields={"cols":cols,"count":2*cols,"note":""},say=phrase))
            continue
        if stages:
            items=[v.strip(" .") for v in re.split(r"\s*(?:→|->|,\s*then\s+|;\s*then\s+)\s*",stages[1])]
            if 2<=len(items)<=5 and all(0<len(v)<=20 for v in items):
                kind="cycle" if "cycle" in stages[0].lower() else "flowchart"
                steps.append(dict(op="template",template=kind,heading=kind.title(),
                                  fields={"items":items},say=phrase))
                continue
        if steps:
            # Leave the demonstrated state in view through its explanation.
            steps[-1]["say"] += " " + phrase
        else:
            steps.append(dict(op="board",heading="Observe",values=[phrase],say=phrase))
    return steps if any(s["op"]=="template" for s in steps) else []
