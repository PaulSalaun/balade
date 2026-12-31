import os
import email.utils
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import balade

SCRIPT = """# Les abeilles dansent
> Comment une abeille indique le chemin des fleurs.

JOE: Bonjour Piper.
PIPER: Bonjour Joe !
Tu vas me parler des abeilles ?
JOE: Oui : de leur danse.
"""


class ParseTest(unittest.TestCase):
    def test_title_description_and_turns(self):
        title, description, turns = balade.parse(SCRIPT)
        self.assertEqual(title, "Les abeilles dansent")
        self.assertEqual(description, "Comment une abeille indique le chemin des fleurs.")
        self.assertEqual(turns, [("JOE", "Bonjour Piper."),
                                 ("PIPER", "Bonjour Joe ! Tu vas me parler des abeilles ?"),
                                 ("JOE", "Oui : de leur danse.")])

    def test_every_cast_member_speaks_with_a_voice(self):
        _, _, turns = balade.parse("# T\n\nJOE: Salut Hugo.\nHUGO: Salut.\nNICO: Et moi ?\n")
        self.assertEqual([speaker for speaker, _ in turns], ["JOE", "HUGO", "NICO"])
        self.assertTrue(all(balade.CAST[speaker] for speaker, _ in turns))

    def test_rejects_script_without_dialogue(self):
        with self.assertRaises(ValueError):
            balade.parse("# Titre seul\n")


class ChunksTest(unittest.TestCase):
    def test_keeps_sentences_whole_and_pieces_short(self):
        text = " ".join(f"Phrase numéro {i} avec quelques mots de plus." for i in range(30))
        pieces = balade.chunks(text)
        self.assertEqual(" ".join(pieces), text)
        self.assertTrue(all(p.endswith(".") and len(p) < balade.CHUNK for p in pieces))


class PendingTest(unittest.TestCase):
    def test_recent_scripts_without_mp3(self):
        from datetime import date
        with tempfile.TemporaryDirectory() as tmp:
            scripts, site = Path(tmp) / "scripts", Path(tmp) / "site"
            (site / "episodes").mkdir(parents=True)
            scripts.mkdir()
            for stem in ("2026-12-01-livre", "2026-12-07-livre", "2026-12-08-livre", "2026-12-08-science"):
                (scripts / f"{stem}.md").write_text("# t\nJOE: a\n")
            (site / "episodes" / "2026-12-07-livre.mp3").write_bytes(b"x")
            with mock.patch.object(balade, "EPISODES", scripts):
                names = [p.stem for p in balade.pending(site, date(2026, 12, 7))]
        self.assertEqual(names, ["2026-12-08-livre", "2026-12-08-science"])


class FeedTest(unittest.TestCase):
    def test_lists_mp3s_newest_first_with_escaped_titles(self):
        with tempfile.TemporaryDirectory() as tmp:
            scripts, site = Path(tmp) / "scripts", Path(tmp) / "site"
            scripts.mkdir()
            (site / "episodes").mkdir(parents=True)
            for stem, title in [("2026-12-07-livre", "Livre & idées"), ("2026-12-08-science", "Science")]:
                (scripts / f"{stem}.md").write_text(f"# {title}\n> Résumé\nJOE: Salut.\n")
                (site / "episodes" / f"{stem}.mp3").write_bytes(b"x" * 10)
            with mock.patch.object(balade, "EPISODES", scripts):
                channel = ET.fromstring(balade.feed(site)).find("channel")
        items = channel.findall("item")
        self.assertEqual([i.findtext("title") for i in items], ["Crep - Science", "Aub - Livre & idées"])
        self.assertEqual(items[0].find("enclosure").get("length"), "10")
        self.assertTrue(items[0].find("enclosure").get("url").endswith("/episodes/2026-12-08-science.mp3"))


    def test_shows_of_a_day_in_listening_order_with_prefixes(self):
        with tempfile.TemporaryDirectory() as tmp:
            scripts, site = Path(tmp) / "scripts", Path(tmp) / "site"
            scripts.mkdir()
            (site / "episodes").mkdir(parents=True)
            for show in ["mili", "agri", "prod", "opti"]:
                (scripts / f"2026-12-31-{show}.md").write_text(f"# {show}\nJOE: Salut.\n")
                (site / "episodes" / f"2026-12-31-{show}.mp3").write_bytes(b"x")
            with mock.patch.object(balade, "EPISODES", scripts):
                items = ET.fromstring(balade.feed(site)).find("channel").findall("item")
        self.assertEqual([i.findtext("title") for i in items], ["OPTI - opti", "PROD - prod", "AGRI - agri", "MILI - mili"])
        dates = [email.utils.parsedate_to_datetime(i.findtext("pubDate")) for i in items]
        self.assertEqual(dates, sorted(dates, reverse=True))


if __name__ == "__main__":
    unittest.main()


class CachedRenderTest(unittest.TestCase):
    def test_reuses_audio_until_the_script_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "2026-12-05-livre.md"
            script.write_text(SCRIPT)
            fake = mock.Mock(side_effect=lambda s, out: out.write_bytes(b"mp3"))
            with mock.patch.object(balade, "BUILD", Path(tmp)), mock.patch.object(balade, "render", fake):
                balade.cached_render(script)
                balade.cached_render(script)
                self.assertEqual(fake.call_count, 1)
                script.write_text(SCRIPT + "PIPER: Encore.\n")
                out = Path(tmp) / "2026-12-05-livre.mp3"
                os.utime(script, (out.stat().st_mtime + 1,) * 2)
                balade.cached_render(script)
                self.assertEqual(fake.call_count, 2)
