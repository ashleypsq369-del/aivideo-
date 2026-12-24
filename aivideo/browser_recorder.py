"""
Browser video recording using Playwright
Records the HTML template animation and combines with audio
"""

import os
import json
import shutil
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright


# One renderer is used for every generated video.  v28 is the complete
# 198-design Studio runtime and exposes the playback API used by capture.
_ACTIVE_TEMPLATE = Path(__file__).parent / 'design_stage_v28.html'
_LIBRARY_EDIT_DIR = Path(__file__).resolve().parents[1] / 'visual_library' / 'custom_designs' / 'edits'


def _apply_library_edits_before_load(page, source: Path) -> None:
    """Load saved editor exports into the isolated browser profile for capture."""
    name = source.name.casefold()
    if 'scene_visuals_v118' in name or 'scene_visuals_v68' in name:
        path = _LIBRARY_EDIT_DIR / 'v68_scene_edits.json'
        key = 'sceneEditsV1'
        value_key = None
    elif 'general_scenes_subject_v26' in name:
        path = _LIBRARY_EDIT_DIR / 'general_subject_v26_edits.json'
        key = 'generalScenesV26'
        value_key = 'generalScenesV26E'
    elif 'general_scenes_basic_v26' in name:
        path = _LIBRARY_EDIT_DIR / 'general_basic_v26_edits.json'
        key = 'generalScenesV26'
        value_key = 'generalScenesV26E'
    else:
        return
    try:
        payload = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return
    encoded = json.dumps(json.dumps(payload, ensure_ascii=False))
    if value_key:
        edits = json.dumps(json.dumps(payload.get('edits') or {}, ensure_ascii=False))
        added = json.dumps(json.dumps(payload.get('added') or [], ensure_ascii=False))
        script = (
            f"try{{localStorage.setItem({json.dumps(key)},{added});"
            f"localStorage.setItem({json.dumps(value_key)},{edits})}}catch(e){{}}"
        )
    else:
        script = f"try{{localStorage.setItem({json.dumps(key)},{encoded})}}catch(e){{}}"
    page.add_init_script(script)

# Keep native/source captures at the same delivery size as the high-quality
# v28 motion renderer. The source players are authored on a 1280x720 design
# surface, so the capture page scales that surface up; recording at 1280x720
# permanently throws away detail before the final MP4 is encoded.
CAPTURE_WIDTH = 1920
CAPTURE_HEIGHT = 1080
CAPTURE_VIEWPORT = {'width': CAPTURE_WIDTH, 'height': CAPTURE_HEIGHT}
CAPTURE_VIDEO_SIZE = {'width': CAPTURE_WIDTH, 'height': CAPTURE_HEIGHT}


def _caption_entries(narration: str, duration: float,
                     word_timings: list[dict] | None = None) -> list[dict]:
    """Build visible caption words with audio-relative timing.

    Native source players expose a scene label, but they do not know the
    generated narration timeline. Keep the source design intact and drive a
    v28-style caption strip from the actual TTS word timings instead.
    """
    entries = []
    for item in word_timings or []:
        if not isinstance(item, dict):
            continue
        word = str(item.get('word') or '').strip()
        try:
            start = max(0.0, float(item.get('start', 0.0)))
            end = max(start + 0.08, float(item.get('end', start + 0.08)))
        except (TypeError, ValueError):
            continue
        if word:
            entries.append({'word': word, 'start': start,
                            'end': min(max(start + 0.08, end), max(0.1, float(duration)))})
    if entries:
        # If pronunciation expansion prevented the caller from restoring
        # punctuation, map written sentence ends back to the nearest timed
        # visible word. This keeps every scene caption to one sentence.
        import re
        if not any(re.search(r"[.!?][\"')\]]*$", str(item["word"])) for item in entries):
            source_words = str(narration or "").split()
            if source_words:
                boundaries = [index for index, word in enumerate(source_words)
                              if re.search(r"[.!?][\"')\]]*$", word)]
                for position in boundaries:
                    target = min(len(entries) - 1, max(0,
                        round((position + 1) * len(entries) / len(source_words)) - 1))
                    entries[target]["break_after"] = True
        return entries

    words = str(narration or '').split()
    if not words:
        return []
    span = max(0.1, float(duration)) / len(words)
    return [
        {'word': word, 'start': round(index * span, 3),
         'end': round(min(max(0.1, float(duration)), (index + 1) * span), 3)}
        for index, word in enumerate(words)
    ]


