"""Narrated, frame-addressable Chromium demonstration for the L002 portfolio."""
import json
from pathlib import Path

from .models import Scene
from .motion_video import render_motion_clip, SIZE, FPS
from contextlib import contextmanager
from .responsive_lesson import _browser
from .captions import phrase_cues, get_word_timestamps, script_word_timings
from bisect import bisect_right
from .video import audio_seconds


def _capture_beat_windows(schedule, action_beats):
    """Combine consecutive action spans that render on the same packed card."""
    windows = {}
    for index, cue in enumerate(schedule or []):
        beat = action_beats[index] if index < len(action_beats or []) else index
        start = float(cue.get("start", 0.0))
        stop = float(cue.get("stop", start))
        if beat in windows:
            first, last = windows[beat]
            windows[beat] = (min(first, start), max(last, stop))
        else:
            windows[beat] = (start, stop)
    return windows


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
            ("Change the first div to an h1 heading. My Portfolio now has the role of the page heading.",intro.replace("<div>My Portfolio</div>",header),"h1")]),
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
            ("Change that div to an h2 heading. About now identifies a subsection below the page heading.",fixed,"h2")]),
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
            {"op":"open", "say":"Open index.html in the project folder."},
            {"op":"type", "text":source, "say":"Enter the page source. The head holds the tab title. The body holds the heading and the About section. The unsaved marker shows the editor and disk still differ."},
            {"op":"save", "say":"Press Control S to save. The unsaved marker disappears because the file on disk now matches the editor."},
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
                    # Keep the frame lossless; render_motion_clip now feeds
                    # PNG frames to ffmpeg so text and SVG edges stay sharp.
                    return page.screenshot(type="png")
            yield Capture()
        finally:
            browser.close()


def _resolve_scene_steps(scene):
    """Re-check cached scene steps before rendering.

    Lesson plans often compile manuscript operations into `desktop_steps`
    before the renderer runs. Those cached steps used to bypass
    `desktop_lesson.desktop_steps()`, which is where subject-specific visual
    routing upgrades a generic card into a matching registered design.
    Explicit HTML workshops keep their own authored runtime.
    """
    visual = getattr(scene, "visual", None)
    if visual is None:
        scene.visual = visual = {}
    existing = visual.get("desktop_steps")
    def clean(steps):
        from .technical_terms import sanitize_command_term_artifacts
        sanitize_command_term_artifacts(scene)
        return visual.get("desktop_steps", steps)

    if visual.get("_preview_steps_authoritative"):
        return clean(existing)
    if visual.get("html_workshop"):
        return clean(existing)
    from .desktop_lesson import desktop_steps
    resolved = desktop_steps(scene)
    if resolved:
        visual["desktop_steps"] = resolved
        return clean(resolved)
    return clean(existing)


