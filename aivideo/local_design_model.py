"""Local structured design planning with project-owned llama.cpp or Ollama.

Qwen GGUFs stay on loopback. When a bundled GGUF and llama-server are present,
the engine starts the project-local CPU runtime on demand; Ollama remains an
optional compatibility backend.
"""
from __future__ import annotations

import ipaddress
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.parse import urlparse
from urllib.request import Request, build_opener, ProxyHandler


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = ROOT / "models" / "Qwen3-0.6B-Q4_K_M.gguf"
DEFAULT_SERVER = ROOT / "tools" / "llama.cpp" / "bin" / "llama-server.exe"
_SERVER_PROCESS: subprocess.Popen | None = None


def _runtime() -> str:
    return os.environ.get("AIVIDEO_LOCAL_RUNTIME", "llama.cpp").strip().lower()


def _endpoint() -> str:
    default = "http://127.0.0.1:11435" if _runtime() == "llama.cpp" else "http://127.0.0.1:11434"
    base = os.environ.get("AIVIDEO_LOCAL_MODEL_URL", default).rstrip("/")
    parsed = urlparse(base)
    try:
        local = parsed.hostname == "localhost" or ipaddress.ip_address(parsed.hostname).is_loopback
    except (ValueError, TypeError):
        local = False
    if not local or parsed.scheme != "http" or parsed.username or parsed.query or parsed.path:
        raise ValueError("Local design model URL must be an HTTP loopback address without a path")
    return base


def _request(path: str, payload: dict | None = None, timeout: float = 5):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    request = Request(_endpoint() + path, data=data, headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({})).open(request, timeout=timeout) as response:
        return json.load(response)


def _health() -> bool:
    try:
        _request("/health", timeout=1)
        return True
    except Exception:
        return False


def _start_bundled_server() -> None:
    """Start only this engine's local llama.cpp server, bound to loopback."""
    global _SERVER_PROCESS
    if _health():
        return
    model = Path(os.environ.get("AIVIDEO_LOCAL_MODEL_PATH", str(DEFAULT_MODEL))).resolve()
    server = Path(os.environ.get("AIVIDEO_LLAMA_SERVER", str(DEFAULT_SERVER))).resolve()
    if not server.is_file():
        raise RuntimeError(f"Bundled llama.cpp server is missing: {server}")
    if not model.is_file():
        raise RuntimeError(f"Local design model is missing: {model}")
    port = urlparse(_endpoint()).port or 11435
    args = [str(server), "--model", str(model), "--host", "127.0.0.1",
            "--port", str(port), "--ctx-size", os.environ.get("AIVIDEO_LOCAL_CONTEXT", "8192"),
            "--predict", "512", "--parallel", "1", "--jinja"]
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    _SERVER_PROCESS = subprocess.Popen(args, cwd=str(server.parent), stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       creationflags=flags, close_fds=True)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        if _health():
            return
        if _SERVER_PROCESS.poll() is not None:
            raise RuntimeError(f"Bundled llama.cpp exited with code {_SERVER_PROCESS.returncode}")
        time.sleep(0.5)
    raise RuntimeError("Bundled llama.cpp did not become ready within 90 seconds")


def status() -> dict:
    runtime = _runtime()
    model = os.environ.get("AIVIDEO_LOCAL_DESIGN_MODEL", "qwen3-0.6b-q4_k_m")
    if runtime == "llama.cpp":
        model_path = Path(os.environ.get("AIVIDEO_LOCAL_MODEL_PATH", str(DEFAULT_MODEL)))
        try:
            _start_bundled_server()
            return {"provider": "local", "runtime": "llama.cpp", "model": model,
                    "ready": True, "model_path": str(model_path.resolve()), "reason": ""}
        except Exception as error:
            return {"provider": "local", "runtime": "llama.cpp", "model": model,
                    "ready": False, "model_path": str(model_path.resolve()),
                    "reason": f"Local model unavailable: {error}"}
    try:
        names = [row["name"] for row in _request("/api/tags").get("models", [])]
        return {"provider": "local", "runtime": runtime, "model": model,
                "ready": model in names, "installed_models": names,
                "reason": "" if model in names else "Selected model is not installed"}
    except Exception as error:
        return {"provider": "local", "runtime": runtime, "model": model,
                "ready": False, "reason": f"Local model unavailable: {type(error).__name__}"}


def structured_plan(*, system, messages, schema):
    runtime = _runtime()
    model = os.environ.get("AIVIDEO_LOCAL_DESIGN_MODEL", "qwen3-0.6b-q4_k_m")
    if runtime == "llama.cpp":
        # llama-server advertises the loaded GGUF by its resolved model path.
        # Sending the Ollama-style friendly label yields HTTP 404/400 before
        # the local model can produce any structured edit plan.
        model = str(Path(os.environ.get("AIVIDEO_LOCAL_MODEL_PATH", str(DEFAULT_MODEL))).resolve())
    schema_json = schema.model_json_schema()
    if runtime == "llama.cpp":
        _start_bundled_server()
        payload = {
            "model": model,
            "messages": [{"role": "system", "content": system + "\n/no_think"}, *messages],
            "response_format": {"type": "json_schema", "json_schema": {
                "name": "engine_design_plan", "strict": True, "schema": schema_json}},
            "stream": False,
            "temperature": 0,
            "max_tokens": 512,
        }
        endpoint = "/v1/chat/completions"
    else:
        payload = {"model": model, "messages": [{"role": "system", "content": system}, *messages],
                   "format": schema_json, "stream": False, "think": False, "keep_alive": 0,
                   "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 512}}
        endpoint = "/api/chat"
    if len(json.dumps(payload, ensure_ascii=False)) > 64000:
        raise ValueError("Selected design exceeds the local planner input budget")
    try:
        response = _request(endpoint, payload, timeout=90)
        content = (response.get("choices", [{}])[0].get("message", {}).get("content", "")
                   if runtime == "llama.cpp" else response["message"]["content"])
        return schema.model_validate_json(content).model_dump()
    except Exception as error:
        if isinstance(error, (ValueError, TypeError)):
            raise
        raise RuntimeError(f"Local {runtime} design request failed: {type(error).__name__}") from error
