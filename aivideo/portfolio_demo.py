"""Narrated, frame-addressable Chromium demonstration for the L002 portfolio."""
import json
from pathlib import Path

from .models import Scene
from .motion_video import render_motion_clip, SIZE
from contextlib import contextmanager
from .responsive_lesson import _browser
from .captions import phrase_cues, get_word_timestamps, script_word_timings
from bisect import bisect_right
from .video import audio_seconds

# Each action pairs the exact source state with the explanation heard during it.
def portfolio_scenes(pack, source=None):
    source = source or pack["teaching_script"]["part_c_demo"]["code"]
    intro = "<div>My Portfolio</div>\n<div>About</div>"
    header = "<header><h1>My Portfolio</h1></header>"
    para = "<p>My first website.</p>"
    section = "<section>\n  <h2>About</h2>\n  "+para+"\n</section>"
    fixed = header+"\n<main>\n"+section+"\n</main>"
    wrong = fixed.replace("<h2>About</h2>", "").replace("</section>", "</section>\n<h2>About</h2>")
    lessons = [
        ("Give the page a heading","orientation",[
            ("Open index.html. These two lines display words, but neither one identifies a heading.",intro,"div"),
            ("Change the first div to h one. My Portfolio now has the role of the page heading.",intro.replace("<div>My Portfolio</div>",header),"h1")]),
        ("Start a standards-mode document","explain",[
            ("Read the declaration above the root element. The browser uses it to select standards mode.","<!DOCTYPE html>\n<html lang=\"en\">\n</html>","html"),
            ("Add the head and body inside html. Their common parent appears in the document tree.","<!DOCTYPE html>\n<html lang=\"en\">\n<head></head>\n<body></body>\n</html>","body")]),
        ("Separate the tab from the page","explain",[
            ("Set the title inside head. My Portfolio appears in the tab while the page is empty.","<head><title>My Portfolio</title></head>\n<body></body>","title"),
            ("Add a heading inside body. Now the page has visible content as well as a tab title.","<head><title>My Portfolio</title></head>\n<body>"+header+"</body>","h1")]),
        ("Read a paragraph element","explain",[
            ("The opening p tag and its closing tag enclose the words My first website. Together they form one paragraph element.",para,"p"),
            ("Change only the words between the tags. The paragraph stays in the tree while its text changes.",para.replace("My first website.","My second project."),"p")]),
        ("Build the portfolio","worked_example",[
            ("Start with the page heading. A header identifies the introduction.",header,"header"),
            ("Open the completed source. Inside main, the About section groups a heading with its paragraph.",source,"section")]),
        ("Give About a heading level","explain",[
            ("A generic div displays About. Inspect its element name in the tree.",fixed.replace("<h2>About</h2>","<div>About</div>"),"div"),
            ("Change that div to h two. About now identifies a subsection below the page heading.",fixed,"h2")]),
        ("Predict the next paragraph","guided_practice",[
            ("Pause here. Where will a second paragraph appear if you insert it before the closing section tag?",fixed,"section"),
            ("Insert the paragraph and reload. Both paragraphs now share the same parent.",fixed.replace("</section>","  <p>My next project.</p>\n</section>"),"p:last-of-type")]),
        ("Find the misplaced heading","misconception",[
            ("About is visible, but it follows the paragraph. Select its heading in the document tree.",wrong,"h2"),
            ("Trace its parent. The closing section tag came too early, so main owns this heading.",wrong,"main")]),
        ("Repair and verify the tree","worked_example",[
            ("Move the heading inside section, above the paragraph. Watch the page order change.",fixed,"h2"),
            ("Inspect section. The heading and paragraph are now siblings beneath it.",fixed,"section")]),
        ("Build a Notes section","recap",[
            ("In your own copy, add a Notes section inside main. Predict where its heading will appear before you reload.",fixed,"main"),
            ("Compare your result. Notes has its own heading and paragraph. Verify their parent before calling the page complete.",fixed.replace("</main>","<section><h2>Notes</h2><p>Next steps.</p></section>\n</main>"),"section:last-of-type")])]
    scenes = [Scene("teaching",title,narration=" ".join(a[0] for a in actions),teaching_role=role,
                  source_refs=["L002 portfolio demonstration"],visual={"type":"demo","html_workshop":True,
                  "panels":[actions[-1][1],title],"actions":actions})
            for title,role,actions in lessons]

    import re
    title = re.search(r"<title>(.*?)</title>", source, re.I | re.S)
    if title:
        old = title.group(1)
        replacement = "Portfolio projects"
        steps = [
            {"op":"open", "say":"Open index dot HTML in the project folder."},
            {"op":"type", "text":source, "say":"Enter the page source. The head holds the tab title. The body holds the heading and the About section. The dot marks an unsaved edit."},
            {"op":"save", "say":"Press Control S. The dot disappears because the file on disk now matches the editor."},
            {"op":"reload", "say":f"Open the saved page. The tab reads {old}. The file address identifies a local file."},
            {"op":"edit", "old":title.group(), "text":f"<title>{replacement}</title>", "say":"Back in the editor, change only the title to Portfolio projects."},
            {"op":"predict", "say":"Look at the browser before saving. Which title do you expect? The browser still shows the previous version."},
            {"op":"save", "say":"Return to the editor and save the change."},
            {"op":"reload", "say":"Reload. The tab now reads Portfolio projects. The page heading stays the same because the body did not change."},
        ]
        demo = scenes[4]
        demo.title = "Edit, save, and reload index.html"
        demo.visual["desktop_steps"] = steps
        demo.narration = " ".join(step["say"] for step in steps)
    return scenes


