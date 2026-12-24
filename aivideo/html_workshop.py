"""Worked HTML structure examples for CodeLaunch L002."""
from .models import Scene
import base64
from pathlib import Path


def capture_browser_evidence(plan, outdir):
    from .motion_video import chromium_page
    from .responsive_lesson import _browser

    with chromium_page(_browser()) as page:
        page.call("Emulation.setDeviceMetricsOverride", width=820, height=420,
                  deviceScaleFactor=1, mobile=False)
        frame = page.call("Page.getFrameTree")["frameTree"]["frame"]["id"]
        for scene in plan.scenes:
            if scene.teaching_role not in ("orientation", "worked_example", "misconception", "recap") and scene.title != "Verify the repaired tree":
                continue
            if not scene.visual.get("panels"):
                continue
            source = HTML_DOCUMENT if scene.teaching_role == "recap" else scene.visual["panels"][0]
            if scene.teaching_role == "misconception" or scene.title == "Verify the repaired tree":
                source = "<!DOCTYPE html><main>"+source+"</main>"
            page.call("Page.setDocumentContent", frameId=frame, html=source)
            page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
            if scene.teaching_role == "misconception" or scene.title == "Verify the repaired tree":
                tree = page.evaluate("""(() => {
                    function walk(node, depth) {
                        return ['  '.repeat(depth) + node.localName,
                                ...Array.from(node.children).flatMap(child => walk(child, depth + 1))];
                    }
                    return walk(document.querySelector('main'), 0).join('\\n');
                })()""")
                scene.visual["panels"][1] = tree
            path = Path(outdir).resolve() / f"browser-{scene.teaching_role}-{scene.title.startswith('Verify')}.png"
            png = page.call("Page.captureScreenshot", format="png")["data"]
            path.write_bytes(base64.b64decode(png))
            scene.visual["browser_capture"] = str(path)
            if scene.teaching_role == "misconception":
                repaired = "<!DOCTYPE html><main><section><h2>Projects</h2><p>My first website.</p></section></main>"
                page.call("Page.setDocumentContent",frameId=frame,html=repaired)
                page.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
                repaired_path = path.with_name("browser-repaired.png")
                repaired_path.write_bytes(base64.b64decode(page.call("Page.captureScreenshot",format="png")["data"]))
                scene.visual["browser_repaired"] = str(repaired_path)
                scene.visual["repaired_panels"] = [
                    "<section>\n  <h2>Projects</h2>\n  <p>My first website.</p>\n</section>",
                    "main\n  section\n    h2\n    p",
                ]
                scene.visual["panel_headings"] = [
                    (scene.visual.get("panel_headings") or ["Source HTML"])[0],
                    "Browser and Elements tree"
                ]

HTML_DOCUMENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Portfolio</title>
</head>
<body>
  <header><h1>My portfolio</h1></header>
  <main>
    <section>
      <h2>Projects</h2>
      <p>My first website.</p>
    </section>
  </main>
