"""Manuscript-led, beat-aligned scene plan for CodeLaunch lesson L002."""
from __future__ import annotations

import re
from html import escape, unescape
from pathlib import Path

from .models import Scene, ScenePlan


def _read_asset(name: str, fallback: str = "") -> str:
    path = Path(__file__).resolve().parents[1] / "curriculum" / "assets" / name / "index.html"
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return fallback


def _tree_scene_tree():
    # This is the element hierarchy only. The full document tree also has a
    # DocumentType node beside html; see _document_dom_tree below.
    return {
        "n": "html",
        "c": [
            {"n": "head", "c": [{"n": "title"}]},
            {"n": "body", "c": [
                {"n": "header", "c": [{"n": "h1"}]},
                {"n": "main", "c": [
                    {"n": "section", "c": [{"n": "h2"}, {"n": "p"}]}
                ]},
            ]},
        ],
    }


def _outer_tree():
    return {"n": "html", "c": [
        {"n": "head", "c": [{"n": "title"}]},
        {"n": "body", "c": [{"n": "h1"}]},
    ]}


def _document_dom_tree():
    """Show the declaration as a document-level node, beside the root element."""
    return {"n": "Document", "c": [
        {"n": "DocumentType"},
        {"n": "html", "c": [
            {"n": "head", "c": [{"n": "title"}]},
            {"n": "body", "c": [{"n": "h1"}]},
        ]},
    ]}


