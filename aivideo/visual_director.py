"""Select and explain local visuals without inventing source data."""
from .composition import extract_tables, icon_names, table_narration, table_scene_specs
from .local_visuals import direct_visuals, cover_spec
from .models import Scene, ScenePlan
from .visual_library import load_catalog

RECIPES = {
    "code_workbench": ("Animated code workbench", "Reveal source lines, then show the observed result beside the project tree."),
    "foundation_workspace": ("Working project", "Show the project files, terminal evidence, and browser result in one timed workspace."),
    "click_counter": ("Click handler", "Trace the click through the handler to the updated variable."),
    "html_anatomy": ("HTML anatomy", "Mark the opening tag, content, and closing tag in the example."),
    "html_semantics": ("Element roles", "Trace identical text from its tags to its page appearance and role."),
    "html_tree": ("Document branches", "Draw parent-child branches from the supplied markup."),
    "console_trace": ("Console value trace", "Animate the supplied operands into their named value and show its printed result."),
    "javascript_workbench": ("JavaScript workbench", "Show the changed code beside its console, request or page result."),
    "browser_navigation": ("Browser navigation", "Animate the Home and About links and show the changed address."),
    "browser_title_demo": ("Browser title and heading", "Show how the title changes the tab and the heading changes the page."),
    "layered_explainer": ("Layered explainer", "Combine a concept symbol, an excerpt and a narration cue."),
    "vector_addition": ("Vector addition", "Draw the supplied vectors tip to tail, then show the resultant and its component sum."),
    "linear_equation": ("Equation transformation", "Reveal each inverse operation and check the result by substitution."),
    "triangle_area": ("Geometry construction", "Split a rectangle diagonally to show why triangle area is half its base times height."),
    "straight_line_graph": ("Moving point on a line", "Connect each input, point and calculated output on a source-provided line."),
    "technical_workflow": ("Technical workflow", "Trace a computing process with an illustrated background and stage-by-stage guides."),
    "water_landscape": ("Water landscape", "Show water movement across a landscape."),
    "iteration_trace": ("Loop trace", "Highlight the current item and accumulate one line of output per iteration."),
    "image_path_repair": ("Browser path repair", "Show the missing image, the resolved request, and the image after the path changes."),
    "rule_diagram": ("Conditional diagram", "Show the source's trigger, prerequisite, time limit or change of state."),
    "expression_trace": ("Animated expression trace", "Derive tokens, a tree and example instructions from one expression."),
    "mechanism": ("Animated mechanism", "Use the source's entities and action to show a transfer or transformation."),
    "metric_groups": ("Metric measurement demonstration", "Show a metric quantity as groups of base units."),
    "local_cover": ("Illustrated opening", "Orient the viewer with a subject-matched picture or original artwork."),
    "local_illustration": ("Layered illustration", "Give the subject a concrete picture and reveal the key labels."),
    "sketch_collage": ("Animated sketch collage", "Introduce separate ideas with short labels and local icons without implying a sequence."),
    "illustration": ("Labelled figures", "Show recognizable parts or examples beside concise labels."),
    "sequence": ("Step-by-step diagram", "Reveal ordered steps in the order they occur."),
    "grouped_pipeline": ("Animated pipeline", "Keep the source's phase headings and reveal each labelled stage in order."),
    "worked_example": ("Worked example", "Show the intermediate stages of the solution."),
    "cause_effect": ("Cause-and-effect diagram", "Show the relationship stated in the source."),
    "comparison": ("Side-by-side comparison", "Give each alternative its own panel."),
    "before_after": ("Before-and-after comparison", "Show both source states and reveal what changes."),
    "cycle": ("Animated cycle", "Show the loop returning to its starting point."),
    "timeline": ("Animated timeline", "Put the dated events in chronological order."),
    "bar_chart": ("Animated bar chart", "Compare source values on a common scale."),
    "line_chart": ("Animated line graph", "Show change over ordered dates with time spacing."),
    "pictograph": ("Animated pictograph", "Turn the stated count out of a total into a visible part-to-whole comparison."),
    "data_table": ("Animated table", "Preserve the original headings, cells and units."),
    "country_map": ("Animated country map", "Use local map data to locate the countries named in the source."),
    "exploded_stack": ("Exploded figure", "Separate the source's ordered layers to reveal their position."),
    "isometric_route": ("Isometric route", "Use a schematic 3D scene to show the named stages of the route."),
    "recall": ("Predict and reveal", "Hold the question before revealing the answer."),
    "mapping": ("Analogy diagram", "Show the correspondence stated by the lesson."),
    "analogy": ("Illustrated analogy", "Compare a familiar action with the mechanism being explained."),
    "demo": ("Annotated demonstration", "Show the action and its visible result together."),
    "web_concept": ("Animated technical diagram", "Show the relevant web-development relationship with labelled graphics."),
    "cassava": ("Cutaway figure", "Show the mechanism and the parts around it."),
}


