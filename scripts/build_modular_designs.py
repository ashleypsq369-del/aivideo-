"""Build named, engine-readable design modules from the v22 studio HTML.

The studio page remains the authoring source supplied by the user.  This
builder creates a maintainable source tree and a browser-ready bundle:

    aivideo/designs_v22/
        registry.json
        shared-design.css
        templates/<canonical-name>.html
        styles/<canonical-name>.css
    aivideo/design_stage_modular.html

The generated bundle keeps the existing Studio shell and animation runtime,
but gives every registered design a canonical name.  Legacy d-XX IDs remain
available in registry.json for migration and old lesson data.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = Path(r"C:\Users\User\Downloads\ai_studio_designs_v22.html")
OUTPUT = ROOT / "aivideo" / "designs_v22"
BUNDLE = ROOT / "aivideo" / "design_stage_modular.html"

TEMPLATE_RE = re.compile(
    r'<template\s+id="(?P<template_id>d\d+)"(?P<attrs>[^>]*)>'
    r'(?P<body>[\s\S]*?)</template>',
    re.IGNORECASE,
)
STYLE_RE = re.compile(r"<style(?:\s[^>]*)?>(?P<css>[\s\S]*?)</style>", re.IGNORECASE)


def slugify(value: str) -> str:
    value = re.sub(r"^D-?\d+\s*", "", value.strip(), flags=re.IGNORECASE)
    value = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return value or "unnamed-design"


def course_ids(lessons: list[str]) -> list[str]:
    result: list[str] = []
    for lesson in lessons:
        match = re.fullmatch(r"L(\d+)", lesson.upper())
        if not match:
            continue
        number = int(match.group(1))
        if number <= 20:
            course = "CL01"
        elif number <= 40:
            course = "CL02"
        elif number <= 60:
            course = "CL03"
        elif number <= 80:
            course = "CL04"
        elif number <= 100:
            course = "CL05"
        elif number <= 125:
            course = "CL06"
        else:
            course = "CAP"
        if course not in result:
            result.append(course)
    return result


def visual_family(name: str, subjects: list[str]) -> str:
    text = f"{name} {' '.join(subjects)}".lower()
    explicit = {
        "queryselector": "javascript_dom",
        "events-and-listeners": "javascript_dom",
        "browser-console": "javascript_dom",
        "arrays": "javascript_collections",
        "objects": "javascript_collections",
        "variable-scope": "javascript_scope",
        "variable-box-farm": "javascript_values",
        "decision-fork-if-else-flowchart": "control_flow",
        "loop-execution-cycle-with-exit": "control_flow",
        "function-machine": "functions",
        "class-blueprint-to-instances": "object_oriented_programming",
        "promise-traffic-light-and-async-await": "javascript_async",
        "loading-error-and-empty-states": "ui_states",
        "join-venn-and-table-merge": "sql_data",
        "transactions": "sql_data",
        "sql-query-to-result-grid": "sql_data",
        "sql-injection-defence": "sql_security",
        "git-three-zones": "git_workflow",
        "git-branch-pull-request-and-merge": "git_workflow",
        "ci-cd-pipeline-with-failure-halt": "delivery_pipeline",
        "container-versus-vm-layers": "containers",
        "docker-layer-cache": "containers",
        "docker-build-run-and-port": "containers",
        "three-tier-architecture-stack": "architecture",
        "full-stack-architecture-template": "architecture",
        "relative-file-path": "file_paths",
        "folder-tree-and-terminal": "file_system",
    }
    key = slugify(name)
    if key in explicit:
        return explicit[key]
    rules = [
        ("browser_network", ("http", "request", "response", "dns", "network", "waterfall")),
        ("html_structure", ("html", "tag", "doctype", "dom tree")),
        ("css_layout", ("css", "box model", "flexbox", "grid", "responsive")),
        ("javascript_dom", ("javascript", "queryselector", "event", "console", "array", "object", "fetch")),
        ("git_workflow", ("git", "commit", "branch", "merge", "pull request")),
        ("python_runtime", ("python", "virtual environment", "indentation", "list", "dictionary", "file")),
        ("sql_data", ("sql", "join", "transaction", "index", "database")),
        ("auth_security", ("auth", "hash", "permission", "injection", "security", "token")),
        ("fullstack_rendering", ("react", "rendering", "client", "server and client")),
        ("performance_operations", ("performance", "reliability", "loading", "error", "empty", "monitor")),
    ]
    for family, terms in rules:
        if any(term in text for term in terms):
            return family
    return "engineering_concept"


def extract_registrations(source: str) -> dict[str, dict[str, Any]]:
    """Read the JSON objects passed to DesignRuntime/DZ.register()."""
    registrations: dict[str, dict[str, Any]] = {}
    for match in re.finditer(r"(?:DZ|DesignRuntime)\.register\(\s*", source):
        decoder = json.JSONDecoder()
        try:
            value, _ = decoder.raw_decode(source[match.end():])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict) and re.fullmatch(r"d-\d+", str(value.get("id", ""))):
            registrations[str(value["id"])] = value
    return registrations


def canonical_map(registrations: dict[str, dict[str, Any]], templates: list[str]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    used: set[str] = set()
    for legacy in sorted(registrations, key=lambda item: int(item.split("-")[1])):
        base = slugify(str(registrations[legacy].get("name", legacy)))
        slug = base
        if slug in used:
            slug = f"{base}-{legacy.split('-')[1]}"
        used.add(slug)
        mapping[legacy] = slug
    # A registered design without a template still needs an explicit name in
    # the manifest; template extraction will report it as missing.
    for template_id in templates:
        legacy = f"d-{int(template_id[1:]):02d}"
        mapping.setdefault(legacy, f"template-{int(template_id[1:]):02d}")
    return mapping


def rewrite_template(template: str, legacy_id: str, canonical: str, meta: dict[str, Any]) -> str:
    old_template_id = legacy_id.replace("-", "")
    out = template
    out = re.sub(
        rf'(<template\s+id=")design-{re.escape(canonical)}("")',
        rf'\1design-{canonical}\2',
        out,
    )
    out = out.replace(f'data-design="{legacy_id}"', f'data-design="{canonical}"')
    out = re.sub(rf"\b{re.escape(old_template_id)}\b", canonical, out)
    out = out.replace(legacy_id, canonical)
    out = re.sub(
        rf'<template\s+id="{re.escape(canonical)}">',
        (
            f'<template id="design-{canonical}" '
            f'data-design="{canonical}" '
            f'data-legacy-id="{legacy_id}" '
            f'data-family="{meta["family"]}" '
            f'data-courses="{" ".join(meta["courses"])}" '
            f'data-roles="explain worked_example guided_practice debug">'
        ),
        out,
        count=1,
    )
    out = out.replace("class=\"dz-frame", "class=\"design-frame")
    out = re.sub(r"\bdz(?=[A-Za-z_-])", "design", out)
    out = re.sub(r"\bdz\b", "design", out)
    return out


def rewrite_css(css: str, mapping: dict[str, str]) -> str:
    out = css
    out = out.replace("#dz", "#design-stage")
    out = re.sub(r"\bdz(?=[A-Za-z_-])", "design", out)
    out = re.sub(r"\bdz\b", "design", out)
    for legacy, canonical in sorted(mapping.items(), key=lambda item: -len(item[0])):
        compact = legacy.replace("-", "")
        out = re.sub(rf"\b{re.escape(compact)}\b", canonical, out)
        out = out.replace(legacy, canonical)

    return out


def rewrite_bundle(source: str, mapping: dict[str, str], metadata: dict[str, dict[str, Any]]) -> str:
    out = source

    # Rename the runtime namespace and mount surface first.  Lowercase design
    # names are handled separately so DesignRuntime is not changed again.
    out = out.replace("DZ", "DesignRuntime")
    out = out.replace('id="dz"', 'id="design-stage"')
    out = out.replace("$(\"dz\")", '$("design-stage")')
    out = out.replace("#dz", "#design-stage")
    out = re.sub(r"\bdz(?=[A-Za-z_-])", "design", out)
    out = re.sub(r"\bdz\b", "design", out)

    # Give each registered template a stable, descriptive DOM ID and update
    # every engine reference to the same canonical design ID.
    for legacy, canonical in sorted(mapping.items(), key=lambda item: -len(item[0])):
        compact = legacy.replace("-", "")
        out = re.sub(
            rf'(<template\s+id="){re.escape(compact)}(")',
            rf'\1design-{canonical}\2',
            out,
        )
        out = re.sub(rf"\b{re.escape(compact)}\b", canonical, out)
        out = out.replace(legacy, canonical)

    # Remove the numeric prefix from the picker/runtime labels as well as the
    # machine-facing IDs.  The old ID is retained only in data-legacy-id.
    out = re.sub(r'("name"\s*:\s*")D-?\d+\s+', r'\1', out)

    # Carry the routing contract into the browser registry too.  This lets the
    # runtime inspect the same course/family/role information as Python.
    for canonical, meta in metadata.items():
        needle = f'DesignRuntime.register({{"id": "{canonical}",'
        routing = (
            f'"template_id": "design-{canonical}", '
            f'"family": {json.dumps(meta["family"])}, '
            f'"courses": {json.dumps(meta["courses"])}, '
            f'"roles": {json.dumps(meta["roles"])}, '
            f'"subjects": {json.dumps(meta["subjects"])}, '
        )
        out = out.replace(needle, needle + " " + routing, 1)

    # Add machine-readable metadata to every template root after the ID
    # rewrite.  This is intentionally data-* metadata, not visible text or
    # aria-label routing.
    for legacy, canonical in sorted(mapping.items(), key=lambda item: -len(item[1])):
        meta = metadata.get(canonical)
        if not meta:
            continue
        attrs = (
            f' data-design="{canonical}"'
            f' data-legacy-id="{legacy}"'
            f' data-family="{meta["family"]}"'
            f' data-courses="{" ".join(meta["courses"])}"'
            f' data-roles="explain worked_example guided_practice debug"'
        )
        out = out.replace(f'<template id="design-{canonical}">',
                          f'<template id="design-{canonical}"{attrs}>', 1)

    # The old runtime derived dNN from a design ID.  Canonical names contain
    # hyphens, so it must use the explicit template ID instead.
    out = out.replace(
        'var def=DesignRuntime.map[id],t=$(id.replace(/-/g,""));',
        'var def=DesignRuntime.map[id],t=$(def&&def.template_id||("design-"+id));',
    )
    out = out.replace(
        'DesignRuntime.map[def.id]=def;',
        'def.template_id=def.template_id||("design-"+def.id);DesignRuntime.map[def.id]=def;',
    )
    return out


def build(source_path: Path = DEFAULT_SOURCE) -> dict[str, Any]:
    source = source_path.read_text(encoding="utf-8")
    template_matches = list(TEMPLATE_RE.finditer(source))
    template_ids = [match.group("template_id") for match in template_matches]
    registrations = extract_registrations(source)
    mapping = canonical_map(registrations, template_ids)

    catalog: dict[str, dict[str, Any]] = {}
    catalog_path = ROOT / "visual_library" / "catalog_dz.json"
    if catalog_path.is_file():
        try:
            catalog = {entry["id"]: entry for entry in json.loads(catalog_path.read_text(encoding="utf-8"))}
        except (OSError, json.JSONDecodeError, KeyError, TypeError):
            catalog = {}

    metadata: dict[str, dict[str, Any]] = {}
    for legacy, value in registrations.items():
        canonical = mapping[legacy]
        catalog_value = catalog.get(legacy, {})
        lessons = list(dict.fromkeys(
            [str(x) for x in value.get("lessons", [])]
            + [str(x) for x in catalog_value.get("lessons", [])]
        ))
        subjects = [str(x) for x in catalog_value.get("subjects", value.get("subjects", []))]
        clean_name = re.sub(
            r"^D-?\d+\s*", "",
            str(catalog_value.get("name", value.get("name", canonical))),
            flags=re.I,
        )
        beats = []
        compact_legacy = legacy.replace("-", "")
        for beat in value.get("beats", []):
            item = dict(beat)
            if item.get("el"):
                item["el"] = re.sub(
                    rf"^{re.escape(compact_legacy)}(?=-|$)", canonical, str(item["el"])
                )
            beats.append(item)
        metadata[canonical] = {
            "id": canonical,
            "legacy_id": legacy,
            "name": clean_name,
            "courses": course_ids(lessons),
            "lessons": lessons,
            "subjects": subjects,
            "family": visual_family(str(value.get("name", "")), subjects),
            "roles": ["explain", "worked_example", "guided_practice", "debug"],
            "template_id": f"design-{canonical}",
            "template_file": f"templates/{canonical}.html",
            "style_file": f"styles/{canonical}.css",
            "slots": value.get("slots", {}),
            "beats": beats,
        }

    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    (OUTPUT / "templates").mkdir(parents=True)
    (OUTPUT / "styles").mkdir(parents=True)

    # The full source stylesheet is kept once for the bundle and as a source
    # reference.  Per-design style files contain the blocks that mention that
    # design; common layout rules remain in shared-design.css.
    # The source contains a comment mentioning literal <style> text before
    # the first real style element.  Remove comments before scanning so that
    # comment prose cannot swallow the design templates into a CSS module.
    style_source = re.sub(r"<!--[\s\S]*?-->", "", source)
    styles = list(STYLE_RE.finditer(style_source))
    shared_css = rewrite_css(styles[0].group("css") if styles else "", mapping)
    for style in styles[1:]:
        css = style.group("css")
        if not re.search(r"(?:data-design=\"d-|\bd\d{2}[-_])", css):
            shared_css += "\n\n" + rewrite_css(css, mapping)

    written: list[str] = []
    for match in template_matches:
        template_id = match.group("template_id")
        legacy = f"d-{int(template_id[1:]):02d}"
        canonical = mapping.get(legacy, f"template-{int(template_id[1:]):02d}")
        meta = metadata.get(canonical, {
            "family": "engineering_concept",
            "courses": [],
        })
        raw = f'<template id="{template_id}">{match.group("body")}</template>'
        named = rewrite_template(raw, legacy, canonical, meta)
        (OUTPUT / "templates" / f"{canonical}.html").write_text(named + "\n", encoding="utf-8")

        design_css = []
        for style in styles:
            css = style.group("css")
            if legacy in css or template_id in css or f'data-design="{canonical}"' in css:
                design_css.append(rewrite_css(css, mapping))
        (OUTPUT / "styles" / f"{canonical}.css").write_text("\n\n".join(design_css) + "\n", encoding="utf-8")
        written.append(canonical)

    registry = {
        "version": 1,
        "source": str(source_path),
        "runtime": "design_stage_modular.html",
        "designs": [metadata[key] for key in written if key in metadata],
        "aliases": {legacy: canonical for legacy, canonical in mapping.items()},
    }
    (OUTPUT / "registry.json").write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUTPUT / "shared-design.css").write_text(shared_css + "\n", encoding="utf-8")
    (OUTPUT / "README.md").write_text(
        "# CodeLaunch v22 design modules\n\n"
        "Each registered visual design has a canonical name, a template module, "
        "a style module, and a registry entry. `legacy_id` values such as `d-01` "
        "are compatibility aliases only. The renderer should select `id`, then "
        "validate `family`, `courses`, `roles`, required slots, and beat elements.\n\n"
        "The browser-ready file is generated at `aivideo/design_stage_modular.html`; "
        "the original Studio HTML is not modified.\n",
        encoding="utf-8",
    )

    bundle = rewrite_bundle(source, mapping, metadata)
    BUNDLE.write_text(bundle, encoding="utf-8")
    return {
        "source": str(source_path),
        "templates_found": len(template_matches),
        "registered_designs": len(registrations),
        "modules_written": len(written),
        "bundle": str(BUNDLE),
        "output": str(OUTPUT),
        "missing_registered_templates": sorted(
            legacy for legacy in registrations if f"d{int(legacy.split('-')[1]):02d}" not in template_ids
        ),
    }


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
