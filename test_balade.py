import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import balade

SCRIPT = """# Les abeilles dansent
> Comment une abeille indique le chemin des fleurs.

PAUL: Bonjour Lola.
LOLA: Bonjour Paul !
Tu vas me parler des abeilles ?
PAUL: Oui : de leur danse.
"""


class ParseTest(unittest.TestCase):
    def test_title_description_and_turns(self):
        title, description, turns = balade.parse(SCRIPT)
        self.assertEqual(title, "Les abeilles dansent")
        self.assertEqual(description, "Comment une abeille indique le chemin des fleurs.")
        self.assertEqual(turns, [("PAUL", "Bonjour Lola."),
                                 ("LOLA", "Bonjour Paul ! Tu vas me parler des abeilles ?"),
                                 ("PAUL", "Oui : de leur danse.")])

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
                (scripts / f"{stem}.md").write_text("# t\nPAUL: a\n")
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
                (scripts / f"{stem}.md").write_text(f"# {title}\n> Résumé\nPAUL: Salut.\n")
                (site / "episodes" / f"{stem}.mp3").write_bytes(b"x" * 10)
            with mock.patch.object(balade, "EPISODES", scripts):
                channel = ET.fromstring(balade.feed(site)).find("channel")
        items = channel.findall("item")
        self.assertEqual([i.findtext("title") for i in items], ["Science", "Livre & idées"])
        self.assertEqual(items[0].find("enclosure").get("length"), "10")
        self.assertTrue(items[0].find("enclosure").get("url").endswith("/episodes/2026-12-08-science.mp3"))


if __name__ == "__main__":
    unittest.main()
