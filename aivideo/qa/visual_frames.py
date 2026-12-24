"""Sample every scene in the exported video for blank or fading visuals."""

from __future__ import annotations

import subprocess

import numpy as np

from ..video import _ffmpeg


_SUMMARY_FRACTIONS = (.06, .18, .30, .42, .56, .68, .82, .95)


def _metrics(frame: np.ndarray) -> dict[str, float]:
    """Measure the central teaching canvas, excluding captions and bars."""
    height, width = frame.shape
    canvas = frame[int(height * .04):int(height * .84),
                   int(width * .07):int(width * .93)].astype(np.float32)
    horizontal = np.abs(np.diff(canvas, axis=1))
    vertical = np.abs(np.diff(canvas, axis=0))
    edge_share = float((horizontal > 12).mean() + (vertical > 12).mean()) / 2
    return {
        "mean_luma": round(float(canvas.mean()), 2),
        "contrast": round(float(canvas.std()), 2),
        "edge_share": round(edge_share, 5),
    }


def check_scene_frames(path, timeline):
    """Inspect start-to-end samples for every scene, including simple cards.

    The video is decoded once at low resolution. Each timeline scene gets eight
    samples across its full duration, so late fades and blank holds are visible
    to QA even when the layout has only one or two visual layers.
    """
    scenes = [entry for entry in timeline
              if isinstance(entry, dict) and entry.get("start") is not None
              and entry.get("duration") is not None]
    if not scenes:
        return []

    width, height, fps = 128, 72, 2
    try:
        process = subprocess.run(
            [_ffmpeg(), "-v", "error", "-nostdin", "-i", str(path),
             "-map", "0:v:0", "-vf", f"fps={fps},scale={width}:{height},format=gray",
             "-an", "-f", "rawvideo", "-threads", "1", "pipe:1"],
            capture_output=True, check=True, timeout=900,
        )
    except subprocess.SubprocessError as error:
        raise RuntimeError("FFmpeg could not sample the exported video.") from error

    pixels = np.frombuffer(process.stdout, dtype=np.uint8)
    frame_size = width * height
    if not pixels.size or pixels.size % frame_size:
        raise ValueError("FFmpeg returned incomplete visual QA frames.")
    frames = pixels.reshape(-1, height, width)

    results = []
    for scene in scenes:
        start = max(0.0, float(scene["start"]))
        duration = max(0.0, float(scene["duration"]))
        if duration <= 0:
            continue
        first = min(len(frames) - 1, max(0, int(start * fps)))
        last = min(len(frames) - 1, max(first, int((start + duration) * fps)))
        scene_samples = frames[first:last + 1]
        metrics = [_metrics(sample) for sample in scene_samples]
        blank_flags = [metric["contrast"] < 3.0
                       or (metric["mean_luma"] < 28 and metric["edge_share"] < .002)
                       for metric in metrics]
        blank_runs = []
        run_length = 0
        for blank in blank_flags:
            run_length = run_length + 1 if blank else 0
            blank_runs.append(run_length)
        longest_blank = max(blank_runs, default=0)

        # Inspect every decoded half-second frame. Keep only evenly spaced
        # samples in the report so long lessons do not create huge QA files.
        edge_scores = [metric["edge_share"] for metric in metrics]
        luma_scores = [metric["mean_luma"] for metric in metrics]
        peak_edge = max(edge_scores, default=0.0)
        quiet_limit = max(.003, peak_edge * .24)
        peak_index = int(np.argmax(edge_scores)) if edge_scores else 0
        quiet_flags = [index >= peak_index and score < quiet_limit and luma_scores[index] < 80
                       for index, score in enumerate(edge_scores)]
        quiet_runs = []
        run_length = 0
        for quiet in quiet_flags:
            run_length = run_length + 1 if quiet else 0
            quiet_runs.append(run_length)
        late_content_drop = peak_edge >= .015 and max(quiet_runs, default=0) >= 3

        summary_indices = [min(len(scene_samples) - 1,
                               max(0, int((len(scene_samples) - 1) * fraction)))
                           for fraction in _SUMMARY_FRACTIONS]
        samples = scene_samples[summary_indices]
        sample_metrics = [metrics[index] for index in summary_indices]
        changed = [float(np.mean(np.abs(scene_samples[i].astype(np.int16)
                                       - scene_samples[0].astype(np.int16)) >= 10))
                   for i in range(1, len(scene_samples))]
        expected_motion = bool(scene.get("animation_expected", False))
        longest_blank_seconds = round(longest_blank / fps, 2)
        results.append({
            "scene": scene.get("scene"),
            "title": scene.get("title", ""),
            "sample_times": [round((first + index) / fps, 2) for index in summary_indices],
            "sample_metrics": sample_metrics,
            "frames_analyzed": len(scene_samples),
            "analysis_interval_seconds": 1 / fps,
            "blank_samples": int(sum(blank_flags)),
            "longest_blank_run_seconds": longest_blank_seconds,
            "late_content_drop": bool(late_content_drop),
            "changed_pixel_share": round(max(changed, default=0.0), 4),
            "expects_motion": expected_motion,
            "pass": longest_blank_seconds < 1.5 and not late_content_drop,
        })
    return results


# Keep the former entry point available for existing integrations.
check_layered_frames = check_scene_frames
