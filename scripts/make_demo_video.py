"""Render a real run of the recon CLI as a short silent demo video.

    python scripts/make_demo_video.py                                  # runs the CLI itself
    python scripts/make_demo_video.py --transcript docs/demo/recon-demo-transcript.txt

With --transcript the video is drawn from output a run already produced, so the video
and docs/results.md can come from the same run. Nothing is typed by hand either way.
"""
import argparse
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs/demo/recon-demo.mp4")
TRANSCRIPT = os.path.join(ROOT, "docs/demo/recon-demo-transcript.txt")
W, H, FPS = 1280, 720, 24
BG = (18, 24, 32)
BAR = (30, 38, 48)
FG = (226, 232, 240)
DIM = (148, 163, 184)
ACCENT = (94, 234, 212)
WARN = (252, 165, 165)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def run_cli():
    cmd = [sys.executable, "-m", "recon.cli", "--scope", "scope.json",
           "--target", "example.com", "--target", "python.org", "--target", "not-in-scope.example"]
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=600)
    return (p.stdout + (("\n" + p.stderr) if p.stderr.strip() else "")).rstrip("\n")


def frame(lines, visible, title):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 34], fill=BAR)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([14 + i * 22, 12, 26 + i * 22, 24], fill=col)
    f_title = ImageFont.truetype(FONT, 15)
    d.text((W / 2 - d.textlength(title, font=f_title) / 2, 10), title, font=f_title, fill=DIM)
    f = ImageFont.truetype(FONT, 17)
    fb = ImageFont.truetype(FONT_BOLD, 17)
    y = 56
    for line in lines[:visible]:
        colour, font = FG, f
        if line.startswith("scope:") or line.startswith("target "):
            colour, font = ACCENT, fb
        elif line.startswith("  ") or line.startswith("agents:"):
            colour = DIM
        if "refused" in line:
            colour = WARN
        d.text((24, y), line, font=font, fill=colour)
        y += 23
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript", help="render this saved output instead of running the CLI")
    args = ap.parse_args()

    if args.transcript:
        text = open(os.path.join(ROOT, args.transcript), encoding="utf-8").read().rstrip("\n")
    else:
        text = run_cli()
        os.makedirs(os.path.dirname(TRANSCRIPT), exist_ok=True)
        with open(TRANSCRIPT, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    lines = text.splitlines()
    if not shutil.which("ffmpeg"):
        print("ffmpeg not found")
        return 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    title = "python -m recon.cli --scope scope.json"
    for visible in range(1, len(lines) + 1):
        img = frame(lines, visible, title)
        for _ in range(6):
            proc.stdin.write(img.tobytes())
    final = frame(lines, len(lines), title)
    for _ in range(FPS * 3):
        proc.stdin.write(final.tobytes())
    proc.stdin.close()
    proc.wait()
    dur = (len(lines) * 6 + FPS * 3) / FPS
    print(f"wrote {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB, {len(lines)} lines, {dur:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
