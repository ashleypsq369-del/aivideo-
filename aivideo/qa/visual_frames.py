"""Check sampled frames from the actual exported video."""
import subprocess

import numpy as np

from ..video import _ffmpeg


def check_layered_frames(path, timeline):
    scenes = [entry for entry in timeline if len(entry.get("visual_layers", [])) >= 3]
    if not scenes:
        return []

    width, height, fps = 128, 72, 2
    try:
        process = subprocess.run(
            [_ffmpeg(), "-v", "error", "-nostdin", "-i", str(path), "-map", "0:v:0",
             "-vf", f"fps={fps},scale={width}:{height},format=gray", "-an",
             "-f", "rawvideo", "-threads", "1", "pipe:1"],
            capture_output=True, check=True, timeout=120,
        )
    except subprocess.SubprocessError as error:
        raise RuntimeError("FFmpeg could not sample the exported video.") from error
    pixels = np.frombuffer(process.stdout,dtype=np.uint8)
    frame_size = width * height
    if not pixels.size or pixels.size % frame_size:
        raise ValueError("FFmpeg returned incomplete visual QA frames.")
    frames = pixels.reshape(-1,frame_size)
    results = []
    for scene in scenes:
        start = scene["start"]
        duration = scene["duration"]
        indices = [min(len(frames)-1, int((start+duration*fraction)*fps))
                   for fraction in (.15,.4,.65,.85)]
        samples = frames[indices].astype(np.int16)
        blank_samples = sum(float(np.std(sample)) < 3 for sample in samples)
        widest_change = max(float(np.mean(np.abs(samples[i]-samples[0]) >= 10))
                            for i in range(1,len(samples)))
        expects_motion = scene.get("render_mode") == "animated"
        results.append({"scene":scene["scene"],"title":scene["title"],
                        "sample_times":[index/fps for index in indices],
                        "blank_samples":int(blank_samples),"changed_pixel_share":round(widest_change,4),
                        "expects_motion":expects_motion,
                        "pass":not blank_samples and (not expects_motion or widest_change>=.001)})
    return results
