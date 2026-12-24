import json
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from app import _manuscript_archive_manifest


def _archive(manifest_rows, *, extra_entries=0, padding=""):
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as archive:
        archive.writestr(
            "library/00_manifest.json",
            padding or json.dumps(manifest_rows),
        )
        for index in range(extra_entries):
            archive.writestr(f"library/extra-{index}.txt", "")
    return data.getvalue()


def test_manifest_accepts_safe_relative_lesson_paths():
    rows = [{"lesson_id": "L001", "file": "lessons/L001.docx"}]
    result = _manuscript_archive_manifest(_archive(rows))
    assert result == ("library", rows)


def test_manifest_rejects_path_traversal():
    data = _archive([{"lesson_id": "L001", "file": "../outside.docx"}])
    with pytest.raises(ValueError, match="unsafe file path"):
        _manuscript_archive_manifest(data)


def test_manifest_rejects_large_expansion_and_excessive_entries():
    with pytest.raises(ValueError, match="expands beyond 2 MB"):
        _manuscript_archive_manifest(_archive([], padding=" " * 2_000_001))

    with pytest.raises(ValueError, match="too many files"):
        _manuscript_archive_manifest(_archive(
            [{"lesson_id": "L001", "file": "L001.docx"}], extra_entries=2_000
        ))
