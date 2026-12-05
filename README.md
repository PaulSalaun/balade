# Balade

A private French podcast: every weekday morning, one 20-minute episode about a personal-development
book and one about an everyday science question, as a dialogue between two voices (Henri and
Denise, Microsoft Edge neural voices through `edge-tts`).

Feed: https://paulsalaun.github.io/balade/feed.xml (add it by URL in Pocket Casts, Overcast or Apple Podcasts).

## How it runs

A Claude Code cloud scheduled task fires at 5:30 Pacific/Auckland, Monday to Friday, and follows
`PROMPT.md`: it takes the next unchecked line of `books.md` and `topics.md`, researches them, writes
`episodes/<date>-livre.md` and `episodes/<date>-science.md`, runs `balade.py publish`, then checks
the lines and pushes to `main`.

`balade.py publish` renders each spoken line with its voice, joins them with ffmpeg, keeps the 20
newest episodes, writes `feed.xml`, and force-pushes a single parentless commit to `gh-pages`, so
audio never accumulates in the history. GitHub Pages serves that branch.

## Constraints

- In the cloud sandbox, edge-tts only works after appending `/root/.ccr/ca-bundle.crt` to certifi's
  bundle: the egress proxy presents its own certificate.
- WebFetch is blocked for most domains in the sandbox; research relies on WebSearch.
- edge-tts is an unofficial client of the Edge read-aloud service: it can break if Microsoft
  changes the endpoint.
- The repo and the site are public. Scripts summarise books in their own words.

## Local run

```
uv run --with edge-tts python3 balade.py publish episodes/<date>-livre.md
python3 -m unittest
```