def prepare_source(source):
    prose, tables = extract_tables(source)
    planning_text = prose or ("Compare " + " and ".join(tables[0][0]) + "." if tables else source)
    return planning_text, tables


def choose_lesson_visuals(plan, text, tables):
    for spec in table_scene_specs(tables):
        headers = spec["headers"]
        insertion = next((i for i, scene in enumerate(plan.scenes)
                          if scene.kind in ("quiz", "flashcard", "summary")), len(plan.scenes))
        measure = spec["chart"]["column"] if spec.get("chart") else len(headers) - 1
        plan.scenes.insert(insertion, Scene(
            "teaching", f"{headers[measure]} by {headers[0]}",
            narration=table_narration(spec), visual=spec,
            source_excerpt=" | ".join(spec["rows"][0]), teaching_role="explain",
        ))
    direct_visuals(plan, text)
    if plan.scenes and plan.scenes[0].visual.get("presenter") and plan.topic.startswith(("L001 · ","L002 · ","L003 · ")):
        plan.scenes[0].visual["presenter"] = False
    from .mechanisms import direct_mechanisms

    direct_mechanisms(plan, text)
    from .expression_visual import add_expression_example
    from .source_demo import add_source_demo

    add_expression_example(plan, text)
    add_source_demo(plan, text)
    from .vector_lesson import add_vector_example
    from .equation_lesson import add_equation_example
    from .geometry_lesson import add_triangle_example
    from .graph_lesson import add_graph_example
    from .technical_visuals import add_technical_workflow

    add_vector_example(plan,text)
    add_equation_example(plan,text)
    add_triangle_example(plan,text)
    add_graph_example(plan,text)
    add_technical_workflow(plan,text)
    from .composition import select_icon
    from .visual_layers import add_diagram_layers, fallback_spec, intent_for, validate_layered_scene

    from .event_visual import direct_counter
    from .html_structure_visual import direct_html_example
    from .javascript_workshop import select_console_trace

    for scene in plan.scenes:
        select_console_trace(scene)
        direct_html_example(scene)
        direct_counter(scene)
        if scene.kind == "teaching" and not scene.visual.get("type"):
            scene.visual = fallback_spec(scene, text)
        spec = scene.visual
        if spec.get("type") == "sequence" and 3 <= len(spec.get("labels", [])) <= 5 and scene.teaching_role != "knowledge_check":
            assets = [select_icon(label) for label in spec["labels"]]
            if all(asset not in ("layers", "shapes", "circle-dot") for asset in assets) and len(set(assets)) == len(assets):
                spec.update(sequence_symbols=assets, layers=["illustrated stages", "direction of travel", "active stage marker"])
                if all(label.casefold() in scene.narration.casefold() for label in spec["labels"]):
                    spec["guide_phrases"] = list(spec["labels"])
        if scene.kind=="teaching":
            add_diagram_layers(scene,text)
        validate_layered_scene(spec)
        if scene.kind == "teaching":
            spec.setdefault("intent",intent_for(scene))
        if spec.get("type") != "demo" or len(spec.get("panels", [])) != 2 or spec.get("trace_path"):
            continue
        action, result = spec["panels"]
        from .code_workbench import code_bearing

        if scene.teaching_role == "worked_example" and code_bearing(action):
            spec["type"] = "code_workbench"
            spec["layers"] = ["project tree", "animated source editor", "observed result"]
            action_line = action.splitlines()[0][:50] if action.splitlines() else action[:50]
            result_line = result.splitlines()[0][:50] if result.splitlines() else (result[:50] or "See output")
            spec["guide_phrases"] = [action_line, result_line]
            continue
        first = select_icon(action+" "+scene.title)
        second = select_icon(result, used=(first,))
        spec["panel_symbols"] = [first, second]
    from .technical_terms import attach_terms

    attach_terms(plan)
    return plan


