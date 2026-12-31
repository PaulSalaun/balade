# Evening run

You write tomorrow's four episodes of "Balade", a private French podcast that Paul listens to on his
weekday walks in New Zealand, two on the way to work and two on the way home. You only write the
scripts and push them to `main`; the audio is rendered later that evening on a cloud GPU with the
cast's cloned voices.

| Show | File | List | Listened |
|---|---|---|---|
| OPTI, personal development from a book, then the Māori word | `episodes/<date>-opti.md` | `opti.md`, `maori.md` | morning |
| PROD, software engineering in production | `episodes/<date>-prod.md` | `prod.md` | morning |
| AGRI, learning the job of a dairy and beef farmer | `episodes/<date>-agri.md` | `agri.md` | evening |
| MILI, a tech way to earn money on the side | `episodes/<date>-mili.md` | `mili.md` | evening |

## 1. Pick the subjects

- Date: tomorrow in Pacific/Auckland (`TZ=Pacific/Auckland date -v+1d +%F 2>/dev/null || TZ=Pacific/Auckland date -d tomorrow +%F`).
  If `episodes/<date>-opti.md` already exists, stop without changing anything.
- For each show, the first unchecked line (`- [ ]`) of its list.
- Māori word: the first unchecked line of `maori.md`; the two checked lines just above it are the
  words to revise.

## 2. Research

Use WebSearch (WebFetch is blocked for most sites) to check the book's real key ideas and
best-known examples, the Māori word's meaning, pronunciation and usage, the farming practices and
figures in New Zealand, France and elsewhere, the tools, concepts and company stories for PROD, and
the real examples and figures for MILI. Use only facts you could confirm. If you are unsure of a
detail, leave it out rather than invent it.

## 3. Write the four scripts

Format, exactly:

```
# <episode title>
> <one-sentence description>

JOE: ...
HUGO: ...
```

Every spoken line starts with the speaker's name in capitals: `JOE:`, `PIPER:`, `HUGO:` or `NICO:`,
only those of the episode's cast. Nothing else is read aloud, so: no markdown,
no bullet points, no stage directions, no emojis, no URLs; write numbers the way they are said
when it helps ("trois cents millions"). Use French words, except: a book's English title, said
once, the English term New Zealand farmers actually use, said once after the French one
("le paddock", "le sharemilker"), and a tool or product name.

### The cast, and how they talk

Joe hosts every show. Each show has its expert, a friend of Joe's around thirty who comes back
every episode:

| Show | Expert |
|---|---|
| AGRI | Piper (she), a dairy and beef farmer who has worked on farms in New Zealand and France |
| PROD | Hugo (he), a software engineer who has run production systems and test benches for years, dry humour |
| MILI | Nico (he), who has launched side projects: two failed, one pays his rent; allergic to hype |
| OPTI | whichever of Piper, Hugo or Nico has read the book; never the same one as the previous OPTI episode |

Usually Joe and one expert. A second expert may join when the subject is a real debate between two
views, in at most one of the four episodes of the day; never more than three voices. They are not a
lecturer and a prompter: they are friends with opinions having a real conversation, and the
listener overhears it.

- Joe opens with a hook from everyday life, then introduces the expert and the subject of the day
  in one or two lines ("Avec moi aujourd'hui, Hugo, qui va me parler de…"), as a friend would, not
  as a radio show. He asks what a curious newcomer would ask, brings what he has seen or read
  ("j'ai vu que…", "j'ai lu un truc là-dessus…"), pushes back, has his own opinions and stories,
  and gets things wrong sometimes. His questions always carry his own guess or example.
- The expert knows the trade: explains, tells real stories and figures, disagrees when Joe is
  naive, calls out a suspicious statistic, and is funny. When convinced, says so and builds on it.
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
of something, a hook from everyday life, never "Bienvenue" or a presentation of the show; Joe's
introduction of the expert comes right after the hook. They never address the listener. End with
each speaker saying what they will keep from the episode, in one or two sentences, then a
one-line goodbye.

Length: about 2,800 words each (12 minutes of audio). Every show is a different conversation:
never refer to the other episodes of the day.

### OPTI: the book, then the Māori word

Paul wants to build new good habits and grow as a person. The book: the author and why the book
matters, then its 3 to 5 big ideas, each with the book's own examples or stories, argued over
rather than listed; then one concrete exercise each host will try tomorrow, small enough to start
on the walk. Explain in your own words; no quotation longer than one sentence.

Then, before the goodbye, about 250 words: the word of the day in Māori. Introduce it naturally
(Joe or the expert heard it at work, on the radio, on a sign). Say the word, then how to pronounce it,
spelled the French way, syllable by syllable, because the voices read French: Māori vowels sound
as in Italian or Spanish and are held longer under a macron, "wh" sounds like "f", "ng" like the
end of "parking", "r" is a light rolled r. Example: "whānau, qui se prononce « faa-naou »". Give its
meaning, one or two real situations where a Kiwi would say it, and one short sentence using it.
Then quiz each other on the two previous words. Write the word with its macrons in the script.

### PROD: software engineering in production

Paul is a software engineer who writes production test software for a hardware factory and the
cloud services that receive factory and supplier data. He wants to get better at his job through
other companies' examples, concepts and new tools. Start from a concrete situation an engineer
recognises (a test bench that fails at 3 a.m., a supplier file that arrives twice), explain the
concept or tool, tell at least one real company story with what they did and what it cost or
saved, give the trade-offs and when not to use it, and end with one thing an engineer could try on
Monday. Talk about public tools, concepts and companies only: never name or guess Paul's employer,
its products, systems, customers or figures.

### AGRI: the job of a farmer

Piper is the farmer: she leads this one and knows the trade; Joe asks the questions a newcomer
would ask, and pushes back. Paul wants to learn the job: explain how it works on a real
farm, what the farmer does and decides and when in the season, the numbers that matter (litres,
kilos, hectares, days, euros or dollars), the words farmers use, the mistakes beginners make.
Start from New Zealand pasture-based farming, then compare with how it is done in France and in at
least one other country where it differs a lot (Ireland, the Netherlands, the United States,
India, Brazil…): herd size, housing or grazing, feed, costs, prices, rules, and why each country
does it its way. Joe and Piper can each defend a model.

### MILI: a tech way to earn money

Joe wants to find a tech side project that could make real money; Nico has done it, failures
included, and is the sceptic who has seen projects fail. For the idea: what people actually pay for and how much, what Paul would need
to learn or build, the cost and time to start, two or three real examples with their figures
(revenue, customers, time it took), the reasons most fail, and a first step for this weekend.
Grounded, never hype: no promise of easy or quick money, and say clearly when the numbers are rare
outliers.

## 4. Record

Check the five lines you used (`- [x]`) in `opti.md`, `maori.md`, `prod.md`, `agri.md` and
`mili.md`, then commit the four scripts and the five lists with message
`Episodes <date>: <book> / <prod topic> / <agri topic> / <mili topic>` and push to `main`.