def _trim_recorded_video(video_path: str, output_path: str, skip: float,
                         duration: float) -> str:
    """Trim Playwright's hidden page warm-up before muxing audio."""
    from . import video as vid

    skip = max(0.0, float(skip))
    if skip < 0.035:
        shutil.copy2(video_path, output_path)
        return output_path
    cmd = [
        vid._ffmpeg(), '-y', '-loglevel', 'error',
        '-ss', f'{skip:.3f}', '-i', video_path,
        '-t', f'{max(0.25, float(duration) + 0.20):.3f}',
        '-an', '-c:v', 'libvpx-vp9', '-crf', '18', '-b:v', '0',
        '-pix_fmt', 'yuv420p', output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f'ffmpeg warm-up trim failed: {result.stderr}')
    return output_path


def _capture_template(template_path: str | None = None) -> Path:
    """Return the one supported capture runtime.

    ``template_path`` is retained for API compatibility, but it cannot select
    an alternate HTML file.  This prevents an old preview or legacy Studio
    page from silently re-entering production through a caller that still
    passes the historical argument.
    """
    active = _ACTIVE_TEMPLATE.resolve()
    if template_path and Path(template_path).resolve() != active:
        # Deliberately ignore the requested legacy/preview path.
        return active
    return active


def record_scene_video(lesson_data: dict, scene_index: int, audio_path: str, 
                      output_path: str, duration: float, template_path: str) -> float:
    """
    Record a single scene as video
    
    Args:
        lesson_data: Full lesson JSON
        scene_index: Which scene to play (0-indexed)
        audio_path: Path to audio WAV file
        output_path: Where to save MP4
        duration: Expected duration in seconds
        template_path: Optional template path.  The legacy
            ``lesson_studio.html`` value is redirected to the active v28
            renderer.
        
    Returns:
        Actual duration
    """
    
    temp_dir = Path(output_path).parent / 'temp_frames'
    temp_dir.mkdir(exist_ok=True)
    
    with sync_playwright() as p:
        # Launch with video recording context
        browser = p.chromium.launch(headless=True)
        
        context = browser.new_context(
            viewport=CAPTURE_VIEWPORT,
            record_video_dir=str(temp_dir),
            record_video_size=CAPTURE_VIDEO_SIZE
        )
        
        recording_started_at = time.monotonic()
        page = context.new_page()
        page.add_init_script(
            "document.documentElement.style.visibility='hidden';"
        )
        
        # Load template
        template = _capture_template(template_path)
        page.goto(f'file:///{template}')
        page.wait_for_load_state('networkidle')
        page.wait_for_function("typeof window.setL === 'function'")
        page.evaluate("""() => {
            ['#task', '#tbar'].forEach(selector => {
                document.querySelectorAll(selector).forEach(element => element.style.display = 'none');
            });
            const scene = document.querySelector('#sc');
            if (scene) scene.style.inset = '0';
        }""")
        
        # Inject the lesson and start only after the runtime has a scene.
        # The page is hidden during this setup so its default scene cannot
        # flash into the recording.
        page.evaluate(
            """({lesson, index}) => {
                window.L = lesson;
                window.setL(lesson);
                window.play(index);
                document.documentElement.style.visibility = 'visible';
                document.body.dataset.captureReady = 'true';
            }""",
            {'lesson': lesson_data, 'index': scene_index},
        )
        warmup_seconds = max(0.0, time.monotonic() - recording_started_at - 0.03)
        
        # Wait for duration + buffer
        page.wait_for_timeout(int((duration + 1) * 1000))
        
        # Close to save video
        page.close()
        context.close()
        browser.close()
    
    # Find the recorded video
    video_files = list(temp_dir.glob('*.webm'))
    if not video_files:
        raise RuntimeError('No video recorded by Playwright')
    
    recorded_video = video_files[0]
    trimmed_video = temp_dir / 'trimmed.webm'
    _trim_recorded_video(str(recorded_video), str(trimmed_video),
                         warmup_seconds, duration)
    
    # Combine with audio using ffmpeg
    _combine_video_audio(str(trimmed_video), audio_path, output_path, duration)
    
    # Cleanup
    recorded_video.unlink()
    if trimmed_video.exists():
        trimmed_video.unlink()
    
    return duration


