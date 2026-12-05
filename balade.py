"""Turn dialogue scripts into mp3 episodes and publish them with an RSS feed on the gh-pages branch."""
import asyncio
import email.utils
import os
import subprocess
import sys
import tempfile
from datetime import datetime, time
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
EPISODES = ROOT / "episodes"
SITE_URL = "https://paulsalaun.github.io/balade"
VOICES = {"HENRI": "fr-FR-HenriNeural", "DENISE": "fr-FR-DeniseNeural"}
KEEP = 20  # episodes kept online: two weeks of weekdays
TZ = ZoneInfo("Pacific/Auckland")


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
        elif (speaker := line.split(":", 1)[0]) in VOICES:
            turns.append((speaker, line.split(":", 1)[1].strip()))
        elif turns:
            turns[-1] = (turns[-1][0], f"{turns[-1][1]} {line}")
    if not title or not turns:
        raise ValueError("script needs a '# title' line and at least one 'HENRI:' or 'DENISE:' line")
    return title, description, turns


async def _speak(turns: list[tuple[str, str]], folder: Path) -> list[Path]:
    import edge_tts

    parts = []
    for i, (speaker, text) in enumerate(turns):
        part = folder / f"{i:04d}.mp3"
        await edge_tts.Communicate(text, VOICES[speaker]).save(str(part))
        parts.append(part)
    return parts


def render(script: Path, out: Path) -> None:
    _, _, turns = parse(script.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        parts = asyncio.run(_speak(turns, Path(tmp)))
        playlist = Path(tmp) / "list.txt"
        playlist.write_text("".join(f"file '{p}'\n" for p in parts))
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(playlist), "-c", "copy", str(out)], check=True)


def feed(site: Path) -> str:
    """RSS for every mp3 in site/episodes, newest first; titles come from the matching script in episodes/."""
    items = []
    for mp3 in sorted((site / "episodes").glob("*.mp3"), reverse=True):
        title, description, _ = parse((EPISODES / f"{mp3.stem}.md").read_text())
        published = datetime.combine(datetime.strptime(mp3.stem[:10], "%Y-%m-%d").date(), time(5, 30), TZ)
        url = f"{SITE_URL}/episodes/{mp3.name}"
        items.append(f"""    <item>
      <title>{escape(title)}</title>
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


def publish(scripts: list[Path]) -> None:
    """Render scripts into the current gh-pages content, keep the newest episodes, force-push one fresh commit."""
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp)
        if subprocess.run(["git", "fetch", "origin", "gh-pages"], cwd=ROOT).returncode == 0:
            subprocess.run(f"git archive FETCH_HEAD | tar -x -C {tmp}", shell=True, cwd=ROOT, check=True)
        for script in scripts:
            render(script, site / "episodes" / f"{script.stem}.mp3")
        for old in sorted((site / "episodes").glob("*.mp3"), reverse=True)[KEEP:]:
            old.unlink()
        (site / "feed.xml").write_text(feed(site))
        (site / ".nojekyll").touch()
        # One parentless commit each time, so old mp3s never pile up in the history.
        index = str(Path(tmp) / ".index")
        git("--work-tree", tmp, "add", "-A", ".", GIT_INDEX_FILE=index)
        tree = git("write-tree", GIT_INDEX_FILE=index)
        commit = git("commit-tree", tree, "-m", f"Publish {', '.join(s.stem for s in scripts)}")
        git("push", "-f", "origin", f"{commit}:refs/heads/gh-pages")
    print(f"{SITE_URL}/feed.xml")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] != "publish":
        sys.exit("usage: python3 balade.py publish episodes/<date>-<kind>.md [...]")
    publish([Path(p).resolve() for p in sys.argv[2:]])
