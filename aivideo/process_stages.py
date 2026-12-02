"""Extract what a labelled stage acts on and what the source says it produces or checks."""
import re


def stage_view(stage):
    name, detail = stage["label"], stage["detail"]
    # Full-clause matches keep qualifiers and examples attached to their own stage.
    match = re.fullmatch(r"Reads (.+?) and groups them into (.+?)(?: \(([^()]+)\))?", detail, re.I)
    if match:
        source, result, examples = match.groups()
        voice = f"{name} begins with {source}. Grouping that input gives us {result}."
        if examples:
            voice += f" The categories here include {examples}."
        return [("Input", source), ("Groups", result)], voice
    match = re.fullmatch(r"Checks (.+?) against (.+?) to (?:build|produce) (.+)", detail, re.I)
    if match:
        item, rule, result = match.groups()
        return [("Check", item), ("Against", rule), ("Build", result)], (
            f"At {name}, the test is whether {item} fits {rule}. The structure we build is {result}.")
    match = re.fullmatch(r"Enforces (.+?) such as (.+)", detail, re.I)
    if match:
        rules, examples = match.groups()
        return [("Rules", rules), ("Checks", examples)], (
            f"{name} is a check on {rules}. Here that means looking at {examples}.")
    match = re.fullmatch(r"(?:Translates|Converts|Transforms|Maps) (.+?) (?:into|to) (.+?)(?:, (such as|handling) (.+))?", detail, re.I)
    if match:
        item, result, qualifier, extra = match.groups()
        voice = f"For {name}, take {item} as input. The output is {result}."
        if qualifier:
            voice += (f" One example is {extra}." if qualifier.lower() == "such as" else
                      f" Getting that output involves {extra}.")
        return [("Input", item), ("Output", result)], voice
    match = re.fullmatch(r"Improves (.+?) to reduce (.+?) without changing (.+)", detail, re.I)
    if match:
        item, target, invariant = match.groups()
        return [("Improve", item), ("Reduce", target), ("Preserve", invariant)], (
            f"{name} has a constraint. We can improve {item}, but {invariant} must stay the same. "
            f"The aim is to reduce {target}.")
    return [], f"{name}. {detail}."
