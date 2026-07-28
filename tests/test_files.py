from datetime import timedelta, datetime, timezone
from pathlib import Path
from os import path

from dircast.files import load_channel_file, find_files, FileMetadata, get_file_metadata

HERE = Path(path.abspath(path.dirname(__file__)))


def _published(filename):
    p = (Path(HERE) / "test_data" / filename)
    return datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)


def test_find_channel_file():
    expected = {
        "title": "All About Everything",
        "description": "A show about everything",
        "base_url": "http://www.example.com/podcasts/everything/",
    }
    assert expected == load_channel_file(Path(HERE) / "test_data" / "0")


def test_find_mp3_files():
    files = find_files("http://example.com/", Path(HERE) / "test_data" / "0")
    expected = FileMetadata(
        id="7a37534b4994869e96552561449b2f5b9ddd985e",
        title="Some silence",
        link="http://example.com/1-some-silence.mp3",
        mimetype="audio/mpeg",
        published=_published("0/1-some-silence.mp3"),
    )
    expected.length = 17870
    expected.duration = timedelta(seconds=1)
    assert files[0] == expected


def test_find_m4a_files():
    files = find_files("http://example.com/", Path(HERE) / "test_data" / "1")
    expected = FileMetadata(
        id="7a37534b4994869e96552561449b2f5b9ddd985e",
        title="Some silence",
        link="http://example.com/1-some-silence.m4a",
        mimetype="audio/mp4",
        published=_published("1/1-some-silence.m4a"),
    )
    expected.length = 1193
    expected.duration = timedelta(seconds=1)
    assert files[0] == expected


def test_handle_untagged_files():
    files = find_files("http://example.com/", Path(HERE) / "test_data" / "2")
    expected = FileMetadata(
        id="e103edb25b9a73e4ad53266e37f9174338cc87ae",
        title="1-some-silence.m4a",
        link="http://example.com/1-some-silence.m4a",
        mimetype="audio/mp4",
        published=_published("2/1-some-silence.m4a"),
    )
    expected.length = 1193
    expected.duration = timedelta(seconds=1)
    assert files[0] == expected


def test_link_construction_uses_filename_not_path():
    md = get_file_metadata(
        "http://example.com/",
        "audio/mpeg",
        Path(HERE) / "test_data" / "0" / "1-some-silence.mp3",
    )
    assert md.link == "http://example.com/1-some-silence.mp3"
    assert "/home/" not in md.link
