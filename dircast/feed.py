from collections.abc import Mapping, Sequence
from datetime import timedelta
from urllib.parse import urljoin

from feedgen.feed import FeedGenerator

from .files import FileMetadata


def format_itunes_duration(td: timedelta) -> str:
    hours = td.seconds // 3600
    minutes = (td.seconds // 60) % 60
    seconds = int(td.seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def add_entry(fg, md: FileMetadata) -> None:
    fe = fg.add_entry()
    fe.id(md.id)
    fe.title(md.title)
    fe.enclosure(md.link, str(md.length), md.mimetype)
    fe.published(md.published)
    if md.duration is not None:
        fe.podcast.itunes_duration(format_itunes_duration(md.duration))


def generate_feed(
    channel_dict: Mapping[str, str],
    output_file: str,
    file_metadatas: Sequence[FileMetadata],
) -> bytes:
    fg = FeedGenerator()
    fg.load_extension("podcast")
    feed_url = urljoin(channel_dict["base_url"], output_file)
    fg.link(href=feed_url, rel="self")
    fg.title(channel_dict["title"])
    fg.description(channel_dict["description"])
    if "image_url" in channel_dict:
        fg.podcast.itunes_image(channel_dict["image_url"])
    if category := channel_dict.get("category"):
        fg.podcast.itunes_category(cat=category, sub=channel_dict.get("subcategory"))

    for file_metadata in reversed(file_metadatas):
        add_entry(fg, file_metadata)

    return fg.rss_str(pretty=True)