def render_portfolio(scene, audio, output, words, reduced_motion=False, *, pause=0.0):
    if getattr(scene, "visual", None) is None:
        scene.visual = {}
    steps = _resolve_scene_steps(scene)
    actions = scene.visual.get("actions", [])
    duration = audio_seconds(audio)
    script = scene.narration or scene.title
    words = script_word_timings(script, words or [])
    if not steps and not (scene.visual.get("html_workshop") and actions):
        raise ValueError(f"No Studio actions available for {scene.title}")
    if steps:
        from .action_clock import ActionClock, action_schedule
        from .desktop_stage import pack_capture, pack_lesson

        caption_words = words or get_word_timestamps(audio, script)
        schedule, timing = action_schedule(steps, caption_words, duration)
        scene.visual["action_timeline"] = schedule
        scene.visual["motion_timing"] = timing if words else "estimated"
        clock = ActionClock(schedule, caption_words, reduced_motion)
        packed = pack_lesson(scene, steps, with_intro=True)
        action_beats = packed.get("_capture_action_beats", [])
        beat_windows = _capture_beat_windows(schedule, action_beats)

        def sample(seconds):
            state = clock.sample(seconds)
            action_index = state[0]
            if action_beats and 0 <= action_index < len(action_beats):
                beat_index = action_beats[action_index]
                start, stop = beat_windows.get(beat_index, (seconds, seconds))
                first_action_beat = min(action_beats)
                state = [beat_index,
                         min(max(0, round((seconds - start) * 1000)),
                             max(1, round((stop - start) * 1000))),
                         state[2], max(1, round((stop - start) * 1000)),
                         seconds >= 0.5 or beat_index > first_action_beat]
            return state

        with pack_capture(scene, steps, [item["word"] for item in caption_words]) as page:
            return render_motion_clip(page, audio, output, sample, fps=FPS, pause=pause)
    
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
                                      lambda seconds: [0, 1.0, caption_at(seconds)], fps=FPS)

    cues = phrase_cues([a[0] for a in actions], words, duration)
    split = duration * (cues[1] if len(cues)==2 else len(actions[0][0].split())/len(scene.narration.split()))
    scene.visual["motion_timing"] = "speech" if len(cues)==2 else "estimated"
    def sample(seconds):
        index = int(seconds >= split)
        elapsed = seconds - (split if index else 0)
        return [index, 1 if reduced_motion else min(1, round(elapsed / .65, 2)), caption_at(seconds)]
    with workshop_page() as page:
        page.evaluate("setup("+json.dumps(scene.title)+","+json.dumps(actions)+")")
        return render_motion_clip(page,audio,output,sample,fps=FPS)


def render_portfolio_batch(scene_data: list, outdir: str, reduced_motion: bool = False,
                           *, on_scene_start=None, on_scene_complete=None) -> list:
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
    from .motion_video import render_motion_clip, FPS

    # Apply the same subject visual routing as the single-scene renderer.
    # Batch jobs previously trusted already-compiled card steps and skipped
    # the design selector for every scene in the batch.
    for item in scene_data:
        _resolve_scene_steps(item["scene"])

    if any(item["scene"].visual.get("desktop_steps") is None for item in scene_data):
        results = []
        for index, item in enumerate(scene_data):
            if on_scene_start:
                on_scene_start(index)
            duration = render_portfolio(item["scene"], item["wav"], item["clip"],
                                        item.get("words"), reduced_motion)
            results.append((index, duration))
            if on_scene_complete:
                on_scene_complete(index, duration)
        return results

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
            action_beats = lesson.get("_capture_action_beats", [])
            clock = p["clock"]
            beat_windows = _capture_beat_windows(clock.schedule, action_beats)

            # Build a temporary page-wrapper that talks to the shared capture
            # and plays beats [beat_offset .. beat_offset+n_beats)
            dur    = _video.audio_seconds(p["wav"])

            def make_sampler(offset, clock_ref, action_beat_map, packed_windows):
                def sample(seconds):
                    state = clock_ref.sample(seconds)
                    # The action clock is indexed by authored actions, while
                    # packed capture cards may group several actions together.
                    # Keep one running card active for all actions routed to it.
                    action_index = state[0]
                    local_beat = (action_beat_map[action_index]
                                  if 0 <= action_index < len(action_beat_map)
                                  else action_index)
                    start, stop = packed_windows.get(local_beat, (seconds, seconds))
                    span = max(1, round((stop - start) * 1000))
                    elapsed = min(span, max(0, round((seconds - start) * 1000)))
                    first_action_beat = min(action_beat_map) if action_beat_map else 0
                    return [local_beat + offset, elapsed, state[2], span,
                            seconds >= 0.5 or local_beat > first_action_beat]
                return sample

            sampler = make_sampler(beat_offset, clock, action_beats, beat_windows)

            # Render this clip
            if on_scene_start:
                on_scene_start(idx)
            duration = render_motion_clip(capture, p["wav"], p["clip"], sampler, fps=FPS)
            results.append((idx, duration))
            if on_scene_complete:
                on_scene_complete(idx, duration)
            beat_offset += n_beats

    return results
