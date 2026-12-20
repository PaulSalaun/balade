# Balade

A private French podcast: every weekday, a 20-minute episode about a personal-development book,
ending with one Māori word, for the morning walk, and one about dairy and beef farming, compared
across New Zealand, France and other countries, or a general topic for the evening walk, as a dialogue
between Joe and Piper, in voices cloned locally from Paul and a friend with Qwen3-TTS.

Feed: https://paulsalaun.github.io/balade/feed.xml (add it by URL in Pocket Casts, Overcast or Apple Podcasts).

## How it runs

1. 18:00 Pacific/Auckland, Sunday to Thursday: a Claude Code cloud scheduled task
   (`balade-scripts`) follows `PROMPT.md`. It takes the next unchecked line of `books.md`,
   `maori.md` and `topics.md`, researches them, writes tomorrow's `episodes/<date>-livre.md` and
   `episodes/<date>-science.md`, checks the lines and pushes to `main`.
2. 21:00, same days: the launchd agent `launchd/nz.paultech.balade.plist` runs
   `balade.py publish` on the Mac. It pulls, renders every recent script that has no mp3 online
   (about 20 minutes for two episodes on an M5), keeps the 20 newest episodes, writes `feed.xml`,
   and force-pushes a single parentless commit to `gh-pages`, so audio never accumulates in the
   history. GitHub Pages serves that branch. A run missed while the Mac sleeps fires at wake.

Episodes are dated the evening before so podcast apps show them, the book on top.

## Voices

`voices/joe.wav` (Paul) and `voices/piper.wav` (mono 24 kHz, 25 to 40 s each) are the reference recordings,
with their exact Whisper transcripts in `voices/<name>.txt`. They are git-ignored: the repo is
public and the raw recordings would let anyone clone the voices. Both speakers agreed to their voices being
used here.

Qwen3-TTS (`mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit`, Apache 2.0) clones each reference; each
turn is generated in pieces of about 300 characters, since longer inputs drift. A take whose
length is far from what the text implies is regenerated, up to three times.

## Constraints

- Rendering needs Apple Silicon (MLX); the cloud sandbox has no GPU, so it only writes scripts.
- WebFetch is blocked for most domains in the cloud sandbox; research relies on WebSearch.
- The repo and the site are public. Scripts summarise books in their own words.

## Setup on a new Mac

```
uv sync
cp launchd/nz.paultech.balade.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/nz.paultech.balade.plist
```

Then put the two reference recordings and transcripts in `voices/`. Logs: `~/Library/Logs/balade.log`.

```
.venv/bin/python balade.py publish            # render every pending script
.venv/bin/python balade.py publish episodes/<date>-livre.md
python3 -m unittest
```
