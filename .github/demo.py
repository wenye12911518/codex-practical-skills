"""Capture a small, public fixture run. Run from the extracted project root."""
import html
import subprocess
import sys
from pathlib import Path


def run(*args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT).stdout.strip()


def screen(source, target):
    run("google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars",
        "--window-size=1200,820", "--screenshot=" + target,
        Path(source).resolve().as_uri())


def card(index, title, output):
    page = f"""<!doctype html><meta charset=utf-8><style>
    body{{background:#112238;color:#e5f2ff;margin:72px;font:23px monospace}}
    small{{color:#6be2bb}} h1{{font:700 46px sans-serif}}
    pre{{border-left:4px solid #6be2bb;padding:24px;line-height:1.55;
    white-space:pre-wrap;background:#192f49;overflow-wrap:anywhere}}
    </style><small>Codex Practical Skills  /  v1.0.1     ·     {index+1:02} / 03</small>
    <h1>{title}</h1><pre>{html.escape(output)}</pre>"""
    Path("capture.html").write_text(page, encoding="utf8")
    screen("capture.html", f"frame{index}.png")


rc = "skills/github-local-rc/scripts/rc.py"
Path("stage").mkdir()
Path("stage/hello.py").write_text("print('Hello from the archive')\n")
inventory = run(sys.executable, "-B", rc, "inventory", "stage", "review.json")
card(0, "Inventory a one-file fixture", "$ python skills/github-local-rc/scripts/rc.py inventory stage review.json\n"
     + inventory + "\n" + Path("review.json").read_text())
packed = run(sys.executable, "-B", rc, "pack", "stage", "review.json",
             "--name", "sample", "--out", "build")
card(1, "Verify the archive", "$ python skills/github-local-rc/scripts/rc.py pack stage review.json --name sample --out build\n\n"
     + packed + "\n\n" + Path("build/SHA256SUMS.txt").read_text())
result = run(sys.executable, "-B", "build/verify/sample/hello.py")
assert result == "Hello from the archive"
card(2, "Run the extracted file", "$ python build/verify/sample/hello.py\n\n" + result)
run("ffmpeg", "-v", "error", "-framerate", "1/4", "-i", "frame%d.png",
    "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-movflags",
    "+faststart", "demo.mp4")
Path("frame1.png").rename("preview.png")
