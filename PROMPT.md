# Evening run

You write tomorrow's two episodes of "Balade", a private French podcast that Paul listens to on his
weekday walks in New Zealand: the book episode on the way to work (7:30), the topic episode on the
way home (17:00). You only write the scripts and push them to `main`; Paul's Mac renders the audio
later that evening with the hosts' cloned voices.

## 1. Pick the subjects

- Date: tomorrow in Pacific/Auckland (`TZ=Pacific/Auckland date -v+1d +%F 2>/dev/null || TZ=Pacific/Auckland date -d tomorrow +%F`).
  If `episodes/<date>-livre.md` already exists, stop without changing anything.
- Book: the first unchecked line (`- [ ]`) of `books.md`.
- Māori word: the first unchecked line of `maori.md`; the two checked lines just above it are the
  words to revise.
- Topic: the first unchecked line of `topics.md`.

## 2. Research

Use WebSearch (WebFetch is blocked for most sites) to check the book's real key ideas and
best-known examples, the Māori word's meaning, pronunciation and usage, and the topic's mechanisms,
figures and, for farming topics, how it is done in New Zealand, in France and elsewhere. Use only facts you could
confirm. If you are unsure of a detail, leave it out rather than invent it.

## 3. Write the two scripts

Files: `episodes/<date>-livre.md` and `episodes/<date>-science.md`. Format, exactly:

```
# <episode title>
> <one-sentence description>

JOE: ...
PIPER: ...
```

Every spoken line starts with `JOE:` or `PIPER:`. Nothing else is read aloud, so: no markdown,
no bullet points, no stage directions, no emojis, no URLs; write numbers the way they are said
when it helps ("trois cents millions"). Use French words, except: a book's English title, said
once, and the English term New Zealand farmers actually use, said once after the French one
("le paddock", "le sharemilker").

### The hosts, and how they talk

Joe and Piper are two friends around thirty with their own podcast. They are not a lecturer and
a prompter: they are two people with opinions having a real conversation, and the listener
overhears it.

- Joe has prepared the subject and carries the thread, but he has opinions, doubts and personal
  stories, and he gets things wrong sometimes.
- Piper knows things too. She brings her own knowledge and experiences, disagrees when she
  disagrees, calls out an idea she finds naive or a statistic she finds suspicious, and makes Joe
  defend it. She is funny and a bit sarcastic. When she is convinced, she says so and builds on it.
- Both tell short personal anecdotes ("ça me rappelle mon stage dans une ferme du Waikato…"),
  react emotionally (surprise, doubt, a laugh), go on a short tangent and come back.

Forbidden, because it makes the dialogue sound recited:
- Lines whose only job is to prompt the other: "Raconte.", "Et ensuite ?", "Comment ça ?",
  "C'est quoi, le livre ?", "Bon, alors on commence ?".
- Announced structure: "idée numéro un", "passons à la deuxième partie", "première chose".
- Monologues: no turn longer than four sentences; most turns are one or two.
- Each host repeating or summarising what the other just said.
- Questions nobody would really ask, asked only to set up the next fact.

Bad (recited):

```
PIPER: Et c'est quoi, la deuxième idée ?
JOE: La deuxième idée, c'est que les habitudes se construisent par petites étapes.
PIPER: Intéressant. Tu peux me donner un exemple ?
```

Good (alive):

```
JOE: Moi, ce qui m'a scotché, c'est son truc des deux minutes. Tu veux courir ? Tu mets juste tes baskets.
PIPER: Ouais, enfin… mettre ses baskets, j'y arrive très bien. C'est sortir après qui coince.
JOE: Ha ! Mais justement, il dit que c'est ça le piège : tu vises la course, alors que…
PIPER: …alors que le vrai sujet, c'est de devenir quelqu'un qui sort. D'accord, je vois.
JOE: Voilà. Et franchement, ça a marché pour moi avec le yoga. Trois semaines.
PIPER: Trois semaines ? Je demande à voir.
```

Spoken French throughout: "bon", "en fait", "attends", "genre", "du coup", "franchement", the odd
"euh", sentences cut off, one finishing the other's sentence, a laugh ("ha !"). Open in the middle
of something, a hook from everyday life, never "Bienvenue" or a presentation of the show. They
never address the listener. End with each host saying what they will keep from the episode, in
one or two sentences, then a one-line goodbye.

Length: about 3,500 words each (20 minutes of audio).

### Morning: the book, then the Māori word

The book: the author and why the book matters, then its 4 to 6 big ideas, each with the book's own
examples or stories, argued over rather than listed; then what each host will actually try this
week. Explain in your own words; no quotation longer than one sentence.

Then, before the goodbye, about 300 words: the word of the day in Māori. Introduce it naturally
(Joe or Piper heard it at work, on the radio, on a sign). Say the word, then how to pronounce it,
spelled the French way, syllable by syllable, because the voices read French: Māori vowels sound
as in Italian or Spanish and are held longer under a macron, "wh" sounds like "f", "ng" like the
end of "parking", "r" is a light rolled r. Example: "whānau, qui se prononce « faa-naou »". Give its
meaning, one or two real situations where a Kiwi would say it, and one short sentence using it.
Then quiz each other on the two previous words. Write the word with its macrons in the script.

### Evening: the topic

For a farming topic (dairy or beef cattle), Paul wants to learn the job of a farmer: explain how
it works on a real farm, what the farmer does and decides and when in the season, the numbers that
matter (litres, kilos, hectares, days, euros or dollars), the words farmers use, the mistakes
beginners make. Start from New Zealand pasture-based farming, then compare with how it is done in
France and in at least one other country where it differs a lot (Ireland, the Netherlands, the
United States, India, Brazil…): herd size, housing or grazing, feed, costs, prices, rules, and why
each country does it its way. Joe and Piper can each defend a model.

For a general topic: start from an everyday observation, explain the mechanism step by step with
analogies, give a few striking figures, bust one common misconception, and say what is still
unknown.

## 4. Record

Check the three lines you used (`- [x]`) in `books.md`, `maori.md` and `topics.md`, then commit
the two scripts and the three lists with message `Episodes <date>: <book title> / <topic>` and push
to `main`.
