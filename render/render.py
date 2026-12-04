#!/usr/bin/env python3
"""Renderer entry point.

Placeholder: produces a real 1080x1920 mp4 with ffmpeg so the whole pipeline
(render -> upload -> stats) runs end-to-end before the 3D renderer lands.
Replace the body of render() with the headless three.js/Blender render.
"""
import argparse
import subprocess
import sys
from pathlib import Path


def render(topic: str, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    base = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=20",
        "-pix_fmt", "yuv420p",
    ]
    # Try with a title overlay; fall back to the plain test pattern.
    with_text = base + [
        "-vf",
        "drawtext=text='" + topic.replace("'", "") + "':"
        "fontsize=72:fontcolor=white:borderw=3:bordercolor=black:"
        "x=(w-text_w)/2:y=(h-text_h)/2",
        str(out),
    ]
    plain = base + [str(out)]
    for cmd in (with_text, plain):
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return
        except subprocess.CalledProcessError:
            continue
    sys.exit("ffmpeg failed to render even the plain placeholder video")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="sampoong")
    ap.add_argument("--out", default="build/video.mp4")
    args = ap.parse_args()
    render(args.topic, Path(args.out))
    print(f"rendered {args.out}")


if __name__ == "__main__":
    main()