def describe_visuals(plan, *, provisional=False):
    catalog = load_catalog()
    from .composition import ICON_PACKS
    from zipfile import ZipFile

    asset_ledger = {}
    pack_licenses = {}
    choices = []
    for scene in plan.scenes:
        if scene.kind in ("quiz", "flashcard"):
            continue
        spec = scene.visual
        kind = spec.get("type", "title")
        name, reason = RECIPES.get(kind, ("Lesson visual", "Show the planned teaching material."))
        components = [name]
        if spec.get("layers"):
            components = spec["layers"]
        if spec.get("term_cards"):
            components = [*components,"Technical term definitions"]
        if spec.get("panel_symbols"):
            components += ["Local subject symbols", "Animated action-to-result connector"]
        if spec.get("template"):
            components.append(f"Local {spec['template']} template")
        if kind == "data_table" and spec.get("chart"):
            name = "Table and animated bar chart"
            reason += " The selected column has comparable numbers with the same unit."
            components += ["Animated bar chart"]
        if kind in ("data_table", "sketch_collage"):
            components += ["Narration-level trace in animated renders"]
        if spec.get("picture") in catalog:
            picture = catalog[spec["picture"]]
            components += [f"Local image credited to {picture['credit']}"]
            asset_ledger[picture["id"]] = {key:picture[key] for key in ("source","credit","license")}
        source_design = spec.get("source_design")
        if source_design:
            components.append(
                f"Supplied {source_design.get('library_version') or source_design.get('player', 'HTML')} source scene "
                f"{source_design.get('scene_id', '')}"
            )
        assets = list(dict.fromkeys([*spec.get("assets", []), *spec.get("panel_symbols", [])]))
        for asset in assets:
            if asset in asset_ledger or asset not in icon_names():
                continue
            prefix = asset.rpartition("/")[0]
            pack = ICON_PACKS[prefix+"/" if prefix else ""]
            if pack not in pack_licenses:
                with ZipFile(pack) as library:
                    pack_licenses[pack] = next((entry for entry in library.namelist()
                                                if entry.rsplit("/",1)[-1].upper().startswith(("LICENSE","COPYING"))),None)
            license_record = pack_licenses[pack]
            asset_ledger[asset] = {"pack":pack.name,"license_record":license_record,
                                   "review_required":license_record is None}
        choices.append({"chunk_id": scene.chunk_id or None, "scene": scene.title,
                        "visual_type": kind, "visual": name, "reason": reason,
                        "components": components,
                        "intent":spec.get("intent"), "cues":spec.get("guide_phrases") or spec.get("beat_phrases", []),
                        "assets": assets, "terms":spec.get("term_cards",[]),
                        **({"source_design": source_design} if source_design else {})})
    manifest = [{"id":key,"name":name,"purpose":purpose} for key,(name,purpose) in RECIPES.items()]
    return {"title": plan.topic, "provisional": provisional, "choices": choices, "renderers":manifest,
            "asset_ledger":asset_ledger,
            "local_library": {"icons": len(icon_names()), "credited_images": len(catalog),
                              "recipes": len(RECIPES)}}


def preview_visuals(text, topic=None, fmt="deep_dive", length="default", focus=""):
    if not text.strip():
        if not topic:
            raise ValueError("Enter a subject or paste lesson text.")
        plan = ScenePlan(topic, [Scene("title", topic, visual=cover_spec(topic, topic))])
        choose_lesson_visuals(plan, topic, [])
        result = describe_visuals(plan, provisional=True)
        motif = plan.scenes[0].visual["motif"]
        subject_options = {
            "water": ("cycle", "line_chart"), "plant": ("sequence", "exploded_stack"),
            "web_concept": ("demo", "before_after"),
            "browser": ("demo", "before_after"), "responsive_layout": ("demo", "before_after"),
            "orbit": ("timeline", "mapping"), "mechanical": ("exploded_stack", "sequence"),
        }
        if plan.scenes[0].visual.get("web_concept"):
            motif = "web_concept"
        picture = plan.scenes[0].visual.get("picture")
        formats = {
            "nasa-apollo8-earthrise": ("timeline", "demo"),
            "nasa-earth-at-night": ("country_map", "comparison"),
            "usgs-water-cycle": ("cycle", "cause_effect"),
        }.get(picture, subject_options.get(motif, ("sketch_collage", "illustration")))
        result["suggested_formats"] = [
            {"visual": RECIPES[kind][0], "reason": RECIPES[kind][1]}
            for kind in formats
        ]
        return result
    from .planner import plan as make_plan
    from .grouped_process import grouped_lesson

    planning_text, tables = prepare_source(text)
    from .metric_lesson import metric_lesson
    from .mechanisms import mechanism_lesson
    from .conditional_lesson import conditional_lesson

    plan = (metric_lesson(planning_text, topic, fmt, length, focus)
            or mechanism_lesson(planning_text, topic, fmt, length, focus)
            or conditional_lesson(planning_text, topic, fmt, length, focus)
            or grouped_lesson(planning_text, topic, fmt, length, focus))
    if plan is None:
        plan = make_plan(planning_text, topic, fmt=fmt, length=length, focus=focus,
                         independent=True, mode="basic")
    choose_lesson_visuals(plan, text, tables)
    return describe_visuals(plan, provisional=True)
