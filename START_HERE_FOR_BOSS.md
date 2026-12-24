# AI Video Studio

## What this package is

This is a portable Windows application folder, not a one-click installer. It
contains the Studio, video engine, curriculum, v118 and v26 general design
libraries, v28 templates, visual assets, fonts, music, and setup scripts. The
portable ZIP does not contain generated jobs or videos.

The app uses its built-in source-grounded planner. It does not require the
optional Qwen model. The default Edge TTS voice sends narration text to the
Microsoft speech service, so internet access is required for speech. Source
planning and video rendering run locally by default.

## Requirements on the target PC

- Windows 10 or 11, 64-bit
- Python 3.11, 64-bit
- FFmpeg available on `PATH`
- Internet access for setup and Edge TTS
- Google Chrome for course workspace capture features

The setup script installs the Python dependencies and Playwright Chromium.
Python, FFmpeg, and Google Chrome are prerequisites and are not bundled in the
ZIP. Extract the package to a folder the Windows user can write to, such as
Documents or Desktop. Do not extract under `Program Files`.

## Install and start

1. Extract `AIVideo-Studio-Portable.zip` and keep its folder structure intact.
2. Open PowerShell in the extracted `AIVideo-Studio-Portable` folder.
3. Run:

   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   .\Setup-AIVideo.ps1
   ```

4. When setup completes, run:

   ```powershell
   .\Start-AIVideo.ps1
   ```

5. Open `http://127.0.0.1:8080/` if the browser does not open automatically.
   Keep the PowerShell window open while the Studio is in use. Press Ctrl+C in
   that window to stop it.

Check `http://127.0.0.1:8080/api/health` for an `ok: true` response.

## Make a first video

1. Open Create and choose a short source or paste an explanation.
2. Select the output you want. The app generates only selected outputs.
3. Choose Brief or Detailed, a visual treatment, theme, and teaching persona.
4. Keep the default Edge TTS voice for the first run. Turn music on if wanted.
5. Generate, then follow the job in Jobs. Review the preview and quality
   messages before downloading or presenting the video.

Jobs and generated files are stored locally under `output/jobs/`. Music and
visual assets are read from the package. Keep free disk space available for
rendered videos.

## Design selection

Create automatically selects supplied and reusable designs for each scene.
It does not currently let a user assign a specific library design to every
scene from the Create form. The dashboard shows layer counts and links to the
Scene Design Playground. Choosing a template for adaptation there requires a
configured local model. AI plan exchange is a separate workflow for preparing
selected designs for an external AI.

## Known limits and first-run check

- The optional Qwen model and local Kokoro voice are not included. Edge TTS
  needs internet access.
- A short source can produce a video and still receive a **Needs review**
  status when lesson-quality checks find issues. Read the job's quality report
  and review the actual video before using it.
- The installed package was smoke-rendered on its build PC. A completed MP4,
  narration audio, captions, and four scene clips were produced. That job was
  marked **Needs review** because the short test source and lesson checks did
  not meet every quality threshold. This confirms the render path, not that
  every source will pass quality review or that another PC has been tested.

For setup and troubleshooting details, see `DEVICE_SETUP_AND_TEST.md`.
