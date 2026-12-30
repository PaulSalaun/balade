"""Turn dialogue scripts into mp3 episodes with cloned voices and publish them with an RSS feed on gh-pages."""
import email.utils
import re
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, time, timedelta
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"
BUILD = ROOT / "build"  # rendered mp3s, kept across failed publishes
SITE_URL = "https://paulsalaun.github.io/balade"
VOICES = ROOT / "voices"  # <name>.wav reference recording + <name>.txt exact transcript, never committed
SPEAKERS = ("JOE", "PIPER")
TTS_MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit"
CHUNK = 300  # characters per generation: longer inputs drift or skip words
CHARS_PER_SECOND = 15  # French speech, to catch takes that run away or come out empty
TAKES = 3
KEEP = 20  # episodes kept online: a week of weekdays
TZ = ZoneInfo("Pacific/Auckland")
# Feed prefix per show, in listening order; apps list newest first, so the first show gets the latest time.
SHOWS = {"opti": "OPTI", "prod": "PROD", "agri": "AGRI", "mili": "MILI", "livre": "Aub", "science": "Crep"}


def parse(script: str) -> tuple[str, str, list[tuple[str, str]]]:
    """Return (title, description, [(speaker, text)]) from '# title', '> description' and 'NAME: text' lines."""
    title, description, turns = "", "", []
    for line in script.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("> "):
            description = line[2:].strip()
        elif (speaker := line.split(":", 1)[0]) in SPEAKERS:
            turns.append((speaker, line.split(":", 1)[1].strip()))
        elif turns:
            turns[-1] = (turns[-1][0], f"{turns[-1][1]} {line}")
    if not title or not turns:
        raise ValueError("script needs a '# title' line and at least one 'JOE:' or 'PIPER:' line")
    return title, description, turns


def chunks(text: str) -> list[str]:
    """Split on sentence ends into pieces of at most about CHUNK characters."""
    pieces = []
    for sentence in re.split(r"(?<=[.!?…])\s+", text):
        if pieces and len(pieces[-1]) + len(sentence) < CHUNK:
            pieces[-1] = f"{pieces[-1]} {sentence}"
        else:
            pieces.append(sentence)
    return pieces


@lru_cache
def _model():
    from mlx_audio.tts.utils import load_model

    return load_model(TTS_MODEL)


def _say(text: str, speaker: str):
    import numpy as np

    name = speaker.lower()
    expected = len(text) / CHARS_PER_SECOND
    for _ in range(TAKES):
        audio = np.concatenate([np.asarray(r.audio) for r in _model().generate(
            text, ref_audio=str(VOICES / f"{name}.wav"), ref_text=(VOICES / f"{name}.txt").read_text().strip(),
            lang_code="french")])
        if 0.4 * expected < len(audio) / _model().sample_rate < 2.5 * expected:
            return audio
        print(f"retake: {len(audio) / _model().sample_rate:.0f} s for {expected:.0f} s expected", flush=True)
    return audio  # shortcut: keeps the last odd take, add a Whisper check if listeners hear skips


def render(script: Path, out: Path) -> None:
    import numpy as np
    import soundfile

    _, _, turns = parse(script.read_text())
    rate = _model().sample_rate
    gap = np.zeros(int(0.25 * rate), dtype=np.float32)
    audio = np.concatenate([part for speaker, text in turns for piece in chunks(text)
                            for part in (_say(piece, speaker).astype(np.float32), gap)])
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "episode.wav"
        soundfile.write(wav, audio, rate)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1", "-b:a", "64k", str(out)],
                       check=True)


