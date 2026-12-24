# Upstream design skill packs

Downloaded from the official Anthropic Agent Skills repository:
https://github.com/anthropics/skills

Pinned repository commit:
c82f95bc9d46711013adb11f692bcd915f559ce0

Preserved folders:

- algorithmic-art
- canvas-design
- frontend-design
- theme-factory
- web-artifacts-builder
- webapp-testing

Each folder is stored under skills/upstream/anthropics and retains its
upstream LICENSE.txt. Bundled assets retain their upstream notices. The
web-artifacts-builder setup scripts and dependency bundle are reference
materials only and are not executed by the video pipeline.

The original skill instructions target Claude-specific tasks. The runtime
adapter is aivideo/design_skills.py. It uses only practices that fit this
engine's source-grounded teaching workflow and does not treat the upstream
packs as a universal subject library.
