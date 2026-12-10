import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from codename_hamm import config
from codename_hamm.internal import notes


class TestNotes(unittest.TestCase):
    def setUp(self) -> None:
        self.default_path = config.PATH
        self.temp_dir = tempfile.TemporaryDirectory()
        self.notes_dir = Path(self.temp_dir.name)
        self.path_patch = patch.object(config, "PATH", self.notes_dir)
        self.path_patch.start()

    def tearDown(self) -> None:
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_default_path_is_hamm(self) -> None:
        self.assertEqual(self.default_path, Path.home() / "hamm")

    def test_create_without_tags_uses_timestamp_name_and_no_frontmatter(self) -> None:
        now = datetime(2026, 12, 9, 12, 0, 37)
        note = notes.create(now=now)

        self.assertEqual(note.name, "20261209-120037-Wed")
        self.assertEqual(note.path, self.notes_dir / "20261209-120037-Wed.md")
        self.assertEqual(note.content, "")

    def test_create_with_tags(self) -> None:
        now = datetime(2026, 12, 9, 12, 0, 37)
        note = notes.create(tags=["work", "#ideas"], now=now)

        self.assertEqual(note.content, "#work #ideas\n\n")
        self.assertEqual(note.tags, ["work", "ideas"])

    def test_create_advances_to_next_second_on_collision(self) -> None:
        now = datetime(2026, 12, 9, 12, 0, 37)
        (self.notes_dir / "20261209-120037-Wed.md").write_text(
            "existing", encoding="utf-8"
        )
        note = notes.create(now=now)

        self.assertEqual(note.name, "20261209-120038-Wed")

    def test_extract_tags_and_metadata(self) -> None:
        text = (
            "# Heading\n"
            "## Subheading\n"
            "Note with #work, #hamm, #work and https://example.com/#frag #123\n"
        )
        path = self.notes_dir / "sample.md"
        path.write_text(text, encoding="utf-8")
        note = notes.Note(path)

        self.assertEqual(note.tags, ["work", "hamm"])
        self.assertRegex(note.updated_at, r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
        self.assertTrue(note.preview.startswith("# Heading"))

    def test_search(self) -> None:
        (self.notes_dir / "alpha-one.md").write_text("first note", encoding="utf-8")
        (self.notes_dir / "beta-two.md").write_text(
            "contains secret keyword", encoding="utf-8"
        )

        self.assertEqual(len(notes.search()), 2)
        self.assertEqual([n.name for n in notes.search("alpha")], ["alpha-one"])
        self.assertEqual([n.name for n in notes.search("alpha-*")], ["alpha-one"])
        self.assertEqual([n.name for n in notes.search("secret")], ["beta-two"])


if __name__ == "__main__":
    unittest.main()
