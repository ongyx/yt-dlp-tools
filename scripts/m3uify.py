# pyright: reportUnknownMemberType=false
# pyright: reportExplicitAny=false
# pyright: reportPrivateImportUsage=false

import sys
import mutagen
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4
from mutagen.oggflac import OggFLAC, OggFLACStreamInfo
from pathlib import Path
from typing import cast

# https://en.wikipedia.org/wiki/M3U#Extended_M3U
M3U_HEADER = "#EXTM3U"
M3U_INF = "#EXTINF"

# https://docs.puddletag.net/source/id3.html
MP3_TITLE_TAG = "TIT2"
M4A_TITLE_TAG = "©nam"
FLAC_TITLE_TAG = "title"

MUSIC_EXTS = {".mp3", ".m4a", ".flac"}


def main() -> int:
    if len(sys.argv) < 2:
        print(f"usage: {sys.argv[0]} <folder to generate m3u file for>")
        return 1

    folder = Path(sys.argv[1]).expanduser().resolve()
    m3u_path = folder / f"{folder.name}.m3u8"
    count = 0

    with m3u_path.open("w", encoding="utf-8") as f:
        print(M3U_HEADER, file=f)

        for p in folder.rglob("*.*"):
            if p.suffix not in MUSIC_EXTS:
                continue

            m_title: str | None
            m_length: int

            m = mutagen.File(p)
            # NOTE: isinstance is necessary because FLAC files may have an MP4 or OGG container.
            if isinstance(m, MP3):
                m_title = cast(str, m.get(MP3_TITLE_TAG))
                m_length = m.info.length
            elif isinstance(m, MP4):
                m_title = cast(str, m.get(M4A_TITLE_TAG))
                m_length = int(m.info.length)
            elif isinstance(m, OggFLAC):
                m_title = cast(str, m.get(FLAC_TITLE_TAG))
                info = cast(OggFLACStreamInfo | None, m.info)
                if info is not None:
                    m_length = int(info.length)
                else:
                    m_length = 0
            else:
                print(f"error: audio file of type {type(m)} can't be handled!")
                return 2

            count += 1

            print(f"{M3U_INF}:{m_length},{m_title or p.stem}", file=f)
            print(p.relative_to(folder), file=f)

    print(f"ok: added {count} music files to {m3u_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