@contextmanager
def workshop_page():
    """Drive the authored DOM workshop through Chromium's automation pipe."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=str(_browser()))
        try:
            page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]})
            page.route("http**/*", lambda route: route.abort())
            page.set_content(Path(__file__).with_name("portfolio_demo.html").read_text(encoding="utf-8"))
            class Capture:
                evaluate = staticmethod(page.evaluate)
                def frame(self, state):
                    page.evaluate("state => drawFrame(state)", state)
                    return page.screenshot(type="jpeg", quality=88)
            yield Capture()
        finally:
            browser.close()


def render_portfolio(scene, audio, output, words, reduced_motion=False, *, pause=0.0):
    actions = scene.visual.get("actions", [])
    duration = audio_seconds(audio)
    script = scene.narration or scene.title
    words = script_word_timings(script, words or [])
    steps = scene.visual.get("desktop_steps")
    if not steps and not (scene.visual.get("html_workshop") and actions):
        from .desktop_lesson import desktop_steps
        steps = desktop_steps(scene)
        if not steps:
            raise ValueError(f"No Studio actions available for {scene.title}")
        scene.visual["desktop_steps"] = steps
    if steps:
        from .action_clock import ActionClock, action_schedule
        from .desktop_stage import pack_capture

        caption_words = words or get_word_timestamps(audio, script)
        schedule, timing = action_schedule(steps, caption_words, duration)
        scene.visual["action_timeline"] = schedule
        scene.visual["motion_timing"] = timing if words else "estimated"
        clock = ActionClock(schedule, caption_words, reduced_motion)
        with pack_capture(scene, steps, [item["word"] for item in caption_words]) as page:
            return render_motion_clip(page, audio, output, clock.sample, fps=30, pause=pause)
    
    caption_words = words or get_word_timestamps(audio, script)
    starts = [word["start"] for word in caption_words]

    def caption_at(seconds):
        index = bisect_right(starts, seconds) - 1
        if index < 0 or seconds >= caption_words[index]["end"]:
            return ""
        start = index // 6 * 6
        return " ".join(word["word"] for word in caption_words[start:start + 6])

    if not actions:
        scene.visual["motion_timing"] = "none"
        with workshop_page() as page:
            page.evaluate("setup("+json.dumps(scene.title)+",[])")
            return render_motion_clip(page, audio, output,
                                      lambda seconds: [0, 1.0, caption_at(seconds)], fps=30)

    cues = phrase_cues([a[0] for a in actions], words, duration)
    split = duration * (cues[1] if len(cues)==2 else len(actions[0][0].split())/len(scene.narration.split()))
    scene.visual["motion_timing"] = "speech" if len(cues)==2 else "estimated"
    def sample(seconds):
        index = int(seconds >= split)
        elapsed = seconds - (split if index else 0)
        return [index, 1 if reduced_motion else min(1, round(elapsed / .65, 2)), caption_at(seconds)]
    with workshop_page() as page:
        page.evaluate("setup("+json.dumps(scene.title)+","+json.dumps(actions)+")")
        return render_motion_clip(page,audio,output,sample,fps=30)


def render_portfolio_batch(scene_data: list, outdir: str, reduced_motion: bool = False) -> list:
    """Render all scenes in ONE Chromium session.

    Args:
        scene_data: list of dicts, each with keys:
            scene, wav, clip, words (caption word list)
        outdir: job output directory

    Returns:
        list of (scene_index, duration) for each rendered clip
    """
    import os
    from . import video as _video
    from .action_clock import ActionClock, action_schedule
    from .captions import get_word_timestamps
    from .desktop_stage import batch_pack_capture
    from .motion_video import render_motion_clip

    if any(item["scene"].visual.get("desktop_steps") is None for item in scene_data):
        return [(index, render_portfolio(item["scene"], item["wav"], item["clip"],
                                         item.get("words"), reduced_motion))
                for index, item in enumerate(scene_data)]

    # The active v18 runtime supports both ordinary Studio actions and DZ
    # scenes, so mixed batches can remain in the fast shared capture process.

    # Prepare per-scene data
    prepared = []
    for item in scene_data:
        scene  = item["scene"]
        wav    = item["wav"]
        script = scene.narration or scene.title
        words = script_word_timings(script, item.get("words") or []) or get_word_timestamps(wav, script)
        steps  = scene.visual.get("desktop_steps") or []
        schedule, timing = action_schedule(steps, words, _video.audio_seconds(wav))
        scene.visual["action_timeline"] = schedule
        scene.visual["motion_timing"]   = timing if words else "estimated"
        clock = ActionClock(schedule, words, reduced_motion)
        prepared.append({
            "scene":   scene,
            "wav":     wav,
            "clip":    item["clip"],
            "words":   words,
            "steps":   steps,
            "clock":   clock,
        })

    # Map: batch beat index → prepared item
    # pack_lesson may produce multiple beats per scene (intro + content beats).
    # We need to know the beat-index range for each scene so we can render
    # the right frames for the right clip.
    # Simplest: render one clip per scene using the per-scene clock.
    # We share ONE Chromium but call render_motion_clip per scene using
    # the shared page (via manual frame requests).

    results = []
    scenes_steps_words = [(p["scene"], p["steps"], p["words"]) for p in prepared]

    with batch_pack_capture(scenes_steps_words) as (capture, batch_lesson):
        beat_offset = 0
        for idx, p in enumerate(prepared):
            # Beats for this scene
            from .desktop_stage import pack_lesson
            lesson = pack_lesson(p["scene"], p["steps"], with_intro=True)
            n_beats = len(lesson.get("scenes", []))

            # Build a temporary page-wrapper that talks to the shared capture
            # and plays beats [beat_offset .. beat_offset+n_beats)
            clock  = p["clock"]
            dur    = _video.audio_seconds(p["wav"])

            def make_sampler(offset, clock_ref):
                def sample(seconds):
                    state = clock_ref.sample(seconds)
                    # state[0] is the local beat index; shift to global
                    return [state[0] + offset] + list(state[1:])
                return sample

            sampler = make_sampler(beat_offset, clock)

            # Render this clip
            duration = render_motion_clip(capture, p["wav"], p["clip"], sampler, fps=30)
            results.append((idx, duration))
            beat_offset += n_beats

    return results
