#!/usr/bin/env python3
"""Download YouTube audio and convert it to MP3 using yt-dlp + ffmpeg."""

import sys
from pathlib import Path

import yt_dlp


DOWNLOAD_DIR = Path(__file__).resolve().parent / "downloads"
QUALITY_CHOICES = {
    "1": 320,
    "2": 256,
    "3": 192,
    "4": 128,
}


def resolve_ffmpeg() -> str:
    """Return a folder containing ffmpeg/ffprobe, fetching bundled binaries if needed."""
    try:
        from static_ffmpeg import run as static_ffmpeg

        ffmpeg_path, _ = static_ffmpeg.get_or_fetch_platform_executables_else_raise()
    except Exception as exc:
        print(f"Could not obtain ffmpeg: {exc}")
        print("Install it manually with: brew install ffmpeg")
        sys.exit(1)
    return str(Path(ffmpeg_path).parent)


def ask_quality() -> int:
    """Ask which MP3 bitrate to use and return it in kbps."""
    print("\nAudio quality:")
    print("  1) 320 kbps")
    print("  2) 256 kbps")
    print("  3) 192 kbps (default)")
    print("  4) 128 kbps")

    choice = input("Choose [3]: ").strip() or "3"
    if choice not in QUALITY_CHOICES:
        print("Invalid choice, using 192 kbps.")
        return 192
    return QUALITY_CHOICES[choice]


def ask_playlist() -> bool:
    answer = input("Is this a playlist? (y/n) [n]: ").strip().lower()
    return answer.startswith("y")


def make_progress_hook():
    """Return a yt-dlp hook that redraws a single status line."""

    def progress_hook(data):
        if data["status"] == "downloading":
            percent = data.get("_percent_str", "?%").strip()
            speed = data.get("_speed_str", "?/s").strip()
            eta = data.get("_eta_str", "?").strip()
            title = (data.get("info_dict", {}).get("title") or "")[:40]
            line = f"  {percent:>6}  {speed:>10}  ETA {eta:>6}  {title}"
            print(f"\r{line:<90}", end="", flush=True)
        elif data["status"] == "finished":
            print(f"\r{'  Downloaded, converting to MP3...':<90}", flush=True)

    return progress_hook


def download(url: str, bitrate: int, playlist: bool) -> None:
    """Download `url` and convert the audio to MP3 at `bitrate` kbps."""
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "outtmpl": str(DOWNLOAD_DIR / "%(title)s.%(ext)s"),
        "format": "bestaudio/best",
        "noplaylist": not playlist,
        "writethumbnail": True,
        "retries": 3,
        "ignoreerrors": playlist,
        "ffmpeg_location": resolve_ffmpeg(),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": str(bitrate),
            },
            {"key": "FFmpegMetadata"},
            {"key": "EmbedThumbnail"},
        ],
        "progress_hooks": [make_progress_hook()],
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

    entries = info.get("entries") if info and "entries" in info else None
    if entries is not None:
        entries = list(entries)
        ok = sum(1 for entry in entries if entry)
        print(f"\nDone: {ok} of {len(entries)} tracks downloaded.")
    else:
        print("\nDone.")

    print(f"Files are in: {DOWNLOAD_DIR}")


def main() -> None:
    print("YouTube -> MP3 downloader")

    url = input("Enter the URL: ").strip()
    if not url:
        print("No URL provided.")
        sys.exit(1)

    bitrate = ask_quality()
    playlist = ask_playlist()

    print()
    try:
        download(url, bitrate, playlist)
    except yt_dlp.utils.DownloadError as exc:
        print(f"\nDownload failed: {exc}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nCancelled.")
        sys.exit(130)


if __name__ == "__main__":
    main()
