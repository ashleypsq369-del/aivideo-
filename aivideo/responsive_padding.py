"""Build a responsive padding demonstration from the rule in the uploaded lesson."""
import re

from .models import Scene, ScenePlan


def responsive_padding_plan(pack):
    demo = pack["teaching_script"]["part_c_demo"]
    css = demo.get("code", "").strip()
    match = re.fullmatch(
        r"\.(?P<class>[\w-]+)\s*\{\s*padding:\s*(?P<base>[\d.]+rem);?\s*\}\s*"
        r"@media\s*\(min-width:\s*(?P<width>\d+)rem\)\s*\{\s*\.(?P=class)\s*"
        r"\{\s*padding:\s*(?P<wide>[\d.]+rem);?\s*\}\s*\}", css)
    if not match:
        return None
    name, base, boundary, wide = match.groups()
    px = int(boundary) * 16
    if not 320 < px < 1024:
        return None
    scenes = []
    def scene(role, title, *steps):
        scenes.append(Scene("teaching", title, teaching_role=role,
            narration=" ".join(s["say"] for s in steps),
            source_refs=[pack["lesson_id"] + " reference demonstration"],
            source_excerpt=css, visual={"type":"demo","desktop_steps":list(steps)}))

    def preview(width, say, rules=css):
        return dict(op="viewport", width=width, css=rules, say=say, file="style.css",
                    markup=f'<main class="{name}"><article><h1>Project notes</h1><p>My latest website project.</p></article></main>')

    def card(title, say, rows):
        return dict(op="board", heading=title, say=say, values=rows)

    scene("hook","Make the portfolio fit a phone",
          preview(320,"Look at the space around the portfolio entry. On a phone, the text needs room to wrap. On a wider screen we can give that same entry more breathing room."))
    scene("explain","Follow the viewport",
          preview(320,"The browser window defines the viewport. Watch its right edge."),
          preview(600,"Drag the edge outward. The text area grows with the window. The space inside the colored border is padding. Its size still comes from the base rule."))
    scene("worked_example","Read the two padding rules",
          dict(op="type", file="style.css", text=css, say=f"The first rule sets padding to {base} on every side. The media query below it checks the viewport width. Once the minimum is met, the later rule changes padding to {wide}."),
          dict(op="save", file="style.css", say="Save the stylesheet. We can now test the exact point where the spacing changes."))
    scene("guided_practice","Predict the boundary",
          preview(px-1,f"At {px-1} pixels the base rule still applies. Predict what will move when the window gains just one pixel."),
          preview(px,f"Now the viewport is {px} pixels. Watch the entry move inward. At the browser default of sixteen pixels per rem, this is exactly {boundary} rem."))
    faulty = css + f"\n.{name} {{ min-width: {px}px; }}"
    scene("misconception","Reproduce sideways overflow",
          preview(320,"Try the phone again. This version has an extra minimum width on the container. Its right border falls outside the viewport. Changing the padding breakpoint would leave the cause in place.", faulty),
          dict(op="type",file="style.css",text=faulty,say="Read the last declaration. It forces the container to stay at least as wide as the breakpoint, even on a narrow phone."))
    scene("worked_example","Repair and retest",
          dict(op="type",file="style.css",text=css,say="Remove the minimum width from the container. Keep the media query. The container and the viewport now have different jobs."),
          preview(320,"Both edges fit on the phone again. The base padding remains visible."),
          preview(px,"Return to the breakpoint. The wider padding still applies. That second check tells us the repair preserved the wide layout."))
    scene("recap","Check your understanding",
          preview(px-1,"Which rule supplies the padding here? Look at the space before answering."),
          preview(px,"Compare the two widths. The base selector matches at both sizes. The media condition becomes true only at the second width, allowing the later declaration to take effect."))
    scene("guided_practice","Apply the check to your own site",
          card("Your responsive site",pack["deliverable"],["Test a phone, a tablet, and a desktop width.","Record where the content needs more space."]),
          preview(320,"Begin with the narrowest width. Check for sideways scrolling. Then widen your own page and record the width where a change improves readability. Explain that decision using the content you observed."))
    return ScenePlan(pack["title"], scenes, length="long")
