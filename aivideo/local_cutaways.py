"""Optional text-to-video cutaways from an installed local CogVideoX model."""
from pathlib import Path
import threading

_LOCK = threading.Lock()


def export_cutaway(model_dir, prompt, seed, output):
    model = Path(model_dir).expanduser().resolve()
    if not (model / "model_index.json").is_file():
        raise ValueError("AIVIDEO_LOCAL_VIDEO_MODEL must point to a local CogVideoX model directory.")
    try:
        import torch
        from diffusers import CogVideoXPipeline
        from diffusers.utils import export_to_video
    except ImportError as error:
        raise RuntimeError("Local video generation requires torch and diffusers with CogVideoX support.") from error
    if not torch.cuda.is_available():
        raise RuntimeError("The local CogVideoX cutaway renderer requires CUDA.")
    with _LOCK:
        pipeline = CogVideoXPipeline.from_pretrained(
            str(model), local_files_only=True, use_safetensors=True, torch_dtype=torch.float16,
        )
        pipeline.enable_model_cpu_offload()
        pipeline.vae.enable_tiling()
        frames = pipeline(
            prompt="A short illustrative teaching cutaway, clean slow motion, no text or lettering. " + prompt,
            num_frames=49, num_inference_steps=30,
            generator=torch.Generator(device="cuda").manual_seed(seed),
        ).frames[0]
        export_to_video(frames, str(output), fps=12)
