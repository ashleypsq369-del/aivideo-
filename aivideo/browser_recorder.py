"""
Browser video recording using Playwright
Records the HTML template animation and combines with audio
"""

import os
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright


# One renderer is used for every generated video.  The former root
# ``lesson_studio.html`` has a parse error in its runtime and therefore never
# defines ``setL``; allowing a fallback to open it produces a late Playwright
# failure instead of a useful frame.  Keep this guard here too because this
# module is still used by the optional studio-renderer fallback.
_ACTIVE_TEMPLATE = Path(__file__).parent / 'design_stage_v18.html'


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
            ``lesson_studio.html`` value is redirected to the active v18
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
            viewport={'width': 1280, 'height': 720},
            record_video_dir=str(temp_dir),
            record_video_size={'width': 1280, 'height': 720}
        )
        
        page = context.new_page()
        
        # Load template
        template = _capture_template(template_path)
        page.goto(f'file:///{template}')
        page.wait_for_load_state('networkidle')
        page.wait_for_function("typeof window.setL === 'function'")
        
        # Inject lesson data
        page.evaluate('(lesson) => { window.L = lesson; window.setL(lesson); }', lesson_data)
        
        # Start playing the scene
        page.evaluate(f'play({scene_index})')
        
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
    
    # Combine with audio using ffmpeg
    _combine_video_audio(str(recorded_video), audio_path, output_path, duration)
    
    # Cleanup
    recorded_video.unlink()
    
    return duration


def _combine_video_audio(video_path: str, audio_path: str, output_path: str, duration: float):
    """Combine video and audio tracks"""
    from . import video as vid
    
    # Use ffmpeg to combine
    cmd = [
        vid._ffmpeg(),
        '-i', video_path,          # Video input
        '-i', audio_path,          # Audio input
        '-c:v', 'libx264',         # Video codec
        '-preset', 'fast',
        '-crf', '23',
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
        page = browser.new_page(viewport={'width': 1280, 'height': 720})
        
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
