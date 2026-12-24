"""Frame-addressable Chromium capture and narrated motion composition."""
from base64 import b64decode
from contextlib import closing, contextmanager
import json
import math
from pathlib import Path
import subprocess
import tempfile
import time

import httpx
import websocket

from . import video

FPS = 24
SIZE = (1920, 1080)


class BrowserPage:
    def __init__(self, socket):
        self.socket = socket
        self.sequence = 0

    def call(self, method, **params):
        self.sequence += 1
        self.socket.send(json.dumps({"id": self.sequence, "method": method, "params": params}))
        while True:
            reply = json.loads(self.socket.recv())
            if reply.get("id") == self.sequence:
                if "error" in reply:
                    raise RuntimeError(f"Chromium: {reply['error']['message']}")
                return reply["result"]

    def evaluate(self, expression):
        reply = self.call("Runtime.evaluate", expression=expression,
                          awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in reply:
            detail = reply["exceptionDetails"]
            raise RuntimeError(detail.get("exception", {}).get("description", detail["text"]))
        return reply["result"].get("value")

    def load(self, document):
        tree = self.call("Page.getFrameTree")
        frame = tree["frameTree"]["frame"]["id"]
        self.call("Page.setDocumentContent", frameId=frame, html=document)
        self.evaluate(
            "Promise.all([window.sceneReady, document.fonts.ready]).then(() => {"
            "if (typeof window.drawFrame !== 'function') throw Error('Scene did not load');"
            "})"
        )

    def frame(self, state):
        self.evaluate(f"window.drawFrame({json.dumps(state)})")
        # Lossless source frames keep small text, code, and SVG edges sharp.
        # H.264 compression is applied once at the end of the pipe.
        image = self.call("Page.captureScreenshot", format="png",
                          captureBeyondViewport=False)
        return b64decode(image["data"])


@contextmanager
def chromium_page(browser):
    with tempfile.TemporaryDirectory(prefix="aivideo-browser-", ignore_cleanup_errors=True) as directory:
        profile = Path(directory)
        process = subprocess.Popen(
            [browser, "--headless=new", "--disable-gpu", "--no-first-run",
             "--disable-background-networking", "--disable-component-update", "--disable-sync",
             "--force-device-scale-factor=1", "--remote-debugging-port=0",
             f"--user-data-dir={profile}", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            marker = profile / "DevToolsActivePort"
            with httpx.Client(trust_env=False, timeout=3) as client:
                for _ in range(100):
                    if process.poll() is not None:
                        raise RuntimeError("Chromium closed before motion capture could start.")
                    try:
                        port = marker.read_text(encoding="ascii").splitlines()[0]
                        tabs = client.get(f"http://127.0.0.1:{port}/json/list").json()
                        address = next(tab["webSocketDebuggerUrl"] for tab in tabs
                                       if tab["type"] == "page")
                        break
                    except (OSError, IndexError, StopIteration, httpx.HTTPError):
                        time.sleep(0.15)
                else:
                    raise RuntimeError("Chromium did not start its local capture session.")
            with closing(websocket.create_connection(address, suppress_origin=True,
                                                     timeout=30, http_no_proxy=["127.0.0.1"])) as socket:
                page = BrowserPage(socket)
                page.call("Emulation.setDeviceMetricsOverride", width=SIZE[0], height=SIZE[1],
                          deviceScaleFactor=1, mobile=False)
                yield page
                socket.send(json.dumps({"id": page.sequence + 1, "method": "Browser.close"}))
        finally:
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)


def render_motion_clip(page, wav, output, sample, *, pause=0.0, fps=FPS):
    """Render changing frames through narration, ending at its audio boundary."""
    audio_duration = video.audio_seconds(wav) + max(0.0, float(pause or 0.0))
    frames = max(1, math.ceil(audio_duration * fps))
    audio_padding = max(0.0, float(pause or 0.0))
    command = [video._ffmpeg(), "-y", "-loglevel", "error",
               "-f", "image2pipe", "-framerate", str(fps), "-threads", "1",
               "-vcodec", "png", "-i", "pipe:0", "-i", str(wav)]
    if audio_padding:
        command.extend(["-af", f"apad=pad_dur={audio_padding:.6f}"])
    command.extend(["-c:a", "aac",
               "-ar", "24000", "-ac", "1", "-c:v", "libx264", "-threads", "1",
               # One encoder thread keeps the 1080p capture compatible with
               # the memory footprint of local narration models such as
               # Kokoro. The visual frame rate and resolution are unchanged.
               # Faster H.264 compression keeps the same input frames, frame
               # rate, CRF target, and audio timestamps while reducing the
               # CPU time spent encoding each 1080p scene. The tradeoff is a
               # potentially larger file than the previous medium preset.
               "-preset", "veryfast", "-crf", "18", "-tune", "zerolatency",
               "-pix_fmt", "yuv420p", "-shortest", str(output)])
    with tempfile.TemporaryFile() as diagnostics:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=diagnostics)
        try:
            previous = None
            for frame in range(frames):
                state = sample(frame / fps)
                if state != previous:
                    bitmap = page.frame(state)
                    previous = state
                process.stdin.write(bitmap)
            process.stdin.close()
            if process.wait(timeout=60):
                diagnostics.seek(0)
                raise RuntimeError(diagnostics.read().decode(errors="replace"))
        except BrokenPipeError as error:
            process.wait(timeout=10)
            diagnostics.seek(0)
            raise RuntimeError("FFmpeg stopped during motion capture: " +
                               diagnostics.read().decode(errors="replace")) from error
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    return audio_duration