def record_authored_scene_video(html_path: str, audio_path: str,
                                output_path: str, duration: float) -> float:
    """Capture a generated self-contained HTML/SVG scene.

    The authoring compiler emits window.engine with load, play, pause and run.
    This recorder accepts only the compiler's local file path, so an authored
    scene cannot silently fetch a remote page.
    """
    source = Path(html_path).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Authored scene not found: {source}")
    temp_dir = Path(output_path).parent / "authoring_temp_frames"
    temp_dir.mkdir(exist_ok=True)
    recorded_video = None
    trimmed_video = None
    warmup_seconds = 0.0
    browser = context = page = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport=CAPTURE_VIEWPORT,
                record_video_dir=str(temp_dir),
                record_video_size=CAPTURE_VIDEO_SIZE,
            )
            recording_started_at = time.monotonic()
            page = context.new_page()
            _apply_library_edits_before_load(page, source)
            page.add_init_script("window.__AIVIDEO_CAPTURE__ = true;")
            page.add_init_script(
                "document.documentElement.style.visibility='hidden';"
            )
            page.goto(source.as_uri(), wait_until="load")
            page.wait_for_function(
                "window.engine && typeof window.engine.play === 'function'",
                timeout=15000,
            )
            page.evaluate("""() => {
                ['#task', '#tbar'].forEach(selector => {
                    document.querySelectorAll(selector).forEach(element => element.style.display = 'none');
                });
                const scene = document.querySelector('#sc');
                if (scene) scene.style.inset = '0';
            }""")
            page.evaluate(
                """({duration}) => {
                    const say = document.querySelector('#scene-narration');
                    if (say) say.textContent = say.textContent || '';
                    if (window.engine.load) window.engine.load();
                    window.engine.play(duration);
                    document.documentElement.style.visibility = 'visible';
                    document.body.dataset.captureReady = 'true';
                }""",
                {"duration": float(duration)},
            )
            warmup_seconds = max(0.0, time.monotonic() - recording_started_at - 0.03)
            page.wait_for_timeout(max(250, int((float(duration) + 0.35) * 1000)))
            page.close()
            context.close()
            browser.close()
            page = context = browser = None
        videos = sorted(temp_dir.glob("*.webm"), key=lambda item: item.stat().st_mtime)
        if not videos:
            raise RuntimeError(f"No video recorded from authored scene: {source}")
        recorded_video = videos[-1]
        trimmed_video = temp_dir / "trimmed.webm"
        _trim_recorded_video(str(recorded_video), str(trimmed_video),
                             warmup_seconds, duration)
        _combine_video_audio(str(trimmed_video), audio_path, output_path, duration)
        return float(duration)
    finally:
        for resource in (page, context, browser):
            try:
                if resource is not None:
                    resource.close()
            except Exception:
                pass
        if recorded_video and recorded_video.exists():
            recorded_video.unlink()
        if trimmed_video and trimmed_video.exists():
            trimmed_video.unlink()
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


