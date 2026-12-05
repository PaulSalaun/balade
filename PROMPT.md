# Daily run

You produce today's two episodes of "Balade", a private French podcast that Paul listens to on his
weekday walk to work (about 25 minutes each way). Work in this repo; push directly to `main`.

## 1. Setup

```
pip install edge-tts
[ -f /root/.ccr/ca-bundle.crt ] && cat /root/.ccr/ca-bundle.crt >> "$(python3 -m certifi)"
```

The second line makes edge-tts trust the sandbox egress proxy; without it edge-tts fails with
`SSLCertVerificationError`.

## 2. Pick today's subjects

- Book: the first unchecked line (`- [ ]`) of `books.md`.
- Science: the first unchecked line of `topics.md`.
- Date: today in Pacific/Auckland (`TZ=Pacific/Auckland date +%F`). If `episodes/<date>-livre.md`
  already exists, today's run already happened: stop without changing anything.

## 3. Research

Use WebSearch (WebFetch is blocked for most sites) to check the book's real key ideas, structure
and best-known examples, and the science topic's mechanisms and figures. Use only facts you could
confirm. If you are unsure of a detail, leave it out rather than invent it.

## 4. Write the two scripts

Files: `episodes/<date>-livre.md` and `episodes/<date>-science.md`. Format, exactly:

```
# <episode title>
> <one-sentence description>

HENRI: ...
DENISE: ...
```

Every spoken line starts with `HENRI:` or `DENISE:`. Nothing else is read aloud, so: no markdown,
no bullet points, no stage directions, no emojis, no URLs, write numbers the way they are said
when it helps ("trois cents millions").

Both episodes, in French, about 3,500 words each (20 minutes of audio):

- Henri leads and explains; Denise is curious, asks the questions a listener would ask, pushes back,
  sums up in her own words, and brings everyday examples. Short turns, a real conversation, warm and
  lively, tutoiement between them. Open with a hook, not with "Bienvenue dans ce podcast".
- End with a short recap of the three things to remember.

Book episode: the author and why the book matters, then its 4 to 6 big ideas, each with the book's
own examples or stories, then 3 concrete things Paul can try this week. Explain in your own words;
no quotation longer than one sentence.

Science episode: start from an everyday observation, explain the mechanism step by step with
analogies, give a few striking figures, bust one common misconception, and say what scientists
still do not know.

## 5. Publish

```
python3 balade.py publish episodes/<date>-livre.md episodes/<date>-science.md
```

This renders both mp3s and force-pushes the `gh-pages` branch with the RSS feed. If it fails,
stop and report the exact error: do not commit the scripts.

## 6. Record

Check the two lines you used (`- [x]`) in `books.md` and `topics.md`, then commit the two scripts
and the two lists with message `Episodes <date>: <book title> / <topic>` and push to `main`.
