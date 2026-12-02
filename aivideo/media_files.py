"""Serve seekable generated videos on Starlette versions without native byte ranges."""
from pathlib import Path
import re

from starlette.datastructures import Headers
from starlette.responses import Response, StreamingResponse
from starlette.staticfiles import StaticFiles


class MediaFiles(StaticFiles):
    def file_response(self, full_path, stat_result, scope, status_code=200):
        response = super().file_response(full_path, stat_result, scope, status_code)
        if (response.status_code != 200 or Path(full_path).suffix.lower() != ".mp4"
                or response.headers.get("accept-ranges") == "bytes"):
            return response
        response.headers["accept-ranges"] = "bytes"
        request = Headers(scope=scope)
        if_range = request.get("if-range")
        if if_range and if_range not in (response.headers.get("etag"), response.headers.get("last-modified")):
            return response
        value = request.get("range", "").strip()
        match = re.fullmatch(r"bytes=(\d{0,20})-(\d{0,20})", value, re.I)
        if not match or not any(match.groups()):
            return response
        size = stat_result.st_size
        first, last = match.groups()
        start = int(first) if first else max(0, size - int(last))
        end = min(int(last), size - 1) if first and last else size - 1
        if start > end or start >= size:
            return Response(status_code=416, headers={"content-range": f"bytes */{size}", "accept-ranges": "bytes"})
        count = end - start + 1
        headers = dict(response.headers)
        headers.update({"content-range": f"bytes {start}-{end}/{size}", "content-length": str(count)})
        if scope["method"] == "HEAD":
            return Response(status_code=206, headers=headers)

        def read_range():
            with open(full_path, "rb") as stream:
                stream.seek(start)
                remaining = count
                while remaining:
                    block = stream.read(min(256 * 1024, remaining))
                    if not block:
                        break
                    remaining -= len(block)
                    yield block

        return StreamingResponse(read_range(), status_code=206, headers=headers)