def build_l002_scene_plan(pack: dict) -> ScenePlan:
    """Build one coherent lesson from the uploaded/selected L002 manuscript pack."""
    script = pack.get("teaching_script") or {}
    demo = script.get("part_c_demo") or {}
    full_source = str(demo.get("code") or "").strip()
    if "<!DOCTYPE html>" not in full_source or "<head>" not in full_source:
        full_source = (
            "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
            "  <meta charset=\"UTF-8\">\n  <title>My Portfolio</title>\n"
            "</head>\n<body>\n  <header><h1>My Portfolio</h1></header>\n"
            "  <main><section><h2>Projects</h2><p>These are projects I have built.</p></section></main>\n"
            "</body>\n</html>"
        )
    # Keep the example exactly as authored in the manuscript (including its
    # About heading and placeholder paragraph). Expand only the compact markup
    # so each source line can animate beside the matching browser result.
    full_source = re.sub(
        r"(?m)^[ \t]*<header>\s*<h1>(.*?)</h1>\s*</header>",
        lambda match: "  <header>\n    <h1>" + match.group(1) + "</h1>\n  </header>",
        full_source, count=1, flags=re.I | re.S,
    )
    full_source = re.sub(
        r"(?m)^[ \t]*<main>\s*<section>\s*<h2>(.*?)</h2>\s*<p>(.*?)</p>\s*</section>\s*</main>",
        lambda match: ("  <main>\n    <section>\n      <h2>" + match.group(1) +
                       "</h2>\n      <p>" + match.group(2) +
                       "</p>\n    </section>\n  </main>"),
        full_source, count=1, flags=re.I | re.S,
    )
    starter = _read_asset("L002_starter")
    broken = _read_asset("L002_broken")
    solution = _read_asset("L002_solution")
    if not starter or not broken or not solution:
        raise ValueError("L002 needs its real starter, broken, and solution assets before rendering.")
    fix_old = ("      <p>These are projects I have built.</p>\n    </section>\n"
               "    <h2>Projects</h2>")
    fix_new = ("      <h2>Projects</h2>\n      <p>These are projects I have built.</p>\n"
               "    </section>")
    fixed_broken = broken.replace(fix_old, fix_new, 1)
    if fixed_broken == broken:
        raise ValueError("L002_broken does not contain the expected misplaced Projects heading.")
    if fix_new not in solution:
        raise ValueError("The narrated L002 nesting fix does not match L002_solution.")
    deliverable = str(pack.get("deliverable") or
                      "Build a valid single-page HTML document with header, main, sections, headings and paragraphs.")
    source_refs = [str(pack.get("source_file") or "L002 manuscript"), "L002 teaching script"]

    scenes: list[Scene] = []

    def add(title, role, steps, *, concept=None, takeaway="", visual_type="html_lesson",
            template_id=None, template_data=None):
        narration = " ".join(str(step.get("say", "")).strip() for step in steps
                             if str(step.get("say", "")).strip())
        visual = {"type": visual_type, "desktop_steps": steps}
        if template_id:
            visual["template_id"] = template_id
            visual["template_data"] = dict(template_data or {})
        if any(step.get("op") == "recall" for step in steps):
            # Make the four-second question pause part of the audio timeline,
            # not just a visual timer layered over narration.
            visual["phase"] = "recall"
            visual["recall_pause_seconds"] = 4
        if concept:
            visual["concept_name"] = concept
        scene = Scene(
            kind="teaching", title=title, narration=narration,
            teaching_role=role, takeaway=takeaway, source_refs=source_refs,
            visual=visual,
        )
        scenes.append(scene)
        return scene

    # Show the requested end state before opening code, then retrieve the two
    # most useful ideas from the project/file lesson.
    add("Preview the page we'll build", "worked_example", [
        {"op": "reload", "file": "index.html", "html": full_source,
         "say": ("Before we write code, here is the page we are working toward. The tab "
                 "says My Portfolio. The page has a main heading and a Projects section with "
                 "a short paragraph. We will build the structure one visible piece at a time.")},
    ], takeaway="The finished page has a tab title, a page heading, and a section with text.")

    add("Recall the project file", "orientation", [
        {"op": "recall", "question": "Which file did we create for the page last lesson?",
         "answer": "",
         "say": "Before we open the editor, which file did we create for the page last lesson?"},
        {"op": "board", "heading": "The page source file", "values": ["index.html stores the page code"],
         "say": "It was index dot html. That file stores the page code."},
    ], takeaway="The page source lives in index.html.")
    add("Recall where to check the page", "orientation", [
        {"op": "recall", "question": "After saving the file, where can you see the page?",
         "answer": "",
         "say": "After saving the page file, where can you see what it looks like?"},
        {"op": "board", "heading": "Check it in the browser", "values": [
            "The editor shows the code", "The browser shows the rendered page"],
         "say": ("Open it in a browser. The editor shows the instructions we wrote; the "
                 "browser shows the page those instructions produce.")},
    ], takeaway="The editor shows source code; the browser shows the rendered page.")

    # Explain the name with a small, lesson-specific code example before opening
    # those same lines in the editor.
    add("HTML: the language of web pages", "explain", [
        {"op": "board", "heading": "HTML", "card_kind": "abbr", "values": [
            "HTML = HyperText Markup Language",
            "HyperText: text can link to another page",
            "Markup: labels identify page content",
            "```<body>\n  <h1>My Portfolio</h1>\n  <p>My first website.</p>\n</body>"],
         "say": ("HTML stands for HyperText Markup Language. HyperText means text can link "
                 "to another page; markup means labels identify page content. In this example, "
                 "h1, or heading level one, marks the main heading, and p marks a paragraph. "
                 "Let's open these lines in the editor.")},
        {"op": "type", "file": "index.html", "text": (
             "<body>\n  <h1>My Portfolio</h1>\n  <p>My first website.</p>\n</body>"),
         "say": ("In the editor, the opening and closing h1 tags surround My Portfolio; "
                 "the p tags surround My first website. The browser uses those tags to show "
                 "a heading and a paragraph.")},
    ], concept="HTML", takeaway="HTML tags tell the browser what each piece of page content is.")

    concepts = {str(c.get("name", "")).casefold(): c
                for c in script.get("part_b_concepts", []) if isinstance(c, dict)}
    required_concepts = {"doctype", "html/head/body", "elements and tags",
                         "semantic hierarchy", "nesting"}
    missing_concepts = sorted(required_concepts - concepts.keys())
    if missing_concepts:
        raise ValueError("L002 manuscript is missing required concepts: " + ", ".join(missing_concepts))
    doctype_definition = (
        "DOCTYPE means Document Type Declaration. This line tells the browser to parse the page in standards mode. "
        "It comes before the html element and is not visible page content."
    )
    doctype_steps = [
        {"op": "board", "heading": "DOCTYPE", "card_kind": "abbr", "values": [
         "<!DOCTYPE html>", doctype_definition],
         "say": ("DOCTYPE stands for Document Type Declaration. It goes before the html element "
                 "and tells the browser which layout rules to use. It does not appear as page text. "
                 "Let's locate the line in the editor.")},
        {"op": "type", "file": "index.html",
         "text": ("<!DOCTYPE html>\n<html>\n<head><title>My Portfolio</title></head>\n"
                  "<body><h1>My Portfolio</h1></body>\n</html>"),
         "say": ("Here it is at the top of index.html, before the opening html tag. The browser "
                 "uses it to select standards mode, the normal layout rules for modern pages. "
                 "The declaration stays in the source; it is not visible page content.")},
        {"op": "diagram", "heading": "From the source line to browser mode",
         "diagram_type": ["f", 220, ["<!DOCTYPE html>", "Standards mode"], "#38BDF8"],
         "say": ("The arrow shows the effect of that source instruction: the browser chooses "
                 "standards mode before laying out the page.")},
        {"op": "diagram", "heading": "Where DOCTYPE sits in the document tree",
         "diagram_type": ["tr", 430, 38, _document_dom_tree(), "#0F766E"],
         "labels": ["DocumentType and html are at document level", "html contains head and body"],
         "say": ("This tree places DocumentType beside the html root at document level, not "
                 "inside it. A node is one item in the tree. Inside html, head and body are "
                 "children. In browser developer tools, DocumentType may appear as a row above html.")},
    ]
    add("DOCTYPE: choose the document mode", "explain", doctype_steps,
        concept="DOCTYPE", takeaway="DOCTYPE selects standards mode and sits before the html element.")

    structure_definition = (
        "The html element is the root element for the page's markup. The head holds information about the page; "
        "the body holds the content visitors see."
    )
    structure_steps = [
        {"op": "board", "heading": "Three outer parts", "values": [structure_definition],
         "say": ("Next, let's open the page structure. The html element is the root "
                 "element for the page's markup. Inside it, head holds information about the page, while body "
                 "holds the content people see.")},
        {"op": "type", "file": "index.html", "text": (
             "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
             "  <title>My Portfolio</title>\n</head>\n<body>\n"
             "  <h1>My Portfolio</h1>\n</body>\n</html>"),
         "say": ("Here is a small complete example in the editor. Lang is short for language. "
                 "The value en tells the browser this page is written in English; an "
                 "attribute is extra information inside an opening tag. The title in head names the browser tab. "
                 "The h1 in body is the visible page heading. Closing tags show where the "
                 "parts end. The h in h1 and h2 means heading; the number shows its level.")},
        {"op": "diagram", "heading": "The document element tree",
         "diagram_type": ["tr", 380, 62, _outer_tree(), "#0F766E"],
         "labels": ["html contains head and body", "title is in head", "h1 is in body"],
         "say": ("This view zooms in on the html element hierarchy. html is the root "
                 "element, meaning it is the outermost element. Its first branch is head, with title inside. Its second branch "
                 "is body, with h1 beneath it. In the full document tree, the separate "
                 "DocumentType item appears beside html, above this element hierarchy.")},
        {"op": "recall", "question": "Where does the browser get the tab title: head or body?",
         "answer": "",
         "say": "Pause and decide: where does the browser get the tab title, head or body?"},
        {"op": "board", "heading": "Answer: the title is in head", "values": [
            "<title>My Portfolio</title> is in <head>", "<h1>My Portfolio</h1> is in <body>"],
         "say": ("The title element belongs in head, and it names the browser tab. The h1 "
                 "element belongs in body, where it becomes the visible page heading.")},
    ]
    add("HTML document: html, head and body", "explain", structure_steps,
        concept="html, head and body", takeaway="head stores page information; body contains visible page content.")

    folder_tree_lines = [
        "First, look at the folder tree: portfolio contains Notes and Images.",
        "Notes and Images are siblings. The draft.html file sits inside Notes, so Notes is its parent.",
        "Now watch those same positions become HTML: html contains head and body, and title sits inside head.",
        "Indentation helps us read the levels. In HTML, the opening and closing tags establish nesting; spaces alone do not.",
    ]
    folder_scene = add("Folders and HTML share a tree shape", "explain", [
        {"op": "template", "template": "tree", "heading": "Project folder relationships",
         "fields": {"tree": "portfolio/\n  Notes/\n    draft.html\n  Images/"},
         "say": " ".join(folder_tree_lines[:2])},
        {"op": "template", "template": "tree", "heading": "HTML element relationships",
         "fields": {"tree": "html\n  head\n    title\n  body\n    h1\n    section"},
         "say": " ".join(folder_tree_lines[2:])},
    ], takeaway="Both examples show parents, children, and siblings; HTML nesting comes from tags, not spaces.")
    folder_scene.visual["custom_visual"] = True

    element_say = [
        "The opening tag is less-than p, class equals the quoted word intro, greater-than. The tag name p identifies a paragraph; class is an attribute name, and intro is its value.",
        "The complete element has its content and closing tag. The inner strong tag marks important text, so close it before the outer p tag.",
        "Now compare img, short for image. This is a void element: it has no child content and no closing tag. The card shows the tag name first.",
        "The example now adds attributes inside the opening tag. An attribute is a name and a value. src is short for source; it names the image file. alt means alternative text; its value describes the image for someone who cannot see it.",
        "Read this image example: less-than img, src equals team dot jpg, alt equals Team photo, greater-than. There is no closing img tag. Next, we will use real page code and see the result in a browser.",
    ]
    add("Elements and tags: opening, content, closing, and attributes", "explain",
        [{"op": "template", "template": "d-04", "fields": {},
          "say": " ".join(element_say)}],
        concept="elements and tags", takeaway="A paragraph has opening and closing tags; img is a void element with src and alt attributes.",
        template_id="d-04", template_data={
            "s_tag_name": "p", "s_tag_attrs": ' class="intro"',
            "s_content": 'Projects <strong>today</strong>',
            "s_attr_name": "src", "s_attr_value": "team.jpg",
            "s_alt_text": "Team photo", "say": "\n".join(element_say),
        })

    heading_question = "If <div>Projects</div> looks like a heading, what important information is missing?"
    add("A question about headings and page structure", "knowledge_check", [
        {"op": "recall", "question": heading_question, "answer": "",
         "say": "Look at the same word inside a generic div. If we style it to look like a heading, what information is still missing?"},
        {"op": "board", "heading": "A heading role and level", "values": [
            "A div is a generic container; its appearance can be styled",
            "<h2>Projects</h2> identifies a level-two heading",
            "Heading navigation can find the h2, but not the generic div as a heading"],
         "say": "It is missing a heading role and level. A div is short for division and is a generic container. The h2 element marks Projects as a level-two heading, so heading navigation can find it."},
    ], concept="semantic hierarchy",
        takeaway="A large-looking generic container is not a semantic heading.")

    semantic_compare_lines = [
        "Here the word Projects is the same in both examples. Div is short for division; it creates a generic container.",
        "A style rule can make that generic text look large, but appearance alone does not give it a heading role.",
        "The h2 element means heading level two. A heading-navigation tool can find it in the document outline.",
        "The two lines could look equally large after styling, but h2 keeps its structural meaning. Use h1 for the page title and h2 for a section heading.",
    ]
    semantic_html = ["<main>", "  <div class=\"large\">Projects</div>",
                     "  <h2>Projects</h2>", "</main>"]
    semantic_css = [".large, h2 { font-size: 2rem; font-weight: 700; }"]
    semantic_speech = " ".join(semantic_compare_lines)
    add("Same words, different HTML structure", "explain", [
        {"op": "template", "template": "live-lab", "heading": "Same words, different HTML structure",
         "fields": {"html": semantic_html, "css": semantic_css,
                    "changes": [], "pick": "h2"},
         "say": semantic_speech}],
        takeaway="Visual size can change; a semantic heading still has a heading role and level.",
        template_id="live-lab", template_data={
            "title": "Same words, different HTML structure",
            "html": semantic_html,
            "css": semantic_css,
            "changes": [], "pick": "h2",
            "say": "\n".join(semantic_compare_lines),
        })

    semantics_steps = [
        {"op": "type", "file": "index.html", "text":
         "<header>\n  <h1>My Portfolio</h1>\n</header>\n<main>\n  <section>\n    <h2>Projects</h2>\n    <p>These are projects I have built.</p>\n  </section>\n</main>",
         "say": ("Semantic means meaningful, and hierarchy means levels that organize a page. "
                 "Here is a real example in the editor. The header introduces the page; main "
                 "marks its central content; and section groups related content. The tag names "
                 "tell us each region's role, even before we style it.")},
        {"op": "diagram", "heading": "Page landmarks and heading levels",
         "diagram_type": ["tr", 300, 28, _tree_scene_tree(), "#0F766E"],
         "labels": ["body", "header with h1", "main with section, h2 and paragraph"],
         "say": ("Now follow the tree. Header and main are children of body. Inside main, "
                 "section contains h2 and p. The h1 names the page; h2 names the Projects "
                 "section. CSS can change their appearance, but not those structural roles.")},
    ]
    add("Semantic hierarchy: headings and page regions", "explain", semantics_steps,
        concept="semantic hierarchy", takeaway="Semantic elements and heading levels communicate how page content is organized.")

    nesting_steps = [
        {"op": "type", "file": "index.html", "text":
         "<section>\n  <h2>Projects</h2>\n  <p>These are projects I have built.</p>\n</section>",
         "say": ("Let's read this example in the editor. The opening section tag comes first. "
                 "The h2 and p appear inside it, before the closing section tag. Indentation "
                 "helps us follow the code, but the tags establish which elements are nested.")},
        {"op": "diagram", "heading": "The section owns two children",
         "diagram_type": ["tr", 360, 90,
                          {"n": "section", "c": [{"n": "h2"}, {"n": "p"}]}, "#0F766E"],
         "labels": ["section", "h2", "p"],
         "say": ("The tree now makes that relationship visible: section is the parent, and "
                 "h2 and p are its children. They are siblings because they share the same "
                 "parent. The Projects heading is inside h2; the paragraph is its own sibling.")},
    ]
    add("Nesting: read the parent and children", "explain", nesting_steps,
        concept="nesting", takeaway="Elements between a parent's tags become its children.")

    def rendered_text(tag, fallback):
        match = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}\s*>", full_source, re.I | re.S)
        return unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip() if match else fallback

    page_title = rendered_text("title", "My Portfolio")
    page_h1 = rendered_text("h1", "My Portfolio")
    page_h2 = rendered_text("h2", "About")
    page_paragraph = rendered_text("p", "...")

    # Keep the source and browser result together in the lesson's actual editor example.
    demo_say = [
        "At the very top, this exact line is the Document Type Declaration. It tells the browser to use standards mode; it does not become visible page content.",
        "The html element is the outer container for the page. The lang attribute means language, and en identifies English.",
        "The opening head tag begins the area for information about the page. This information does not appear in the page body.",
        "Meta means information about the document. Charset is short for character set and names the text encoding. UTF-8 means Unicode Transformation Format, 8-bit. It stores text using one to four 8-bit bytes for each character, including characters from many writing systems.",
        "This viewport setting tells the browser to use the device screen width for the page layout. Initial scale one point zero sets the starting zoom to 100 percent.",
        f"The title element names the browser tab. Watch the tab at the top right: {page_title} appears there.",
        "The slash before head marks its closing tag. It ends the page-information area.",
        "The body begins the part that contains the visible page content. The browser preview will build that content on the right.",
        "Header marks the introductory area of this page. It is a structural label, so this tag itself does not print the word Header on the page.",
        f"Here is h one, read as heading level one. Its text, {page_h1}, now appears as the main heading in the browser preview.",
        "This closing header tag ends that introductory group. It does not add another visible line.",
        "Main marks the central content of the page. It helps identify the page's primary content region.",
        "Section groups related content inside main. Next, its heading and paragraph will appear together in the browser.",
        f"H two means heading level two. {page_h2} appears beneath the main heading as a section heading; its level gives it meaning even if styling changes its size.",
        f"The p tag means paragraph. Its sample text, {page_paragraph}, appears below {page_h2} in the browser preview.",
        f"The closing section tag ends the group containing {page_h2} and its paragraph. They are children of section.",
        "The closing main tag ends the central content region, including that section.",
        "The closing body tag ends the visible page content. All of the displayed words came from elements inside body.",
        "The final closing tag ends the html root element. We have now read the complete source and its matching page; after saving, refresh the browser to verify your own result.",
    ]
    if len(full_source.splitlines()) != len(demo_say):
        raise ValueError("L002 source lines and D-19 narration beats must stay aligned.")

    add("Read the full HTML and watch its page render", "worked_example", [
        {"op": "template", "template": "d-19", "fields": {},
         "say": " ".join(demo_say)}],
        takeaway="The browser result follows the semantic structure in the complete HTML source.",
        template_id="d-19", template_data={
            "s_filename": "index.html", "s_code_lines": full_source.splitlines(),
            "s_render_title": page_title,
            "s_render_h1": page_h1,
            "s_render_h2": page_h2,
            "s_render_p": page_paragraph,
            "say": "\n".join(demo_say),
        })

    changed_title = full_source.replace(
        f"<title>{page_title}</title>", "<title>Portfolio practice</title>", 1
    )
    changed_heading = changed_title.replace(
        f"<h2>{page_h2}</h2>", "<h2>My Projects</h2>", 1
    )
    if changed_title == full_source or changed_heading == changed_title:
        raise ValueError("L002 needs the exact title and h2 source lines for its live edit demonstration.")
    title_test_steps = [
        {"op": "type", "file": "index.html", "text": full_source,
         "say": (f"Let's test which part of the source controls each result. In the editor, "
                 f"the title is {page_title}, and the section heading is {page_h2}. First, "
                 "we will change only the title in head and check the browser tab.")},
        {"op": "edit", "file": "index.html", "old": f"<title>{page_title}</title>",
         "text": "<title>Portfolio practice</title>",
         "say": "I changed only the text inside the title element. The h1 and h2 in the body are untouched."},
        {"op": "save", "file": "index.html",
         "say": "Now I save the file so the browser can read the updated source."},
        {"op": "reload", "file": "index.html", "html": changed_title,
         "say": ("After refresh, Portfolio practice appears in the browser tab. The page "
                 f"heading and {page_h2} section heading stay the same, because they come "
                 "from body elements.")},
        {"op": "edit", "file": "index.html", "old": "<h2>" + page_h2 + "</h2>",
         "text": "<h2>My Projects</h2>",
         "say": "Now I change only the h2 text in body. The title element in head stays Portfolio practice."},
        {"op": "save", "file": "index.html",
         "say": "Save that second change, then we will refresh once more."},
        {"op": "reload", "file": "index.html", "html": changed_heading,
         "say": ("The page now shows My Projects as the section heading, while the tab "
                 "still reads Portfolio practice. That is the evidence: title changes the "
                 "tab; h2 changes visible page content.")},
    ]
    add("Change one line and compare the browser result", "worked_example", title_test_steps,
        takeaway="The title in head names the browser tab; h2 in body names a visible section heading.")

    guided_steps = [
        {"op": "type", "file": "index.html", "text": starter,
         "say": ("Now let's practise together with the actual starter file. It already has "
                 "the document declaration, head and body, a page heading, a main area, a "
                 "Projects section and its h2 heading. The comment inside that section is "
                 "our cue for the next small change.")},
        {"op": "recall", "question": "What should appear under Projects, before the closing section tag?",
         "answer": "",
         "say": "Look at the starter and predict: what belongs under Projects before the section closes?"},
        {"op": "board", "heading": "A paragraph describes the section", "values": [
            "Keep the paragraph inside <section>", "Place it after <h2>Projects</h2>",
            "Replace the comment; leave the outer page structure alone"],
         "say": ("A short paragraph belongs there. It goes after the Projects heading but "
                 "before the closing section tag. We'll replace the comment and keep the "
                 "outer document structure as it is.")},
        {"op": "edit", "file": "index.html",
         "old": "      <!-- Add a paragraph that describes these projects. -->",
         "text": "      <p>These are projects I have built.</p>",
         "say": ("Watch the comment become a paragraph element. The opening p tag starts "
                 "the paragraph, the sentence is its content, and the closing p tag ends it.")},
        {"op": "save", "say": "Save the starter after this one small change."},
        {"op": "reload", "file": "index.html", "html": starter.replace(
            "      <!-- Add a paragraph that describes these projects. -->",
            "      <p>These are projects I have built.</p>"),
         "say": ("The browser now shows the heading with its description underneath. In the "
                 "Elements tree, h2 and p should both be children of section. That is the "
                 "evidence that our edit is in the right place.")},
    ]
    add("Guided practice: complete the Projects section", "guided_practice", guided_steps,
        takeaway="Add content inside the section, then confirm the result in the page and element tree.",
        visual_type="html_lesson")

    # The supplied broken asset is valid HTML, but Projects is outside the
    # section it is meant to describe. Inspect the parsed element tree.
    debug_steps = [
        {"op": "board", "heading": "Debugging means finding the cause", "card_kind": "def", "values": [
            "Compare the expected result with what appears",
            "Use the browser's Elements tree as evidence",
            "Change one thing, then check the same result again",
            "```    </section>\n    <h2>Projects</h2>"],
         "say": ("Before we touch the code, let's name the work. Debugging means finding "
                 "the cause of a problem by comparing what we expect with what happens, "
                 "then checking a small fix. Here is the exact clue in our page: the section "
                 "closes before the Projects heading. We'll reproduce that structure in the "
                 "editor, then check where the browser places the heading.")},
        {"op": "type", "file": "index.html", "text": broken,
         "say": ("The editor now shows the exact starting code. Notice that the section "
                 "closes before the Projects heading. We will leave the code unchanged and "
                 "check where the browser placed that heading.")},
        {"op": "reload", "file": "index.html", "html": broken,
         "say": ("The browser displays the paragraph first and Projects underneath. A page "
                 "can still render when its grouping is wrong, so appearance alone is not "
                 "enough. Next we'll inspect the element relationships instead of guessing.")},
        {"op": "board", "heading": "Developer Tools (DevTools)", "card_kind": "abbr", "values": [
            "The browser's built-in inspector", "Elements shows the structure the browser read",
            "An indented row is inside the row above it"],
         "say": ("Open the browser's Developer Tools, often shortened to DevTools. The "
                 "Elements tab is an inspector: it shows the structure the browser read from "
                 "our code. When one row is indented under another, it is inside that parent.")},
        {"op": "devtools", "tab": "Elements", "lines": [
            "<main>", "  <section>", "    <p>These are projects I have built.</p>",
            "  </section>", "  <h2>Projects</h2>  <- child of main, outside section", "</main>"],
         "say": ("In the Elements panel, the indented tree shows Projects directly inside "
                 "main, after the section has closed. So Projects is not a child of section. "
                 "That tree is our evidence; the page's appearance alone did not prove the parent.")},
        {"op": "board", "heading": "Record the debugging evidence", "values": [
            "Observed: Projects appears after the paragraph",
            "Expected: heading inside section, before its paragraph",
            "Evidence: Elements shows h2 under main, outside section",
            "Hypothesis: the section closes too early",
            "Change one thing, then check page and tree again"],
         "say": ("Let's record the reasoning before editing. We saw Projects after the "
                 "paragraph; we expected it inside section before that paragraph. Elements "
                 "shows it under main instead. Our hypothesis is that the section closes too "
                 "early. We will make one change, then check both the page and the tree again.")},
        {"op": "recall", "question": "What one edit will put Projects inside section before its paragraph?",
         "answer": "",
         "say": "Before I edit, take a moment: what one move will put Projects in the right place?"},
        {"op": "board", "heading": "Move the heading inside section", "values": [
            "Place <h2>Projects</h2> before the paragraph",
            "Keep both elements between the opening and closing section tags"],
         "say": ("Move the Projects heading above the paragraph, but keep both inside "
                 "the section's opening and closing tags. That is the one change we will "
                 "make, then verify in Elements.")},
    ]
    add("Debug the misplaced heading", "misconception", debug_steps,
        concept="nesting", takeaway="The Elements panel shows whether a heading has the intended parent.")

    fix_steps = [
        {"op": "type", "file": "index.html", "text": broken,
         "say": ("Let's make only the change we predicted. I will move the h2 heading "
                 "inside section and above its paragraph. That keeps the heading before its "
                 "description, and leaves the rest of the page alone.")},
        {"op": "edit", "file": "index.html",
         "old": fix_old,
         "text": fix_new,
         "say": "Watch Projects move inside section and above the paragraph. We changed only that misplaced block."},
        {"op": "save", "say": "Save the corrected file before checking the browser again."},
        {"op": "devtools", "tab": "Elements", "lines": [
            "<main>", "  <section>", "    <h2>Projects</h2>",
            "    <p>These are projects I have built.</p>", "  </section>", "</main>"],
         "say": ("Now both h2 and p appear beneath section in Elements. They share one "
                 "parent, and the heading comes before its description in the source order.")},
        {"op": "reload", "file": "index.html", "html": fixed_broken,
         "say": ("The browser now displays Projects before the paragraph. We checked both "
                 "the page and the Elements tree, so the fix matches the intended structure. "
                 "Finally, confirm the title, header and main area are still present. This "
                 "regression check means making sure our fix did not break something that "
                 "already worked.")},
        {"op": "board", "heading": "Debug record: verified", "values": [
            "Single change: moved h2 inside section",
            "Re-test: page and Elements tree now match",
            "Regression check: title, header, and main remain"],
         "say": ("Let's finish the record. Our single change moved the heading into its "
                 "section. After re-testing, both the visible page and Elements tree match. "
                 "The title, header and main area still work, so the fix passed its regression "
                 "check.")},
    ]
    add("Fix it and verify the page", "worked_example", fix_steps,
        takeaway="Move a misplaced heading inside its section, then check the tree and rendered order.")

    # Independent task ends at the starter and success criteria; the solution
    # remains separate until after the learner's attempt.
    task_steps = [
        {"op": "board", "heading": "Your turn: build the page", "values": [
            "Start from L002_starter/index.html",
            "Keep the existing document, page heading, and Projects heading",
            "Add a paragraph and create a second section with its own heading and paragraph",
            "Check the tab title, visible page, and parent-child tree",
            "Use sample text; do not add private information",
            "Save your own attempt before opening L002_solution/",
            "```L002_starter/index.html\n<main>\n  <section>\n    <h2>Projects</h2>\n  </section>\n</main>"],
         "say": ("Now it is your turn to build from the starter. It already contains the "
                 "outer document, page heading, and Projects heading. Add a paragraph "
                 "inside Projects, then create a second section with its own heading and "
                 "paragraph. Open the page in a browser and inspect the element tree. Save "
                 "your attempt before you compare it with the separate solution.")},
        {"op": "board", "heading": "Explain your evidence", "values": [
            "What changed?", "What did you expect?", "What did the browser show?",
            "Which element is the heading's parent?", "What failed, and how did you find the cause?"],
         "say": ("When you finish, explain what you changed, what you expected, what the "
                 "browser showed, and which element is the heading's parent. That "
                 "explanation is how we know the structure makes sense to you. Also record "
                 "what failed and what evidence helped you find the cause.")},
        {"op": "board", "heading": "10-point checkpoint", "card_kind": "task", "values": [
            "Correct page structure: 4 points", "Explain your choices: 2 points",
            "Debugging and test evidence: 2 points", "Readable, reproducible project: 2 points"],
         "say": ("Your work is reviewed out of ten points: four for correct structure, two "
                 "for explaining your choices, two for debugging and test evidence, and two "
                 "for clear project work that another person can reproduce from the starter. "
                 "Use sample text and leave private information out of the page.")},
    ]
    for step in task_steps:
        if step.get("op") == "board":
            step["card_kind"] = "task"
    add("Independent practice: build and explain", "independent_practice", task_steps,
        takeaway="Build from the starter, verify the page and tree, and save your attempt before comparing the solution.",
        visual_type="html_lesson")

    check_steps = [
        {"op": "recall", "question": "How do DOCTYPE and nesting fit into one page?",
         "answer": "",
         "say": "One last check. How do DOCTYPE and nesting fit together in this page?"},
        {"op": "board", "heading": "Two kinds of structure", "values": [
            "DOCTYPE sits at document level before html",
            "html contains head and body",
            "Elements nest inside sections; Elements view confirms each parent"],
         "say": ("DOCTYPE sits at document level before html, and selects the browser's "
                 "standards mode. Inside html, head and body contain the page parts. Nesting "
                 "then places each heading and paragraph inside its section. The Elements "
                 "view lets us check those parent relationships.")},
    ]
    add("Final knowledge check: declaration and nesting", "knowledge_check", check_steps,
        takeaway="DOCTYPE sets the browser mode; nesting organizes elements inside the page.",
        visual_type="html_lesson")

    risk_steps = [
        {"op": "recall", "question": "If the closing section tag moves above its heading, what could the Elements tree show?",
         "answer": "",
         "say": ("Now think about a small mistake. If the closing section tag moves above "
                 "its heading, what might the Elements tree show?")},
        {"op": "board", "heading": "Use the tree to locate the problem", "values": [
            "The heading may sit outside its intended section",
            "Check the indentation and parent row in Elements",
            "Move one tag, then inspect the page and tree again"],
         "say": ("The heading could end up outside the section it is meant to describe. "
                 "In Elements, check which row it is nested under. Then move just the "
                 "closing tag and inspect the page and tree again. That is how we test a "
                 "hypothesis instead of changing several things at once.")},
    ]
    add("Final knowledge check: test the nesting", "knowledge_check", risk_steps,
        takeaway="If a closing tag moves, use the Elements tree to check which parent owns each heading.",
        visual_type="html_lesson")

    recap_lines = [
        "HTML means HyperText Markup Language. DOCTYPE means Document Type Declaration; <!DOCTYPE html> goes before <html> and requests standards mode.",
        "The <html> root contains <head> and <body>. <title> in head names the browser tab; body holds visible page content.",
        "An opening tag starts an element; a closing tag ends it. Attributes add details inside the opening tag, such as class=\"intro\".",
        "header, main, and section mark page regions. h1 and h2 mean heading levels one and two; CSS can change appearance, not their heading role.",
        "Nesting places elements inside a parent. Keep the Projects h2 and p inside section; use Elements to check their parent and order.",
    ]
    recap_intro = "Let's pause and bring together the ideas from the page we built."
    recap_beats = [recap_intro + " " + recap_lines[0], *recap_lines[1:]]
    add("Lesson summary: one page, clearly structured", "recap", [
        {"op": "template", "template": "lv-recap", "fields": {},
         "say": " ".join(recap_beats)}],
        takeaway="DOCTYPE sets the browser mode; elements and nesting organize visible page content.",
        template_id="lv-recap", template_data={
            "title": "What you learned",
            "html": "".join(f"<p>{escape(line)}</p>" for line in recap_lines),
            "exh": "L002 | Page structure, elements, and nesting",
            "say": "\n".join(recap_beats),
        })

    next_lines = [
        "You have built the structure for one complete page. We can now build on that same project.",
        "In Lesson 3, Links, File Paths, Images and Navigation, we will connect pages and help visitors move between them.",
        "We will also locate image files from different folders and check the result in the browser.",
        "Keep your L002 page ready; next time, we will add the links and images that turn it into a small site.",
    ]
    add("Next lesson: links, file paths, images, and navigation", "recap", [
        {"op": "board", "heading": "Next: connect pages and add images",
         "values": next_lines,
         "say": " ".join(next_lines)}],
        takeaway="Next, connect pages and locate images with correct file paths.")

    # Preserve the manuscript's four learner outcomes and keep the deliverable distinct.
    # Abbreviations stay out of the title/objectives and are explained in the
    # first scene where their on-screen code is explicitly taught.
    opening_pack = dict(pack)
    opening_pack["title"] = "Page structure, elements, and nesting"
    opening_pack["learning_outcomes"] = [
        "Explain in plain words what the document declaration tells the browser.",
        "Organize page information and visible content in the right places.",
        "Connect the declaration and page elements in the project.",
        "Find and fix one misplaced heading using evidence and a one-change check.",
    ]
    plan = ScenePlan("L002 \u00b7 Page structure, elements, and nesting", scenes, length="long")
    from .lesson_with_intro import manuscript_opening
    plan = manuscript_opening(plan, opening_pack)
    if plan.scenes and plan.scenes[0].kind == "title":
        opening_steps = plan.scenes[0].visual.get("desktop_steps", [])
        plan.scenes[0].narration = " ".join(
            str(step.get("say") or "").strip() for step in opening_steps
            if str(step.get("say") or "").strip()
        )
    # The authored plan above uses semantic operations so editors can review
    # each teaching action. Compile them before the plan reaches the preview or
    # capture UI; the renderer only understands visible window/card steps.
    from .lesson_action_compiler import compile_authored_operations
    for scene in plan.scenes:
        visual = scene.visual or {}
        operations = visual.get("desktop_steps") or []
        if operations and any(isinstance(step, dict) and "op" in step for step in operations):
            visual["desktop_steps"] = compile_authored_operations(scene, operations)
            visual["desktop_steps_authoritative"] = True
            visual["operation_actions_compiled"] = True
            scene.visual = visual
    return plan
