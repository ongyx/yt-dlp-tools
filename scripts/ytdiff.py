# pyright: reportUnknownMemberType=false
# pyright: reportExplicitAny=false

import pathlib
import sys
from typing import Any, cast

import yt_dlp
import mutagen

AUDIO_FILE_EXTENSIONS = {".m4a", ".opus", ".mp3"}
URL_TAGS = ["©cmt", "description"]


def extract_url(path: pathlib.Path) -> str:
    file = mutagen.File(path)
    if file is None:
        raise ValueError(f"{path} is not an audio file.")

    keys = cast(list[str], file.keys())

    for t in URL_TAGS:
        if t in keys:
            return file[t][0]

    raise ValueError(f"URL tag not found! (tags: {', '.join(keys)})")


def extract_info(path: pathlib.Path) -> dict[str, pathlib.Path]:
    files = (p for p in path.glob("*") if p.suffix in AUDIO_FILE_EXTENSIONS)
    return {extract_url(p): p for p in files}


def main() -> int:
    if len(sys.argv) < 3:
        print(f"usage: {sys.argv[0]} <path to playlist folder> <playlist url>")
        return 1

    folder = pathlib.Path(sys.argv[1]).expanduser().resolve()
    local_files = extract_info(folder)

    # Load URLs from the existing files.

    url = sys.argv[2]
    opts = {"skip_download": True, "extract_flat": "in_playlist"}
    with yt_dlp.YoutubeDL(opts) as ytdl:
        result = cast(dict[str, Any], ytdl.extract_info(url, download=False))

    if "entries" not in result:
        print(f"error: {url} is not a playlist")
        return 2

    entries = cast(list[dict[str, str]], result["entries"])
    playlist_files = {e["url"]: e["title"] for e in entries}

    not_downloaded = list(set(playlist_files.keys()) - set(local_files.keys()))
    print("\nNot downloaded:")
    for i, url in enumerate(not_downloaded, start=1):
        print(f"{i}. {playlist_files[url]} ({url})")

    not_in_playlist = list(set(local_files.keys()) - set(playlist_files.keys()))
    print("\nNot in playlist:")
    for i, url in enumerate(not_in_playlist, start=1):
        print(f"{i}. {local_files[url].name} ({url})")

    if not_in_playlist:
        to_delete = input(
            "Would you like to delete any songs not in the playlist? (Enter their numbers, leave blank to skip) "
        ).strip()
        if to_delete != "":
            for index in to_delete.split(" "):
                try:
                    url = not_in_playlist[int(index) - 1]
                except IndexError:
                    print(f"Index {index} is out of bounds.")
                else:
                    path = local_files[url]
                    print(f"Deleting {path.name}.")
                    path.unlink()

            print("Done.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