</body>
</html>
"""


def link_scenes(row):
    examples = [
        ("attributes", "<a href=\"about/index.html\">About</a>", "Visible label: About\nDestination: about/index.html",
         "Attributes are settings written inside an opening tag. Here, href gives the link its destination. About is the label the visitor sees. The source panel shows the attribute and its value; the result panel shows the matching destination."),
        ("anchor links", '<a href="#research">Research</a>\n<section id="research">\n  <h2>Research</h2>\n</section>',
         "Click Research → move to #research\nTarget: id=\"research\"",
         "An anchor link points to a location on the same page. Here, href starts with a hash and names research. The section has the matching id, research. When a visitor clicks Research, the browser moves to that section. If those names do not match, the link cannot find the target."),
        ("href and src", '<a href="../index.html">Home</a>\n<img src="../images/team.jpg"\n     alt="Our design team">',
         "href → follow when clicked\nsrc → load the picture on the page",
         "Compare href and src on the same page. The link waits for the visitor to click before navigating. The image tells the browser where to load its picture as part of displaying the page. Both use addresses, but one is a destination for the reader and the other is a source for the page."),
        ("relative paths", "site/\n  about/index.html   ← start here\n  images/team.jpg",
         "Start in about/\n.. → return to site/\nimages/team.jpg → open file",
         "Think of relative paths as directions from where you are standing. The About page starts inside the about folder. Two dots mean go up one folder, then images names the folder to enter. The analogy stops at folder navigation. The browser resolves the address automatically, so changing which page contains this code changes its starting point."),
        ("alt text", '<img src="../images/team.jpg"\n     alt="Our design team">', "Picture unavailable\nAlternative: Our design team",
         "Alt text is a short text alternative for an image. Imagine the browser cannot load the picture, or a visitor is using a screen reader. The words Our design team convey its purpose in this example. Use a description that helps the reader understand what the picture contributes in this context."),
    ]
    panel_headings = {
        "attributes": ["The opening tag", "Visible label and destination"],
        "anchor links": ["Link and target in the source", "Where the browser moves"],
        "href and src": ["Two address attributes", "Different browser actions"],
        "relative paths": ["Project folders", "Resolve the image path"],
        "alt text": ["Image source and alternative", "If the image is unavailable"],
    }
    return [Scene("teaching",concept,narration=spoken,teaching_role="explain",source_excerpt=concept,
                  visual={"type":"demo","panels":[code,result],"panel_headings":panel_headings[concept],
                          "explains_concepts":[concept],
                          **({"trace_path":True,"beat_phrases":["About page","go up one folder","images names"]}
                             if concept=="relative paths" else {})})
            for concept,code,result,spoken in examples]


def draw_browser_lesson(scene, progress, style):
    from PIL import ImageDraw
    from .composition import composition_surface
    from .teaching_visuals import fitting_label, label

    spec = scene.visual
    frame, ink = composition_surface(spec, style)
    draw = ImageDraw.Draw(frame)
    navigation = spec["type"] == "browser_navigation"
    cues = spec.get("guide_reveal_fractions") or (0,.28,.62)
    step = max(0,sum(progress>=cue for cue in cues)-1)
    fitting_label(draw,scene.title,960,90,1700,ink,68)
    draw.rounded_rectangle((150,248,1770,855),26,fill="#f8faf7")
    draw.rounded_rectangle((150,248,1770,415),26,fill="#233d54")
    if navigation:
        about = step==1
        tab = "About" if about else "Home"
        address = "/about/index.html" if about else "/index.html"
        label(draw,225,487,"Home",47,"#205d66",True)
        label(draw,450,487,"About",47,"#205d66",True)
        if step:
            x = 495 if about else 273
            draw.ellipse((x-14,535,x+14,563),fill="#4f9d87",outline="#20485b",width=3)
        label(draw,225,620,"About our team" if about else "Welcome to the project",76,"#183642",True)
        explanation = "Address bar: shows which page opened"
    else:
        tab = "Portfolio practice" if step else "Portfolio"
        address = "/portfolio/index.html"
        heading = "Selected projects" if step>=2 else "Projects"
        label(draw,225,498,heading,77,"#183642",True)
        label(draw,225,640,"My first website.",51,"#305665")
        explanation = "<title> changes the tab. <h2> changes the page heading."
    label(draw,217,268,tab,38,"#a7e9db",True)
    draw.rounded_rectangle((213,329,1706,389),17,fill="#e3eeef")
    label(draw,244,340,address,34,"#173846")
    fitting_label(draw,explanation,960,930,1650,ink,42)
    return frame


def html_scenes(row):
    def demo(title, code, result, narration, role="explain", headings=("Source HTML","What to observe")):
        return Scene("teaching",title,narration=narration,teaching_role=role,
                     source_excerpt=row["concepts"][0],
                     visual={"type":"demo","panels":[code,result],"panel_headings":headings})

    return [
        demo("A page without a heading", "<div>My portfolio</div>\n<div>Projects</div>",
             "My portfolio\nProjects\n\nNo heading elements",
             "HTML is the text that describes the parts of a web page. A browser reads that text and draws the page. These two lines look like titles, but both are marked as generic boxes. A heading gives a page or section its name. We will mark these titles as headings and see how the browser organises them.", "orientation"),
        demo("DOCTYPE and the document tree", "<!DOCTYPE html>\n<html lang=\"en\">\n  <head>…</head>\n  <body>…</body>\n</html>",
             "DOCTYPE → standards mode\nhtml/head/body\nhtml\n  head\n  body",
             "Read the first line before looking at the tree. The DOCTYPE declaration asks the browser to use standards mode, its normal rules for laying out modern pages. Now find html. It is the root, the element that contains the document's other elements. Follow the first branch to head, which holds information such as the tab title. Follow the second branch to body, which holds the visible page content. Placing one element inside another is called nesting."),
        demo("Read the tree like a folder tree",
             "Portfolio folder\n  Notes folder\n    draft.txt\n  Images folder",
             "html\n  head\n    title\n  body",
             "If you have used folders, compare these two trees. The portfolio folder is like html. Notes and Images share that folder as their parent, just as head and body share html. The file inside Notes is one level deeper, like title inside head. Indentation helps you read both trees. Here the comparison ends. In HTML it is the placement of tags that establishes the relationship, so adding spaces by itself will never move title into body."),
        demo("Elements and tags", '<p class="intro">My first site.</p>', "Opening tag → <p class=\"intro\">\nText → My first site.\nClosing tag → </p>",
             "Elements and tags describe different things. The opening tag starts the paragraph. Its class attribute supplies extra information on that opening tag. The text is the paragraph's content. The slash in the closing tag marks where the paragraph ends. The whole paragraph is the element. When a second element belongs inside it, close that inner element before closing the outer one."),
        demo("Build the portfolio document", HTML_DOCUMENT, "Tab title: Portfolio\n\nMy portfolio\nProjects\nMy first website.",
             "Open the supplied HTML file in a browser. The title in head appears in the tab. In the page itself, header introduces the portfolio with its top level heading. Main contains the main content. Its section groups the Projects heading with the paragraph that explains it. This semantic hierarchy gives a reader structure to navigate and lets assistive technology recognise the page's main landmark.", "worked_example",
             ("Complete document","Browser output to verify")),
        demo("Same words, different structure",
             "<div>Projects</div>\n\n<h2>Projects</h2>",
             "div → generic grouping\nh2 → level-two heading",
             "Imagine you want to jump directly to Projects without reading the whole page. The generic div supplies the text, but a heading navigation tool has no heading to find there. The h two element makes Projects a level two heading. On our portfolio page the main title is level one, and Projects introduces one part of that page. These levels describe how the ideas fit together. Styling can change the size of either line without changing its meaning."),
        demo("Predict the new paragraph location", "<section>\n  <h2>Projects</h2>\n  <p>My first website.</p>\n  <!-- Add a paragraph here -->\n</section>",
             "section\n  h2\n  p\n  p",
             "Pause the video now. Add a second paragraph before the closing section tag and predict where it will appear in the Elements tree. Save and reload. The new paragraph appears after the first one, at the same indent. They are siblings because their parent is the same Projects section.", "guided_practice"),
        demo("Inspect a heading outside its section", "<section>\n  <p>My first website.</p>\n</section>\n<h2>Projects</h2>",
             "Elements tree before the fix\nmain\n  section\n    p\n  h2  ← outside section",
             "The heading is visible, but its parent is wrong. Open browser DevTools and select Elements. Expand main and section. Projects sits beside section instead of inside it. The closing section tag ended the group before the heading. Move the heading above the paragraph between the section tags. Save, reload, and expand section again. Both the paragraph and its heading should now sit under the same parent.", "misconception"),
        demo("Verify the repaired tree", "<section>\n  <h2>Projects</h2>\n  <p>My first website.</p>\n</section>",
             "Elements tree after the fix\nmain\n  section\n    h2  ← inside section\n    p",
             "Compare the repaired tree with the previous one. The heading now shares the paragraph's indentation. Both are children of section. In the rendered page, Projects is above its description. Inspect both views. The browser shows their reading order, and the Elements tree shows which group contains them."),
        demo("Build and inspect your own page",
             "Use a header, main, sections, headings and paragraphs.",
             "Find the tab title.\nInspect one heading's parent.\nExplain why it belongs there.",
             "Create a fresh HTML page with a header, a main area and sections with headings and paragraphs. Inspect the parent of one heading and explain why that section contains it. Then answer this transfer question. If you add a Notes section, where should its heading and paragraphs sit in the tree?", "recap",
             ("Independent task","How to check it")),
    ]
