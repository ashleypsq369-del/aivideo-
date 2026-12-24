"""Bounded readers and archive checks for user supplied documents.

This module only accepts bytes already held by FastAPI's spooled upload file.
It does not extract archive members to disk.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import PurePosixPath
from zipfile import BadZipFile, ZipFile


DOCUMENT_UPLOAD_LIMIT = 8_000_000
ARCHIVE_ENTRY_LIMIT = 5_000
ARCHIVE_EXPANDED_LIMIT = 256_000_000
ARCHIVE_SINGLE_ENTRY_LIMIT = 32_000_000


def read_upload_limited(upload, *, limit: int = DOCUMENT_UPLOAD_LIMIT) -> bytes:
    """Read at most limit+1 bytes, raising ValueError when the limit is crossed."""
    stream = getattr(upload, "file", upload)
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Upload exceeds the configured {limit}-byte limit.")
    return data


def validate_archive_bytes(data: bytes, *,
                           entry_limit: int = ARCHIVE_ENTRY_LIMIT,
                           expanded_limit: int = ARCHIVE_EXPANDED_LIMIT,
                           single_entry_limit: int = ARCHIVE_SINGLE_ENTRY_LIMIT) -> None:
    """Reject path tricks, symlinks, and ZIP bombs without extracting files."""
    try:
        with ZipFile(BytesIO(data)) as archive:
            entries = archive.infolist()
            if len(entries) > entry_limit:
                raise ValueError("The uploaded archive contains too many files.")
            total_size = 0
            seen: set[str] = set()
            for entry in entries:
                raw_name = entry.filename.replace("\\", "/")
                name = raw_name.rstrip("/") if entry.is_dir() else raw_name
                path = PurePosixPath(name)
                if (not name or name.startswith("/") or path.is_absolute()
                        or any(part in {"", ".", ".."} for part in name.split("/"))
                        or (len(name) > 1 and name[1] == ":")):
                    raise ValueError("The uploaded archive contains an unsafe file path.")
                if name.casefold() in seen:
                    raise ValueError("The uploaded archive contains duplicate file paths.")
                seen.add(name.casefold())
                mode = (entry.external_attr >> 16) & 0o170000
                if mode == 0o120000:
                    raise ValueError("The uploaded archive contains a symbolic link.")
                if entry.file_size < 0 or entry.file_size > single_entry_limit:
                    raise ValueError("An uploaded archive file expands beyond the allowed size.")
                total_size += entry.file_size
                if total_size > expanded_limit:
                    raise ValueError("The uploaded archive expands beyond the allowed total size.")
                if entry.file_size and entry.compress_size == 0:
                    raise ValueError("The uploaded archive has an invalid compression ratio.")
                if entry.compress_size and entry.file_size / entry.compress_size > 10_000:
                    raise ValueError("The uploaded archive has an excessive compression ratio.")
    except BadZipFile as error:
        raise ValueError("The uploaded file is not a valid ZIP-based document.") from error


def validate_docx_bytes(data: bytes) -> None:
    """Apply archive limits to DOCX and other ZIP-based Office documents."""
    validate_archive_bytes(data)

