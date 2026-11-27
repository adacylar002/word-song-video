"""Validate an attached local audio file before spending credits on artwork."""
import argparse
import json
import math
import subprocess
from pathlib import Path


def audio_duration(path):
    if not path.is_file():
        raise ValueError("没有找到本地音频附件。")
    formats = {"mp3", "wav", "mov", "mp4", "m4a", "aac", "flac", "ogg", "aiff"}
    opts = ["-v", "error", "-protocol_whitelist", "file,pipe",
            "-format_whitelist", ",".join(sorted(formats | {"3gp", "3g2", "mj2"}))]
    try:
        meta = json.loads(subprocess.check_output(
            ["ffprobe", *opts, "-show_streams", "-show_format", "-of", "json", str(path)],
            stderr=subprocess.PIPE, timeout=20))
        if not any(s["codec_type"] == "audio" for s in meta["streams"]):
            raise ValueError("文件没有音轨。")
        if any(s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")
               for s in meta["streams"]):
            raise ValueError("收到的是视频文件，请提供歌曲音频。")
        duration = float(meta["format"].get("duration", 0))
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError("读不到有效音频时长。")
        # Decode a short excerpt, including for files with a misleading extension.
        excerpt = subprocess.check_output(
            ["ffmpeg", "-nostdin", *opts, "-i", str(path), "-map", "0:a:0", "-t", "1",
             "-ac", "1", "-ar", "8000", "-c:a", "pcm_s16le", "-f", "wav", "pipe:1"],
            stderr=subprocess.PIPE, timeout=20)
        if len(excerpt) <= 80:
            raise ValueError("文件未解码出音频采样。")
    except subprocess.CalledProcessError as exc:
        raise ValueError("无法读取音频，请重新上传完整 MP3、WAV 或 M4A。") from exc
    return duration


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        print(f"音频可读：{audio_duration(args.file.resolve()):.2f} 秒")
    except (ValueError, FileNotFoundError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{error}\n")
