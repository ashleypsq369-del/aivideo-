"""CodeLaunch CSS workshop examples and the observable browser results."""
from .models import Scene


def css_scenes():
    examples = [
        ("selectors", "Which paragraph turns teal?", "p { color: navy; }\n.urgent { color: teal; }",
         "Ordinary paragraph → navy", "Urgent paragraph → teal",
         "Selectors tell the browser which elements a rule can style. The letter p selects every paragraph. The dot in dot urgent selects elements with an urgent class. Our first paragraph has no such class, so it matches only the paragraph rule. The second matches both. Watch its colour change to teal. The class rule wins this particular conflict because it has higher specificity. That is the browser's way of comparing how narrowly these selectors identify the target."),
        ("properties and values", "Read the rule from left to right", ".urgent { color: teal; }",
         "color → what to change", "teal → which colour to use",
         "Properties and values work in pairs. Color is the property, meaning which feature to change. Teal is the value, meaning what colour to use. The colon joins the two. The semicolon ends this declaration so another can follow. For example, keep the selector and replace teal with purple. The same urgent paragraph changes colour, and the ordinary paragraph remains navy. Changing the selector would instead change which elements receive the rule."),
        ("inheritance", "Follow the colour into a child", "main { color: navy; }\n.urgent { color: teal; }",
         "Paragraph uses navy from main", "Urgent paragraph has its own teal",
         "Inheritance means some values can pass from a parent element to its children. Here main supplies a text colour. An ordinary paragraph inside it can inherit navy without a paragraph rule of its own. Now give the urgent paragraph its own text colour. It uses teal even though its parent is still navy. Inspect the paragraph in a browser to see the colour it ended up with. Spacing outside a box, such as margin, does not normally pass down this way."),
        ("cascade", "Find the winning declaration", "p { color: navy; }\n.urgent { color: teal; }\np { color: purple; }",
         "p → purple for ordinary text", ".urgent → teal still wins",
         "The cascade resolves competing declarations. Imagine three instructions on one page. First check which instructions match the element. The ordinary paragraph matches both paragraph rules, so the later purple one wins when the other factors tie. The urgent paragraph also matches the class rule. Here the more specific class selector wins even though it appears earlier. In DevTools, select that paragraph and find color under Styles. The crossed-out declaration matched, but it lost the conflict. Computed shows the final value."),
        ("spacing and typography", "Build the stylesheet in layers", '<link rel="stylesheet" href="style.css">\nmain { max-width: 44rem; margin: auto; }\np { line-height: 1.6; }\nnav a { margin-right: 1rem; }',
         "Before → full-width text and tight links", "After → readable column and spaced navigation",
         "For spacing and typography, put these rules in style dot CSS and link that file from the HTML document head. Start by resizing the browser. Max width limits the length of a line on wide screens, and auto side margins centre the column when there is room. Next, line height gives wrapped text more vertical space. The last rule moves navigation links apart without changing paragraph spacing because it selects links inside nav. Keep those changes separate while testing. When something looks wrong, you can identify which rule controls it."),
        ("selectors", "Prove the browser loaded your stylesheet",
         '<head>\n  <link rel="stylesheet" href="style.css">\n</head>\n<p class="urgent">Registration closes Friday.</p>',
         "Missing stylesheet → default appearance", "Loaded stylesheet → urgent text turns teal",
         "Save index dot HTML and style dot CSS in the same folder. Reload index dot HTML in the browser. Start with a visible test: the urgent paragraph should become teal. If both paragraphs keep their default colour, open DevTools Network and reload with the panel open. Look for style dot CSS among the requests. If it is missing or failed, compare the file name with the address in the link tag. A successful request tells you the browser has the stylesheet. Then inspect the urgent paragraph to see which of the selectors actually matched."),
        ("spacing and typography", "Check the layout at two widths",
         'main { max-width: 44rem; margin: auto; }\np { font-size: 1rem; line-height: 1.6; }\nnav a { display: inline-block; margin-right: 1rem; }',
         "Wide window → centred reading column", "Narrow window → column shrinks, links can wrap",
         "Drag the browser wider. The outer window grows, but the reading column stops at its maximum width. Now make the window narrow enough for the paragraph to wrap. Read two adjacent lines and notice the spacing. If the text touches the edges, try adding padding to main and inspect which box gets that space. Look at the nav links separately. Inline block lets each short link move as a unit when there is too little space. These checks connect the stylesheet to what a visitor actually sees at different widths."),
        ("cascade", "Use Computed to explain the result",
         'p { color: navy; }\n.urgent { color: teal; }\n/* Try changing only navy to purple. */',
         "Ordinary text → inspect and record its colour", "Urgent text → inspect and identify the winner",
         "Try the same comparison with your own two messages. Keep one paragraph ordinary and add the urgent class to the other. Change the paragraph rule to purple and predict the two colours before reloading. Inspect the ordinary paragraph first. Under Computed, expand color and follow the winning rule. Then select the urgent paragraph and repeat the inspection. Explain the difference using the rules both elements match. Finally verify the column width, paragraph spacing and link spacing. That gives you evidence for each part of the independent task, including why one style remained unchanged."),
    ]
    scenes = []
    for concept,title,code,before,after,spoken in examples:
        kind = {"properties and values":"mapping", "inheritance":"sequence",
                "cascade":"comparison"}.get(concept,"before_after")
        scenes.append(Scene("teaching",title,narration=spoken,teaching_role="explain",source_excerpt=concept,
                            visual={"type":kind,"labels":[before,after],"teaching_code":code,
                                    "css_preview":concept,
                                    "panels":[code,after],"explains_concepts":[concept]}))
    return scenes