def record_source_scene_video(source_path: str, source_scene_id: str,
                              narration: str, audio_path: str,
                              output_path: str, duration: float,
                              operations: list[dict] | None = None,
                              word_timings: list[dict] | None = None,
                              data_override: dict | None = None) -> float:
    """Capture one explicitly-authorised scene from a supplied HTML player.

    The active v118 custom player exposes ``engine.load(id)``/``engine.play()``
    while the v26 general players expose ``engine.load(index)``. The adapter resolves the general
    player's DATA record by stable scene ID, then replaces only the visible
    narration label; the source player's authored DOM and animations remain
    intact.
    """
    source = Path(source_path).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Source design player not found: {source}")
    temp_dir = Path(output_path).parent / "source_temp_frames"
    temp_dir.mkdir(exist_ok=True)
    recorded_video = None
    trimmed_video = None
    warmup_seconds = 0.0
    browser = context = page = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport=CAPTURE_VIEWPORT,
                record_video_dir=str(temp_dir),
                record_video_size=CAPTURE_VIDEO_SIZE,
            )
            recording_started_at = time.monotonic()
            page = context.new_page()
            page.add_init_script(
                "document.documentElement.style.visibility='hidden';"
            )
            page.goto(source.as_uri(), wait_until="load")
            page.wait_for_function("window.engine && typeof window.engine.load === 'function'",
                                   timeout=15000)
            # The supplied players are complete libraries and include a
            # catalog heading, filters, and editor controls around the actual
            # v28-style screen. Native capture uses the screen/window surface
            # as the video canvas; the authored caption remains the player's
            # ``#say`` label when the page has room for it. This also repairs
            # known mojibake in exported window-control glyphs without
            # changing the source file on disk.
            page.evaluate("""() => {
                const wrap = document.querySelector('body > .wrap');
                const fit = document.querySelector('#fit');
                const cap = document.querySelector('.cap');
                const screen = document.querySelector('#screen');
                if (!wrap || !fit || !screen) return;
                // Supplied custom desktop mockups include an operating-system
                // taskbar as part of the source screenshot. It shrinks the
                // teachable browser/editor/terminal content in the video, so
                // remove only that decorative chrome from the capture frame.
                const taskbar = document.querySelector('#tbar');
                if (taskbar) taskbar.style.setProperty('display', 'none', 'important');
                const layout = () => {
                    const capHeight = Math.min(240, Math.max(210, Math.round(innerHeight * .21)));
                    const screenHeight = Math.max(1, innerHeight - capHeight);
                    const screenWidth = Math.min(innerWidth, Math.floor(screenHeight * 16 / 9));
                    document.body.style.margin = '0';
                    document.body.style.overflow = 'hidden';
                    document.body.style.background = '#0b1420';
                    wrap.style.width = screenWidth + 'px';
                    wrap.style.maxWidth = 'none';
                    wrap.style.height = innerHeight + 'px';
                    wrap.style.margin = '0 auto';
                    wrap.style.padding = '0';
                    wrap.style.display = 'flex';
                    wrap.style.flexDirection = 'column';
                    wrap.style.alignItems = 'stretch';
                    Array.from(wrap.children).forEach(el => {
                        if (el !== fit && el !== cap) el.style.display = 'none';
                    });
                    fit.style.width = screenWidth + 'px';
                    fit.style.height = screenHeight + 'px';
                    fit.style.maxWidth = 'none';
                    fit.style.margin = '0';
                    fit.style.borderRadius = '0';
                    fit.style.boxShadow = 'none';
                    screen.style.transform = `scale(${screenWidth / 1280})`;
                    if (cap) {
                        cap.style.width = screenWidth + 'px';
                        cap.style.height = capHeight + 'px';
                        cap.style.minHeight = capHeight + 'px';
                        cap.style.maxHeight = capHeight + 'px';
                        cap.style.margin = '0';
                        cap.style.borderRadius = '0';
                        cap.style.padding = '16px 56px 12px';
                        cap.style.overflow = 'visible';
                        cap.style.flex = '0 0 auto';
                        cap.style.background = '#0b1420';
                        cap.style.border = '0';
                        cap.style.borderRadius = '0';
                        cap.style.display = 'flex';
                        cap.style.flexDirection = 'column';
                        cap.style.justifyContent = 'flex-start';
                        cap.style.alignItems = 'center';
                        cap.style.gap = '0';
                        cap.style.textAlign = 'center';
                        const label = cap.querySelector('.n');
                        if (label) {
                            label.style.display = 'none';
                        }
                        const say = cap.querySelector('#say');
                        if (say) {
                            say.style.width = '100%';
                            say.style.maxWidth = '1600px';
                            say.style.fontSize = '30px';
                            say.style.lineHeight = '1.3';
                            say.style.maxHeight = 'none';
                            say.style.overflow = 'visible';
                            say.style.textAlign = 'center';
                        }
                    }
                };
                window.__captureLayout = layout;
                layout();
                ['#tbar', '#task'].forEach(selector => {
                    document.querySelectorAll(selector).forEach(element => element.style.display = 'none');
                });
                const scene = document.querySelector('#sc');
                if (scene) scene.style.inset = '0';
                const fixes = [
                    [String.fromCodePoint(0x00e2,0x20ac,0x201c), '-'],
                    [String.fromCodePoint(0x00e2,0x02dc,0x0080,0x0090), '[]'],
                    [String.fromCodePoint(0x00e2,0x0153,0x2022), 'x'],
                    [String.fromCodePoint(0x00c2,0x00b7), ' - '],
                    [String.fromCodePoint(0x00c3,0x0097), ' x ']
                ];
                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                const nodes = []; let node;
                while (node = walker.nextNode()) nodes.push(node);
                for (const item of nodes) {
                    let value = item.nodeValue || '';
                    for (const pair of fixes) value = value.split(pair[0]).join(pair[1]);
                    if (value !== item.nodeValue) item.nodeValue = value;
                }
            }""")
            page.evaluate("""({id, narration, duration, operations, dataOverride, captionEntries}) => {
                const target = value => {
                    if (!value) return null;
                    if (String(value).startsWith('#')) return document.querySelector(String(value));
                    return document.getElementById(String(value)) || document.querySelector(String(value));
                };
                const run = list => (Array.isArray(list) ? list : []).every(op => {
                    const el = target(op && op.target);
                    if (!el || !op) return false;
                    if (op.op === 'show') { el.hidden = false; el.style.opacity = '1'; }
                    else if (op.op === 'hide') { el.hidden = true; }
                    else if (op.op === 'highlight') {
                        el.style.outline = op.value === false ? '' : '3px solid #f7c873';
                        el.style.outlineOffset = op.value === false ? '' : '4px';
                    } else if (op.op === 'set_text') { el.textContent = String(op.value ?? ''); }
                    else if (op.op === 'set_style') {
                        const allowed = ['color','backgroundColor','borderColor','transform','opacity'];
                        for (const key of allowed) if (op.style && key in op.style) el.style[key] = String(op.style[key]);
                    } else if (op.op === 'set_attr') {
                        const allowed = ['aria-label','title','data-state'];
                        if (!allowed.includes(String(op.name))) return false;
                        el.setAttribute(String(op.name), String(op.value ?? ''));
                    } else return false;
                    return true;
                });
                const startCaption = () => {
                    const say = document.querySelector('#say');
                    const entries = Array.isArray(captionEntries) ? captionEntries : [];
                    if (!say || !entries.length) {
                        if (say) say.textContent = narration || '';
                        return;
                    }
                    if (window.__captureCaptionFrame) {
                        cancelAnimationFrame(window.__captureCaptionFrame);
                    }
                    const started = performance.now();
                    let lastKey = '';
                    const paint = () => {
                        const elapsed = (performance.now() - started) / 1000;
                        let current = 0;
                        for (let index = 0; index < entries.length; index++) {
                            if (elapsed >= Number(entries[index].start || 0)) current = index;
                            else break;
                        }
                        let first = 0;
                        let last = entries.length - 1;
                        for (let index = 0; index < entries.length; index++) {
                            if (entries[index].break_after || /[.!?][\"')\]]*$/.test(String(entries[index].word || ''))) {
                                if (index < current) first = index + 1;
                                else { last = index; break; }
                            }
                        }
                        const key = `${first}:${last}:${current}`;
                        if (key !== lastKey) {
                            say.replaceChildren();
                            entries.slice(first, last + 1).forEach((entry, offset) => {
                                const span = document.createElement('span');
                                span.className = first + offset === current ? 'w now' : 'w';
                                span.style.display = 'inline-block';
                                span.style.marginRight = '7px';
                                span.style.opacity = '1';
                                span.style.color = first + offset === current ? '#f2b84b' : '#eef3f8';
                                span.style.fontWeight = first + offset === current ? '800' : '600';
                                span.textContent = String(entry.word || '') + ' ';
                                say.appendChild(span);
                            });
                            lastKey = key;
                        }
                        window.__captureCaptionFrame = requestAnimationFrame(paint);
                    };
                    paint();
                };
                const setNarration = () => {
                    const say = document.querySelector('#say');
                    if (say) say.textContent = narration || '';
                    const voice = document.querySelector('#vo');
                    if (voice) voice.checked = false;
                    const auto = document.querySelector('#auto');
                    if (auto) auto.checked = false;
                };
                if (typeof SC !== 'undefined' && window.engine.scenes) {
                    const known = window.engine.scenes().some(item => item.id === id);
                    if (!known) throw new Error('v118 source scene not found: ' + id);
                    window.engine.load(id);
                    window.engine.play();
                    setNarration();
                } else if (typeof DATA !== 'undefined') {
                    const row = DATA.find(item => item.id === id);
                    if (!row) throw new Error('general source scene not found: ' + id);
                    // General players are content-driven templates. Bind the
                    // engine's source-grounded narration before load(), so
                    // their notes, objective rows, reveal count, and timing
                    // all reflect the actual generated lesson script.
                    const overrides = dataOverride && typeof dataOverride === 'object'
                        ? dataOverride : {};
                    if (typeof overrides.say === 'string') row.say = overrides.say;
                    V = [row];
                    window.engine.load(0);
                    const play = document.querySelector('#pp');
                    if (play) play.click();
                    setNarration();
                } else {
                    throw new Error('Unsupported source player contract');
                }
                // Override the authored duration after load() has selected the
                // scene but before its first animation frame. This makes each
                // authored reveal span the actual narration audio duration.
                try {
                    D = Math.max(1000, Number(duration) * 1000);
                    el = 0;
                    t0 = performance.now();
                } catch (_) {}
                if (window.__captureLayout) window.__captureLayout();
                startCaption();
                document.documentElement.style.visibility = 'visible';
                document.body.dataset.captureReady = 'true';
                if (operations && operations.length) operations.forEach(item => {
                    const ops = item.operations || [item];
                    setTimeout(() => run(ops), Math.max(0, Number(item.at || 0) * 1000));
                });
            }""", {"id": source_scene_id, "narration": narration,
                    "duration": float(duration), "operations": operations or [],
                    "dataOverride": data_override or {},
                    "captionEntries": _caption_entries(narration, duration, word_timings)})
            warmup_seconds = max(0.0, time.monotonic() - recording_started_at - 0.03)
            page.wait_for_timeout(max(250, int((float(duration) + 0.35) * 1000)))
            page.close()
            context.close()
            browser.close()
            page = context = browser = None
        videos = sorted(temp_dir.glob('*.webm'), key=lambda item: item.stat().st_mtime)
        if not videos:
            raise RuntimeError(f"No video recorded from source design player: {source}")
        recorded_video = videos[-1]
        trimmed_video = temp_dir / 'trimmed.webm'
        _trim_recorded_video(str(recorded_video), str(trimmed_video),
                             warmup_seconds, duration)
        _combine_video_audio(str(trimmed_video), audio_path, output_path, duration)
        return float(duration)
    finally:
        for resource in (page, context, browser):
            try:
                if resource is not None:
                    resource.close()
            except Exception:
                pass
        if recorded_video and recorded_video.exists():
            recorded_video.unlink()
        if trimmed_video and trimmed_video.exists():
            trimmed_video.unlink()
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


