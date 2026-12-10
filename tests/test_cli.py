import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from codename_hamm import app, config
from codename_hamm.internal import notes


class TestCli(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.notes_dir = Path(self.temp_dir.name)
        self.path_patch = patch.object(config, "PATH", self.notes_dir)
        self.path_patch.start()
        self.runner = CliRunner()

    def tearDown(self) -> None:
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def test_add_command(self) -> None:
        orig_create = notes.create
        fixed_now = datetime(2026, 12, 9, 12, 0, 37)
        with patch(
            "codename_hamm.cmd.add.notes.create",
            side_effect=lambda tags=None: orig_create(tags=tags, now=fixed_now),
        ):
            result = self.runner.invoke(app, ["add"])

        self.assertEqual(result.exit_code, 0)
        self.assertEqual(result.stdout.strip(), "20261209-120037-Wed")
        self.assertTrue((self.notes_dir / "20261209-120037-Wed.md").is_file())

    def test_add_command_with_tags(self) -> None:
        orig_create = notes.create
        fixed_now = datetime(2026, 12, 9, 12, 0, 37)
        with patch(
            "codename_hamm.cmd.add.notes.create",
            side_effect=lambda tags=None: orig_create(tags=tags, now=fixed_now),
        ):
            result = self.runner.invoke(app, ["add", "work", "ideas"])

        self.assertEqual(result.exit_code, 0)
        content = (self.notes_dir / "20261209-120037-Wed.md").read_text(
            encoding="utf-8"
        )
        self.assertEqual(content, "#work #ideas\n\n")

    def test_open_command_removed(self) -> None:
        result = self.runner.invoke(app, ["open", "calm-bear"])
        self.assertNotEqual(result.exit_code, 0)

    def test_search_command(self) -> None:
        (self.notes_dir / "blue-jay.md").write_text("bird", encoding="utf-8")
        (self.notes_dir / "red-fox.md").write_text("mammal", encoding="utf-8")

        result = self.runner.invoke(app, ["search", "blue"])
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(result.stdout.strip(), "blue-jay")

    def test_ui_command(self) -> None:
        with patch("codename_hamm.ui") as mock_ui:
            result = self.runner.invoke(app, ["ui"])

        self.assertEqual(result.exit_code, 0)
        mock_ui.assert_called_once_with()

    def test_ui_command_reports_error(self) -> None:
        with patch(
            "codename_hamm.ui",
            side_effect=OSError("hamm ui requires an interactive terminal"),
        ):
            result = self.runner.invoke(app, ["ui"])

        self.assertEqual(result.exit_code, 1)
        self.assertIn("hamm: hamm ui requires an interactive terminal", result.output)


if __name__ == "__main__":
    unittest.main()
