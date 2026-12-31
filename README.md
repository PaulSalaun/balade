# Balade

A private French podcast: every weekday, four 12-minute episodes for two walks. Joe hosts every
show with its recurring expert (see `PROMPT.md`), in voices cloned from Paul and friends with Qwen3-TTS:

- OPTI: a personal-development book and one habit to try, ending with one Māori word (morning).
- PROD: software engineering in production, from public tools, concepts and company stories (morning).
- AGRI: the job of a dairy and beef farmer, compared across New Zealand, France and other countries (evening).
- MILI: a tech way to earn money on the side, with real figures (evening).

Feed: https://paulsalaun.github.io/balade/feed.xml (add it by URL in Pocket Casts, Overcast or Apple Podcasts).

## How it runs

1. 18:00 Pacific/Auckland, Sunday to Thursday: a Claude Code cloud scheduled task
   (`balade-scripts`) follows `PROMPT.md`. It takes the next unchecked line of `opti.md`,
   `maori.md`, `prod.md`, `agri.md` and `mili.md`, researches them, writes tomorrow's
   `episodes/<date>-<show>.md`, checks the lines and pushes to `main`. `topics.md` holds the general
   science topics of the first format, out of the rotation.
2. `balade.py publish` pulls, renders every recent script that has no mp3 online, generating the
   voices on a Modal GPU (`modal_render.py`, about 7 minutes per episode, needs `modal setup` once),
   keeps the 20 newest episodes, writes `feed.xml`,
   and force-pushes a single parentless commit to `gh-pages`, so audio never accumulates in the
   history. GitHub Pages serves that branch. It runs by hand for now: the Mac launchd agent
   `launchd/nz.paultech.balade.plist` is disabled since the switch to Modal (2026-12-31).

Episodes are dated the evening before so podcast apps show them, the book on top.

## Voices

`CAST` in `balade.py` maps each script speaker to a reference recording `voices/<name>.wav` (mono
24 kHz, 25 to 40 s) with its exact transcript in `voices/<name>.txt`: Joe is Paul, the experts
Piper, Hugo and Nico are character names for friends' voices. The recordings are git-ignored, since
the repo is public and they would let anyone clone the voices, and are uploaded to the private Modal
volume `balade-voices` at each render. Every speaker agreed to their voice being used here.

Qwen3-TTS (`Qwen/Qwen3-TTS-12Hz-1.7B-Base` through `faster-qwen3-tts`, Apache 2.0) clones each reference; each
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
.venv/bin/python balade.py publish episodes/<date>-opti.md
python3 -m unittest
```
