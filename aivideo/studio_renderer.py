"""Render lesson scenes using the active v18 capture runtime.

This compatibility entry point remains for callers that still use the old
studio-renderer API, but it must share the same runtime as desktop capture.
"""

import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright


def render_studio_scene(scene, audio_path: str, output_path: str, 
                       word_timings: list = None, reduced_motion: bool = False) -> float:
    """
    Render a single scene using lesson_studio.html
    
    Args:
        scene: Scene object or dict with visual, narration, etc
        audio_path: Path to narration audio file
        output_path: Where to save the MP4 clip
        word_timings: Word-level timing data
        reduced_motion: If True, disable animations
        
    Returns:
        Duration in seconds
    """
    
    # Convert Scene object to dict if needed
    if hasattr(scene, 'to_dict'):
        scene_dict = scene.to_dict()
    else:
        scene_dict = scene
    
    # Convert scene to lesson_studio format
    studio_scene = _convert_to_studio_format(scene_dict)
    
    # Create minimal lesson with just this scene
    lesson_data = {
        'k': 'RENDER · 1 SCENE',
        'title': scene_dict.get('title', 'Scene'),
        'scenes': [studio_scene]
    }
    
    # Use the same runtime as pack_capture.  The old root template has a
    # JavaScript parse failure and does not export setL.
    template = Path(__file__).parent / 'design_stage_v18.html'
    
    # Get audio duration
    from . import video
    duration = video.audio_seconds(audio_path)
    
    # Use browser recording
    from .browser_recorder import record_scene_video
    
    try:
        actual_duration = record_scene_video(
            lesson_data=lesson_data,
            scene_index=0,
            audio_path=audio_path,
            output_path=output_path,
            duration=duration,
            template_path=str(template)
        )
        return actual_duration
    
    except Exception as e:
        print(f"[studio_renderer] Browser recording failed: {e}")
        print(f"[studio_renderer] Falling back to frame capture...")
        
        # Fallback: screenshot sequence
        from .browser_recorder import capture_screenshot_sequence, frames_to_video
        
        frame_dir = Path(output_path).parent / 'temp_frames'
        frames = capture_screenshot_sequence(lesson_data, 0, str(frame_dir), fps=30)
        frames_to_video(frames, audio_path, output_path, fps=30)
        
        # Cleanup frames
        for frame in frames:
            Path(frame).unlink()
        
        return duration


def _convert_to_studio_format(scene: dict) -> dict:
    """Convert pipeline scene format to lesson_studio format"""
    
    visual = scene.get('visual', {})
    vtype = visual.get('type', '')
    narration = scene.get('narration', '')
    
    # Determine window type and content
    win = 'lb'  # default: lesson board
    steps = []
    
    # Map visual types to studio format
    if 'code' in vtype or scene.get('kind') == 'code':
        win = 'vs'
        code_content = visual.get('code', {})
        steps.append({
            'win': 'vs',
            'code': {
                'f': code_content.get('filename', 'main.py'),
                'l': code_content.get('lines', [])
            },
            'say': narration
        })
    
    elif 'terminal' in vtype or 'command' in vtype:
        win = 'tm'
        commands = visual.get('commands', [])
        steps.append({
            'win': 'tm',
            'tm': 'bash',
            'run': commands,
            'say': narration
        })
    
    elif 'browser' in vtype:
        win = 'br'
        steps.append({
            'win': 'br',
            'br': {
                'u': visual.get('url', 'about:blank'),
                'ti': visual.get('title', 'Preview'),
                'h': visual.get('html', '')
            },
            'say': narration
        })
    
    elif 'diagram' in vtype or 'whiteboard' in vtype:
        win = 'wb'
        diagrams = visual.get('diagrams', [])
        steps.append({
            'win': 'wb',
            'clr': scene.get('title', 'Board'),
            'bd': diagrams,
            'say': narration
        })
    
    else:
        # Default: lesson board with card
        card_type = _map_teaching_role(scene.get('teaching_role', 'teaching'))
        
        # Extract content rows
        rows = []
        content = visual.get('content', '')
        if content:
            rows = content.split('\n')
        elif visual.get('bullets'):
            rows = visual.get('bullets', [])
        elif narration:
            # Fallback: use narration as single row
            rows = [narration[:200]]
        
        steps.append({
            'win': 'lb',
            'card': {
                'k': card_type,
                't': scene.get('title', ''),
                'r': rows
            },
            'say': narration,
            'show': 'all'
        })
    
    return {
        'n': scene.get('title', '')[:50],
        's': steps
    }


def _map_teaching_role(role: str) -> str:
    """Map teaching role to card type"""
    mapping = {
        'hook': 'hook',
        'orientation': 'out',
        'teaching': 'def',
        'example': 'ex',
        'demonstration': 'demo',
        'practice': 'gp',
        'check': 'q',
        'debug': 'dbg',
        'recap': 'rec',
        'summary': 'sum',
        'task': 'task'
    }
    return mapping.get(role.lower(), 'def')
