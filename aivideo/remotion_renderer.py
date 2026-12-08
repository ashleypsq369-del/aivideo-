"""Remotion-based video renderer for aivideo scenes."""
import subprocess
import json
import os
from pathlib import Path
from .remotion_bridge import build_remotion_input

REMOTION_DIR = Path(__file__).parent.parent / "remotion-renderer"

def render_scene_remotion(scene, audio_path: str, output_path: str, style: str = "auto") -> float:
    """Render a single scene using Remotion.
    
    Args:
        scene: Scene object with visual, narration, etc.
        audio_path: Path to audio WAV file
        output_path: Path to output MP4
        style: Visual style (unused for now)
        
    Returns:
        Duration in seconds
    """
    from .remotion_bridge import scene_to_remotion_props
    
    # Convert scene to Remotion format
    scene_dict = scene.to_dict() if hasattr(scene, 'to_dict') else scene.__dict__
    scene_data = scene_to_remotion_props(scene_dict)
    
    # Create props JSON for this scene
    props_data = {
        'fps': 30,
        'width': 1280,
        'height': 720,
        'durationInFrames': scene_data['durationInFrames'],
        'scenes': [{
            'id': 'scene_00',
            **scene_data
        }]
    }
    
    # Write props to temp file
    props_file = REMOTION_DIR / "public" / f"scene_{os.path.basename(output_path)}.json"
    props_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(props_file, 'w', encoding='utf-8') as f:
        json.dump(props_data, f)
    
    # Render with Remotion
    temp_video = output_path + ".temp.mp4"
    
    try:
        # Run Remotion render - Use full path to npx on Windows
        npx_cmd = r"C:\Program Files\nodejs\npx.cmd"
        cmd = [
            npx_cmd, "remotion", "render",
            "LessonVideo",
            temp_video,
            f"--props={props_file}"
        ]
        
        result = subprocess.run(
            cmd,
            cwd=str(REMOTION_DIR),
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            print(f"Remotion render error: {result.stderr}")
            raise RuntimeError(f"Remotion render failed: {result.stderr}")
        
        # Add audio track with FFmpeg
        subprocess.run([
            "ffmpeg", "-y",
            "-i", temp_video,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            output_path
        ], check=True, capture_output=True)
        
        # Clean up
        if os.path.exists(temp_video):
            os.remove(temp_video)
        os.remove(props_file)
        
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Remotion render timed out after 300s")
    except FileNotFoundError as e:
        raise RuntimeError(f"Remotion or FFmpeg not found. Install with: npm install -g remotion") from e
    
    # Return duration from audio
    from .video import audio_seconds
    return audio_seconds(audio_path)

def render_full_lesson_remotion(scene_plan_path: str, audio_dir: str, output_path: str) -> float:
    """Render a complete lesson using Remotion.
    
    Args:
        scene_plan_path: Path to scene_plan.json
        audio_dir: Directory containing audio WAV files (a_00.wav, a_01.wav, ...)
        output_path: Path to final lesson MP4
        
    Returns:
        Total duration in seconds
    """
    # Generate Remotion props from scene plan
    props_file = REMOTION_DIR / "public" / "lesson.json"
    props_data = build_remotion_input(scene_plan_path, str(props_file))
    
    # Render video (without audio) - USE MAX CONCURRENCY
    temp_video = output_path + ".temp.mp4"
    
    # Detect CPU cores for parallel rendering
    import multiprocessing
    max_concurrency = max(2, multiprocessing.cpu_count() - 2)  # Leave 2 cores free
    
    # Use full path to npx on Windows
    npx_cmd = r"C:\Program Files\nodejs\npx.cmd"
    
    cmd = [
        npx_cmd, "remotion", "render",
        "LessonVideo",
        temp_video,
        f"--props={props_file}",
        f"--concurrency={max_concurrency}"  # PARALLEL RENDERING
    ]
    
    print(f"Rendering {len(props_data['scenes'])} scenes with Remotion (concurrency={max_concurrency})...")
    
    result = subprocess.run(
        cmd,
        cwd=str(REMOTION_DIR),
        capture_output=True,
        text=True,
        timeout=1800  # 30 minutes max
    )
    
    if result.returncode != 0:
        print(f"Remotion error: {result.stderr}")
        raise RuntimeError(f"Remotion render failed")
    
    # Concatenate all audio files
    audio_files = sorted(Path(audio_dir).glob("a_*.wav"))
    concat_audio = str(Path(audio_dir) / "concat.wav")
    
    # Create concat filter for FFmpeg
    with open(Path(audio_dir) / "concat.txt", 'w') as f:
        for audio_file in audio_files:
            f.write(f"file '{audio_file.absolute()}'\n")
    
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(Path(audio_dir) / "concat.txt"),
        "-c:a", "pcm_s16le",
        concat_audio
    ], check=True, capture_output=True)
    
    # Merge video + audio
    subprocess.run([
        "ffmpeg", "-y",
        "-i", temp_video,
        "-i", concat_audio,
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path
    ], check=True, capture_output=True)
    
    # Clean up
    os.remove(temp_video)
    os.remove(concat_audio)
    os.remove(Path(audio_dir) / "concat.txt")
    
    from .video import audio_seconds
    return audio_seconds(output_path)
