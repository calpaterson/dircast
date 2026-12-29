from os import path
from pathlib import Path
from shutil import copyfile
from urllib.parse import urljoin

from lxml import etree

from dircast.feed import generate_feed
from dircast.files import find_files, load_channel_file

HERE = Path(path.abspath(path.dirname(__file__)))


def test_feed_with_no_files():
    channel_dict = load_channel_file(Path(HERE) / "test_data" / "0")
    feed = generate_feed(channel_dict, "index.rss", [])
    tree = etree.fromstring(feed)
    channel = tree.findall("channel")[0]
    assert channel.findall("title")[0].text == channel_dict["title"]
    assert channel.findall("description")[0].text == channel_dict["description"]
    assert channel.findall("link")[0].text == urljoin(
        channel_dict["base_url"], "index.rss"
    )


def test_feed_with_some_files():
    channel_dict = load_channel_file(Path(HERE) / "test_data" / "0")
    files = find_files("http://example.com", Path(HERE) / "test_data" / "0")
    feed = generate_feed(channel_dict, "index.rss", files)
    tree = etree.fromstring(feed)
    items = tree.findall("channel")[0].findall("item")
    expected_titles = ["Some silence", "More silence", "Even more silence"]
    assert expected_titles == [i.findall("title")[0].text for i in items]

    enclosure = items[0].findall("enclosure")[0]
    assert enclosure.get("type") == "audio/mpeg"


def test_feed_enclosure_uses_file_mimetype():
    channel_dict = load_channel_file(Path(HERE) / "test_data" / "1")
    files = find_files("http://example.com", Path(HERE) / "test_data" / "1")
    feed = generate_feed(channel_dict, "index.rss", files)
    tree = etree.fromstring(feed)
    item = tree.findall("channel")[0].findall("item")[0]
    enclosure = item.findall("enclosure")[0]
    assert enclosure.get("type") == "audio/mp4"


def test_enclosure_encodes_the_filename_without_changing_the_title(tmp_path):
    source = HERE / "test_data" / "2"
    channel = load_channel_file(source)
    filename = "Episode #1 - 100%.m4a"
    copyfile(source / "1-some-silence.m4a", tmp_path / filename)

    files = find_files(channel["base_url"], tmp_path)
    feed = generate_feed(channel, "index.rss", files)
    item = etree.fromstring(feed).find("channel/item")

    assert item.findtext("title") == filename
    assert item.find("enclosure").get("url") == (
        channel["base_url"] + "Episode%20%231%20-%20100%25.m4a"
    )