def feed(site: Path) -> str:
    """RSS for every mp3 in site/episodes, newest first; titles come from the matching script in episodes/."""
    items = []
    for mp3 in sorted((site / "episodes").glob("*.mp3"), key=lambda f: (f.stem[:10], -list(SHOWS).index(f.stem[11:])),
                      reverse=True):
        title, description, _ = parse((EPISODES / f"{mp3.stem}.md").read_text())
        show = mp3.stem[11:]
        hour = time(21, len(SHOWS) - list(SHOWS).index(show))  # out the evening before
        published = datetime.combine(datetime.strptime(mp3.stem[:10], "%Y-%m-%d").date(), hour, TZ) - timedelta(days=1)
        url = f"{SITE_URL}/episodes/{mp3.name}"
        items.append(f"""    <item>
      <title>{SHOWS[show]} - {escape(title)}</title>
      <description>{escape(description)}</description>
      <guid isPermaLink="false">{mp3.stem}</guid>
      <pubDate>{email.utils.format_datetime(published)}</pubDate>
      <enclosure url="{url}" length="{mp3.stat().st_size}" type="audio/mpeg"/>
    </item>""")
    # shortcut: no itunes:image, add cover art if a podcast app refuses the feed.
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>Balade</title>
    <link>{SITE_URL}</link>
    <description>Un livre et une question de science, chaque matin de semaine.</description>
    <language>fr</language>
    <itunes:explicit>false</itunes:explicit>
{chr(10).join(items)}
  </channel>
</rss>
"""


def git(*args: str, **env: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True,
                          env={**os.environ, **env}).stdout.strip()


def pending(site: Path, today) -> list[Path]:
    """Recent scripts that have no mp3 online yet."""
    return [s for s in sorted(EPISODES.glob("*.md"))
            if s.stem[:10] >= str(today - timedelta(days=2)) and not (site / "episodes" / f"{s.stem}.mp3").exists()]


def cached_render(script: Path) -> Path:
    """Render into build/ so a failed publish keeps the audio; reuse it unless the script changed since."""
    out = BUILD / f"{script.stem}.mp3"
    if out.exists() and out.stat().st_mtime > script.stat().st_mtime:
        print(f"reusing {out.name}", flush=True)
    else:
        print(f"rendering {script.name}", flush=True)
        render(script, out)
    return out


def publish(scripts: list[Path]) -> None:
    """Render scripts (or every pending one) into the gh-pages content, keep the newest, force-push one commit."""
    git("pull", "-q", "--ff-only")
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp)
        if subprocess.run(["git", "fetch", "origin", "gh-pages"], cwd=ROOT).returncode == 0:
            subprocess.run(f"git archive FETCH_HEAD | tar -x -C {tmp}", shell=True, cwd=ROOT, check=True)
            for stale in site.glob(".index*"):  # committed by mistake by the first publishes
                stale.unlink()
        scripts = scripts or pending(site, datetime.now(TZ).date())
        if not scripts:
            print("nothing to render")
            return
        for script in scripts:
            cached = cached_render(script)
            (site / "episodes").mkdir(exist_ok=True)
            shutil.copy(cached, site / "episodes" / cached.name)
        for old in sorted((site / "episodes").glob("*.mp3"), reverse=True)[KEEP:]:
            old.unlink()
        (site / "feed.xml").write_text(feed(site))
        (site / ".nojekyll").touch()
        # One parentless commit each time, so old mp3s never pile up in the history.
        index = str(ROOT / ".git" / "balade-publish-index")  # outside the work tree, or it gets committed
        Path(index).unlink(missing_ok=True)
        git("--work-tree", tmp, "add", "-A", ".", GIT_INDEX_FILE=index)
        tree = git("write-tree", GIT_INDEX_FILE=index)
        commit = git("commit-tree", tree, "-m", f"Publish {', '.join(s.stem for s in scripts)}")
        git("push", "-f", "origin", f"{commit}:refs/heads/gh-pages")
    print(f"{SITE_URL}/feed.xml")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] != "publish":
        sys.exit("usage: balade.py publish [episodes/<date>-<kind>.md ...]  (no script: every pending one)")
    publish([Path(p).resolve() for p in sys.argv[2:]])
