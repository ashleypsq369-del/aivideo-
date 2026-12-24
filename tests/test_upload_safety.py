from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from aivideo.upload_safety import read_upload_limited, validate_archive_bytes


def _zip(entries):
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as archive:
        for name, body in entries:
            archive.writestr(name, body)
    return data.getvalue()


def test_bounded_upload_reader_accepts_limit_and_rejects_over_limit():
    assert read_upload_limited(BytesIO(b"abcd"), limit=4) == b"abcd"
    with pytest.raises(ValueError, match="configured 4-byte limit"):
        read_upload_limited(BytesIO(b"abcde"), limit=4)


def test_archive_reader_rejects_traversal_and_duplicate_paths():
    with pytest.raises(ValueError, match="unsafe file path"):
        validate_archive_bytes(_zip([("../escape.docx", b"x")]))
    with pytest.raises(ValueError, match="duplicate file paths"):
        validate_archive_bytes(_zip([("lesson.docx", b"a"), ("lesson.docx", b"b")]))


def test_archive_reader_enforces_total_expansion_without_extracting():
    payload = _zip([("one.txt", b"12345"), ("two.txt", b"67890")])
    with pytest.raises(ValueError, match="total size"):
        validate_archive_bytes(payload, expanded_limit=8)

