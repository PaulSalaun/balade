import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import balade

SCRIPT = """# Les abeilles dansent
> Comment une abeille indique le chemin des fleurs.

HENRI: Bonjour Denise.
DENISE: Bonjour Henri !
Tu vas me parler des abeilles ?
HENRI: Oui : de leur danse.
"""


class ParseTest(unittest.TestCase):
    def test_title_description_and_turns(self):
        title, description, turns = balade.parse(SCRIPT)
        self.assertEqual(title, "Les abeilles dansent")
        self.assertEqual(description, "Comment une abeille indique le chemin des fleurs.")
        self.assertEqual(turns, [("HENRI", "Bonjour Denise."),
                                 ("DENISE", "Bonjour Henri ! Tu vas me parler des abeilles ?"),
                                 ("HENRI", "Oui : de leur danse.")])

    def test_rejects_script_without_dialogue(self):
        with self.assertRaises(ValueError):
            balade.parse("# Titre seul\n")


class FeedTest(unittest.TestCase):
    def test_lists_mp3s_newest_first_with_escaped_titles(self):
        with tempfile.TemporaryDirectory() as tmp:
            scripts, site = Path(tmp) / "scripts", Path(tmp) / "site"
            scripts.mkdir()
            (site / "episodes").mkdir(parents=True)
            for stem, title in [("2026-12-07-livre", "Livre & idées"), ("2026-12-08-science", "Science")]:
                (scripts / f"{stem}.md").write_text(f"# {title}\n> Résumé\nHENRI: Salut.\n")
                (site / "episodes" / f"{stem}.mp3").write_bytes(b"x" * 10)
            with mock.patch.object(balade, "EPISODES", scripts):
                channel = ET.fromstring(balade.feed(site)).find("channel")
        items = channel.findall("item")
        self.assertEqual([i.findtext("title") for i in items], ["Science", "Livre & idées"])
        self.assertEqual(items[0].find("enclosure").get("length"), "10")
        self.assertTrue(items[0].find("enclosure").get("url").endswith("/episodes/2026-12-08-science.mp3"))


if __name__ == "__main__":
    unittest.main()