def _combine_video_audio(video_path: str, audio_path: str, output_path: str, duration: float):
    """Combine video and audio tracks"""
    from . import video as vid
    
    # Use ffmpeg to combine
    cmd = [
        vid._ffmpeg(),
        '-i', video_path,          # Video input
        '-i', audio_path,          # Audio input
        '-c:v', 'libx264',         # Video codec
        '-preset', 'medium',
        '-crf', '18',
        '-pix_fmt', 'yuv420p',
        '-c:a', 'aac',             # Audio codec
        '-b:a', '128k',
        '-shortest',               # Match shortest input
        '-y',                      # Overwrite output
        output_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f'ffmpeg failed: {result.stderr}')


def capture_screenshot_sequence(lesson_data: dict, scene_index: int, 
                               output_dir: str, fps: int = 30) -> list:
    """
    Alternative: Capture screenshots at intervals
    Returns list of frame paths
    """
    
    frames = []
    output = Path(output_dir)
    output.mkdir(exist_ok=True)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport=CAPTURE_VIEWPORT)
        
        template = _capture_template()
        page.goto(f'file:///{template}')
        page.wait_for_load_state('networkidle')
        page.wait_for_function("typeof window.setL === 'function'")
        
        # Load lesson
        page.evaluate('(lesson) => { window.setL(lesson); }', lesson_data)
        
        # Start scene
        page.evaluate(f'play({scene_index})')
        
        # Capture frames
        scene = lesson_data['scenes'][scene_index]
        duration = sum(step.get('w', 300) for step in scene['s']) / 1000 + 2
        
        frame_count = int(duration * fps)
        interval_ms = int(1000 / fps)
        
        for i in range(frame_count):
            frame_path = output / f'frame_{i:04d}.png'
            page.locator('#fit').screenshot(path=str(frame_path))
            frames.append(str(frame_path))
            page.wait_for_timeout(interval_ms)
        
        browser.close()
    
    return frames


def frames_to_video(frame_paths: list, audio_path: str, output_path: str, fps: int = 30):
    """Convert frame sequence to video with audio"""
    from . import video as vid
    import tempfile
    
    # Create file list for ffmpeg
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        for frame in frame_paths:
            f.write(f"file '{frame}'\n")
        list_file = f.name
    
    try:
        # Generate video from frames
        cmd = [
            vid._ffmpeg(),
            '-f', 'concat',
            '-safe', '0',
            '-i', list_file,
            '-i', audio_path,
            '-c:v', 'libx264',
            '-preset', 'fast',
            '-crf', '23',
            '-pix_fmt', 'yuv420p',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-shortest',
            '-y',
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f'ffmpeg failed: {result.stderr}')
    
    finally:
        Path(list_file).unlink()
