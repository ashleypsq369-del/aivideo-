# Qwen3 local model

- File: `Qwen3-0.6B-Q4_K_M.gguf`
- Source: https://huggingface.co/Qwen/Qwen3-0.6B-GGUF
- Quantization: Q4_K_M
- Model license: Apache-2.0, see the model repository's LICENSE and card.
- Runtime: the Studio uses the locally bundled llama.cpp CPU server at `tools/llama.cpp/bin/llama-server.exe`; it binds to `127.0.0.1:11435` and starts on demand. No Ollama install is required.
- The 0.6B model is small on disk, but CPU generation is slow on this machine. The L073-S06 template adaptation request exceeded the engine's 90-second limit, so this model is not currently proven fast enough for interactive template planning.
- Keep the model file local. It is intentionally excluded from source control because it is about 397 MB.
