import unittest
from unittest.mock import patch

from codename_hamm.cmd.ui import ui


class TestUiCommand(unittest.TestCase):
    def test_ui_requires_an_interactive_terminal(self) -> None:
        for stdin_tty, stdout_tty in ((False, True), (True, False)):
            with (
                self.subTest(stdin_tty=stdin_tty, stdout_tty=stdout_tty),
                patch(
                    "codename_hamm.cmd.ui.sys.stdin.isatty",
                    return_value=stdin_tty,
                ),
                patch(
                    "codename_hamm.cmd.ui.sys.stdout.isatty",
                    return_value=stdout_tty,
                ),
                patch("codename_hamm.cmd.ui.Notebook") as notebook_cls,
                self.assertRaisesRegex(OSError, "requires an interactive terminal"),
            ):
                ui()
            notebook_cls.assert_not_called()

    def test_ui_runs_notebook(self) -> None:
        with (
            patch("codename_hamm.cmd.ui.sys.stdin.isatty", return_value=True),
            patch("codename_hamm.cmd.ui.sys.stdout.isatty", return_value=True),
            patch("codename_hamm.cmd.ui.Notebook") as notebook_cls,
        ):
            ui()

        notebook_cls.assert_called_once_with()
        notebook_cls.return_value.run.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
