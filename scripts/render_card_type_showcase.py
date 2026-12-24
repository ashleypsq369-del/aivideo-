"""Render long, narration-shaped lesson-card previews from the v28 engine."""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "aivideo" / "design_stage_v28.html"
OUT = ROOT / "output" / "previews" / "card_type_showcase_2026-12-16"

CARDS = [
    {
        "id": "guided", "label": "Guided practice · warm cream", "kind": "gp",
        "title": "Guided practice: add and check the page title and heading",
        "rows": [
            "1. Open `index.html` in the editor and find the existing document structure.",
            "2. Locate the opening and closing `head` tags near the top of the file.",
            "3. Inside `head`, add `<title>My Portfolio</title>`. This names the browser tab.",
            "4. Locate the `body` tags. Add `<h1>My Portfolio</h1>` inside them; this heading appears on the page.",
            "5. Save the file so the browser can load your latest changes.",
            "6. Reload the browser page. Look at the tab title and the page heading as two separate results.",
            "7. If one is missing, compare the opening and closing tags and check that each element is inside the correct parent.",
            "```HTML\n<head>\n  <title>My Portfolio</title>\n</head>\n<body>\n  <h1>My Portfolio</h1>\n</body>",
        ],
    },
    {
        "id": "definition", "label": "Definition · royal blue", "kind": "def",
        "title": "What is an HTML element?",
        "rows": [
            "An HTML element is a piece of page content, usually made from an opening tag, the content, and a closing tag.",
            "In plain language, the tags mark where a piece of content begins and ends, and identify what kind of content it is.",
            "Example: `<h1>My Portfolio</h1>` uses an opening `h1` tag, the words `My Portfolio`, and a closing `h1` tag.",
            "The browser displays `My Portfolio` as a heading. The tags describe the content; CSS can change how it looks.",
        ],
    },
    {
        "id": "abbreviation", "label": "Abbreviation · royal blue", "kind": "abbr",
        "title": "DOCTYPE",
        "rows": [
            "DOCTYPE stands for Document Type Declaration.",
            "Write the exact declaration `<!DOCTYPE html>` before the opening `<html>` tag.",
            "It tells the browser to use the modern HTML parsing mode called standards mode.",
            "It is a declaration, not an HTML element, so it has no closing tag and does not appear in the page body.",
            "We will look at this line at the top of the file in the editor before adding the page elements below it.",
            "```HTML\n<!DOCTYPE html>\n<html lang=\"en\">",
        ],
    },
    {
        "id": "l002_html_head_body", "label": "L002 definition - html, head and body", "kind": "def",
        "title": "html, head and body",
        "rows": [
            "The `html` element contains the document. `head` stores metadata and resource references; `body` contains the content and interface rendered to the user.",
            "Example: the tab gets its title from `head`; the visible portfolio heading is inside `body`.",
            "```HTML\n<html>\n  <head><title>My Portfolio</title></head>\n  <body><h1>My Portfolio</h1></body>\n</html>",
        ],
    },
    {
        "id": "l002_elements_tags", "label": "L002 definition - elements and tags", "kind": "def",
        "title": "Elements and tags",
        "rows": [
            "An HTML element is the meaningful unit in the document; tags mark its boundaries. Many elements have opening and closing tags; `img` is a void element and does not wrap content.",
            "Example: the paragraph is the whole element, not just its opening tag.",
            "```HTML\n<p class=\"intro\">My first site.</p>",
        ],
    },
    {
        "id": "l002_semantic", "label": "L002 definition - semantic hierarchy", "kind": "def",
        "title": "Semantic hierarchy",
        "rows": [
            "Semantic hierarchy uses headings and structural elements to communicate the organisation and meaning of content, not simply its visual size.",
            "Example: `h1` names the page; `h2` introduces its Projects section. The outline exposes those levels.",
            "```HTML\n<h1>My Portfolio</h1>\n<section>\n  <h2>Projects</h2>\n  <p>Work I have made.</p>\n</section>",
        ],
    },
    {
        "id": "l002_nesting", "label": "L002 definition - nesting", "kind": "def",
        "title": "Nesting",
        "rows": [
            "Nesting describes how elements sit inside other elements. Correct nesting makes the parent and child relationships clear in the document tree.",
            "Example: `h2` and `p` are children of `section`; `section` is inside `main`.",
            "```HTML\n<main>\n  <section>\n    <h2>Projects</h2>\n    <p>My first website.</p>\n  </section>\n</main>",
        ],
    },
    {
        "id": "l003_attributes", "label": "L003 definition - attributes", "kind": "def",
        "title": "Attributes",
        "rows": [
            "Attributes add information to an element, usually in `name=\"value\"` form. Examples include `href`, `src`, `alt`, and `id`.",
            "Here, `href` sets the destination. The link text `About` is what the visitor sees.",
            "```HTML\n<a href=\"about/index.html\">About</a>",
        ],
    },
    {
        "id": "l003_href_src", "label": "L003 definition - href and src", "kind": "def",
        "title": "href and src",
        "rows": [
            "`href` identifies a destination or linked resource; `src` identifies a resource the current document should load or embed. Each path must resolve to a real resource.",
            "Example: clicking Home follows `href`; the browser loads the image named by `src` while displaying the page.",
            "```HTML\n<a href=\"../index.html\">Home</a>\n<img src=\"../images/team.jpg\" alt=\"Our design team\">",
        ],
    },
    {
        "id": "l003_relative_paths", "label": "L003 definition - relative paths", "kind": "def",
        "title": "Relative paths",
        "rows": [
            "A relative path locates a resource from the position of the current file. `..` moves to the parent folder; the following folder and filename complete the address.",
            "Example: from `about/index.html`, go up to the site folder, then open `images/team.jpg`.",
            "```PROJECT\nsite/\n  about/index.html   <- current page\n  images/team.jpg\n\nFrom about/index.html: ../images/team.jpg",
        ],
    },
    {
        "id": "l003_anchor_links", "label": "L003 definition - anchor links", "kind": "def",
        "title": "Anchor links",
        "rows": [
            "An anchor link such as `href=\"#research\"` targets an element whose `id` is `research` on the same page. The fragment and `id` must match.",
            "Example: clicking Research moves to the section carrying the matching `id`.",
            "```HTML\n<a href=\"#research\">Research</a>\n<section id=\"research\">\n  <h2>Research</h2>\n</section>",
        ],
    },
    {
        "id": "l003_alt_text", "label": "L003 definition - alt text", "kind": "def",
        "title": "Alternative text",
        "rows": [
            "Alternative text communicates the purpose or content of a meaningful image when the image cannot be seen. Decorative images normally use an empty `alt` value.",
            "Example: this text identifies the photograph to a visitor who cannot see it.",
            "```HTML\n<img src=\"images/team.jpg\" alt=\"Our design team\">",
        ],
    },
    {
        "id": "debug", "label": "Debugging · long card with code", "kind": "dbg",
        "title": "Debugging: find why the heading stays black",
        "rows": [
            "Observed: The page loads, but its heading stays black.",
            "Expected: The heading should turn green when the stylesheet loads.",
            "Evidence: `index.html` links to `styles.css`, but the project folder contains `style.css`.",
            "Inspect the link in `index.html` and compare its filename with the project file and the CSS rule.",
            "Cause: The `href` filename does not match the actual file, so the browser cannot find that stylesheet.",
            "Fix: Change the link from `styles.css` to `style.css`; keep this to one change so we can tell what fixed it.",
            "Save the file and reload the same page to repeat the check.",
            "Verify: The heading should now turn green. If it does not, inspect the filename, folder path, and browser request again.",
            "```PROJECT EVIDENCE\nindex.html\nstyle.css\n\nstyle.css:\nh1 { color: green; }\n\nBroken link:\n<link rel=\"stylesheet\" href=\"styles.css\">",
        ],
    },
    {
        "id": "explanation", "label": "Explanation · light sky blue", "kind": "ex",
        "title": "Nesting shows which element owns the content",
        "rows": [
            "An element nested inside another element is a child; the outer element is its parent.",
            "In this example, `h2` and `p` belong inside the `section` element.",
            "```HTML\n<section>\n  <h2>Projects</h2>\n  <p>These are projects I have built.</p>\n</section>",
            "The browser displays the heading and paragraph as page content. The Elements panel can show the same parent-child relationship.",
        ],
    },
    {
        "id": "answer_card", "label": "Explanation - royal blue", "kind": "def",
        "title": "Where the page title belongs",
        "rows": [
            "The `<title>` element belongs inside `head`, where it names the browser tab.",
            "An `<h1>` belongs inside `body`; the browser displays it as a heading on the page.",
            "```HTML\n<head><title>My Portfolio</title></head>\n<body><h1>My Portfolio</h1></body>",
        ],
    },
    {
        "id": "worked_example", "label": "Worked example · light sky blue", "kind": "demo",
        "title": "Follow one heading from code to page",
        "rows": [
            "In the editor, the opening tag `<h1>` starts the main heading element.",
            "The words `My Portfolio` are the element's text content.",
            "The closing tag `</h1>` marks where that heading element ends.",
            "```HTML\n<h1>My Portfolio</h1>",
            "In the browser, the words appear as the page heading. The browser does not show the tags as page text.",
        ],
    },
    {
        "id": "summary", "label": "Summary · navy", "kind": "sum",
        "title": "What you learned in this lesson",
        "rows": [
            "A browser can open a saved local file or request a page from a web server.",
            "VS Code Explorer shows the project files; the editor opens and changes them; the terminal runs commands.",
            "`pwd` prints the terminal's current folder path. `ls` lists the visible files and folders there.",
            "The stylesheet link in HTML must match the real CSS filename and path.",
            "After a change, save and reload the page, then check the visible result against what you expected.",
        ],
    },
    {
        "id": "recap", "label": "Recap · navy", "kind": "rec",
        "title": "Bring the lesson together",
        "rows": [
            "We began with how a browser receives a page and where its files come from.",
            "We identified the Explorer, editor, and terminal in the VS Code workspace.",
            "We used `pwd` to check the current folder and `ls` to inspect its contents.",
            "We compared an expected result with the browser output and used the filename evidence to locate a fault.",
            "Use `pwd` to confirm the current folder, and `ls` to list its files.",
        ],
    },
    {
        "id": "next_lesson", "label": "Next lesson · light sky blue", "kind": "hook",
        "title": "Coming up next: HTML page structure",
        "rows": [
            "You now have a project folder and can check which files it contains.",
            "Next, we will build on that project by giving the page a valid HTML structure.",
            "We will place the document declaration, `html`, `head`, and `body` in the right order.",
            "Then we will add elements, use opening and closing tags, and see how nesting changes the page structure.",
            "Bring your project along. We will inspect the exact lines in an editor and compare them with the browser result.",
        ],
    },
    {
        "id": "independent_task", "label": "Independent task · light sky blue", "kind": "task",
        "title": "Your turn: make and check the project",
        "rows": [
            "Create a project folder named `codelaunch-site` and open it in the editor.",
            "Create `index.html`, `style.css`, and `script.js` inside that folder.",
            "In the terminal, run `pwd` and check that the printed path ends in `codelaunch-site`.",
            "Run `ls` and confirm that it lists all three files you created.",
            "If the output differs, check the current folder and spelling before you try the commands again.",
        ],
    },
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # This is a generated preview directory. Remove its previous card images
    # so obsolete partial frames (including retired quiz examples) cannot
    # remain beside the refreshed gallery.
    for stale_image in OUT.glob("*.png"):
        stale_image.unlink()
    page_errors: list[str] = []
    manifest: list[dict] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        page.goto(ENGINE.as_uri(), wait_until="load")
        page.wait_for_function("typeof window.setL === 'function' && typeof window.mk === 'function'")

        long_cards = {"guided", "debug", "summary", "recap", "next_lesson", "independent_task"}
        for card in CARDS:
            page.evaluate("""data => {
                ++run; paused=true;
                if(window.speechSynthesis) speechSynthesis.cancel();
                setL({k:'CARD SHOWCASE',title:'Lesson card preview',scenes:[]});
                const h=window.__showcaseH=mk(run);
                h.sl=async()=>{}; h.say=async()=>{}; h.pr=async()=>{};
                h.card({k:data.kind,t:data.title,r:data.rows,open:!!data.open});
            }""", card)

            # Ordinary cards are captured in their complete final state. Long
            # cards get one view per narrated sentence, with that sentence kept
            # in view until the next beat; no words are typed or replayed.
            sentences = page.evaluate("""async () => {
                await window.__showcaseH.show('all');
                await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
                const rows=[...document.querySelectorAll('#lp .b')];
                rows.forEach(row=>{
                    row.classList.add('on','seen');
                    row.querySelectorAll('.tw').forEach(word=>word.classList.add('in'));
                });
                return [...document.querySelectorAll('#lp .b .sn')]
                    .map((node,index)=>({index,text:node.textContent.trim()}));
            }""")
            frame_names: list[str] = []
            if card["id"] in long_cards and sentences:
                for frame_index, segment in enumerate(sentences, start=1):
                    page.evaluate("""index => {
                        const tx=document.querySelector('#lp .tx');
                        const parts=[...document.querySelectorAll('#lp .b .sn')];
                        parts.forEach((part,i)=>part.classList.toggle('now',i===index));
                        const active=parts[index];
                        if(tx&&active){
                            const top=active.getBoundingClientRect().top-tx.getBoundingClientRect().top;
                            tx.scrollTop=Math.max(0,tx.scrollTop+top-tx.clientHeight*.28);
                        }
                    }""", segment["index"])
                    page.evaluate("""() => new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))""")
                    page.wait_for_timeout(80)
                    name = f"{card['id']}_{frame_index:02d}.png"
                    page.locator("#lp").screenshot(path=str(OUT / name), animations="disabled")
                    frame_names.append(name)
            else:
                page.evaluate("""() => {
                    document.querySelectorAll('#lp .sn.now').forEach(node=>node.classList.remove('now'));
                    const tx=document.querySelector('#lp .tx');if(tx)tx.scrollTop=0;
                }""")
                page.evaluate("""() => new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))""")
                page.wait_for_timeout(80)
                name = f"{card['id']}_final.png"
                page.locator("#lp").screenshot(path=str(OUT / name), animations="disabled")
                frame_names.append(name)
            manifest.append({"id": card["id"], "label": card["label"], "title": card["title"],
                             "frames": frame_names, "rows": card["rows"],
                             "frame_captions": ([f"Narrated line {i} of {len(sentences)}"
                                                  for i in range(1, len(frame_names) + 1)]
                                                 if card["id"] in long_cards else ["Complete card"])})
        browser.close()

    if page_errors:
        raise RuntimeError("Browser errors during preview capture: " + " | ".join(page_errors))

    html_cards = []
    for card in manifest:
        frames = "".join(
            f'<figure><img src="{escape(name)}" alt="{escape(card["label"])} preview, frame {index}">'
            f'<figcaption>{escape(card["frame_captions"][index - 1])}</figcaption></figure>'
            for index, name in enumerate(card["frames"], start=1)
        )
        text = "<details><summary>Read all card text</summary><ol>" + "".join(
            f"<li>{escape(row)}</li>" for row in card["rows"]
        ) + "</ol></details>"
        html_cards.append(
            f'<article><h2>{escape(card["label"])}</h2><h3>{escape(card["title"])}</h3>'
            f'<div class="frames">{frames}</div>{text}</article>'
        )
    gallery = (
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Lesson card showcase</title><style>'
        'body{margin:0;padding:28px;background:#edf2f5;color:#172536;font:16px/1.5 Segoe UI,Arial,sans-serif}'
        'h1{margin:0 0 8px}.note{max-width:1000px;color:#46596b;margin:0 0 24px}'
        'main{display:grid;grid-template-columns:1fr;gap:30px;max-width:1500px;margin:auto}'
        'article{background:#fff;padding:18px;border-radius:14px;border:1px solid #cbd5dc}'
        'h2{font-size:20px;margin:0;color:#264d78}h3{font-size:18px;margin:4px 0 14px}'
        '.frames{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:14px}'
        'figure{margin:0}img{display:block;width:100%;height:auto;border:1px solid #c4d0d8;border-radius:8px}'
        'figcaption{font-size:13px;color:#526474;margin-top:4px}details{margin-top:10px}li{margin:.35em 0}'
        '</style><h1>Lesson card previews</h1>'
        '<p class="note">Each card is shown in its complete final state. Long cards include a sequence of views that keeps each narrated sentence in view before scrolling to the next one; code and project examples stay beside the lesson text. The preview uses explanation cards rather than quiz questions.</p>'
        '<main>' + ''.join(html_cards) + '</main></html>'
    )
    (OUT / "index.html").write_text(gallery, encoding="utf-8")
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rendered {len(manifest)} card types to {OUT / 'index.html'}")
    for item in manifest:
        print(f"{item['id']}: {len(item['rows'])} rows, {len(item['frames'])} frames")


if __name__ == "__main__":
    main()
