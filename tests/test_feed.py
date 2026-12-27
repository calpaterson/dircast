from os import path
from pathlib import Path
from urllib.parse import urljoin

import pytest
from lxml import etree

from dircast.feed import generate_feed
from dircast.files import find_files, load_channel_file

HERE = Path(path.abspath(path.dirname(__file__)))
ITUNES_CATEGORY = "{http://www.itunes.com/dtds/podcast-1.0.dtd}category"


def test_feed_with_no_files():
    channel_dict = load_channel_file(Path(HERE) / "test_data" / "0")
    feed = generate_feed(channel_dict, "index.rss", [])
    tree = etree.fromstring(feed)
    channel = tree.findall("channel")[0]
    assert channel.findall("title")[0].text == channel_dict["title"]
    assert channel.findall("description")[0].text == channel_dict["description"]
    assert channel.find(ITUNES_CATEGORY) is None
    assert channel.findall("link")[0].text == urljoin(
        channel_dict["base_url"], "index.rss"
    )


@pytest.mark.parametrize("subcategory", [None, "Buddhism"])
def test_feed_category(subcategory):
    channel = load_channel_file(HERE / "test_data" / "0")
    channel["category"] = "Religion & Spirituality"
    if subcategory:
        channel["subcategory"] = subcategory

    tree = etree.fromstring(generate_feed(channel, "index.rss", []))
    (category,) = tree.findall(f"channel/{ITUNES_CATEGORY}")
    assert category.get("text") == channel["category"]
    children = category.findall(ITUNES_CATEGORY)
    assert [child.get("text") for child in children] == (
        [subcategory] if subcategory else []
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
