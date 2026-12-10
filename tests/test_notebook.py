import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from codename_dolly.widgets.markdown import Markdown
from codename_dolly.widgets.panel import Panel
from codename_dolly.widgets.text_area import TextArea
from textual.widgets import DataTable, Footer, Input
from textual.widgets._footer import FooterKey

from codename_hamm import config
from codename_hamm.internal.notebook import Notebook


class TestNotebook(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.notes_dir = Path(self.temp_dir.name)
        self.path_patch = patch.object(config, "PATH", self.notes_dir)
        self.path_patch.start()

        (self.notes_dir / "alpha-cat.md").write_text("first #alpha", encoding="utf-8")
        (self.notes_dir / "beta-dog.md").write_text("second #beta", encoding="utf-8")

    def tearDown(self) -> None:
        self.path_patch.stop()
        self.temp_dir.cleanup()

    async def test_mount_search_enter_highlights_first_and_select_focuses_text(
        self,
    ) -> None:
        app = Notebook()
        async with app.run_test(size=(80, 24)) as pilot:
            await pilot.pause()
            table = app.query_one("#notes", DataTable)
            search_input = app.query_one("#search", Input)
            text_area = app.query_one("#text", TextArea)
            app.query_one(Footer)

            self.assertEqual(app.screen.border_title, "hamm · 2 notes")
            self.assertEqual(app.focused, table)
            self.assertEqual(table.row_count, 2)
            self.assertEqual(
                [col.label.plain for col in table.columns.values()],
                ["name", "content", "tags", "updated_at"],
            )
            self.assertEqual(search_input.outer_size.height, 3)
            self.assertEqual(search_input.size.height, 1)
            self.assertEqual(app.query_one("#notes-panel", Panel).border_title, "Notes")
            self.assertEqual(app.query_one("#text-panel", Panel).border_title, "Text")
            self.assertIn(text_area.text, ("first #alpha", "second #beta"))

            await pilot.press("ctrl+s")
            self.assertEqual(app.focused, search_input)

            await pilot.press("a", "l", "p", "h", "a", "enter")
            await pilot.pause()
            self.assertEqual(table.row_count, 1)
            self.assertEqual(table.cursor_row, 0)
            self.assertEqual(app.focused, table)
            self.assertEqual(text_area.text, "first #alpha")
            self.assertEqual(app.screen.border_title, "hamm · 1 note")

            await pilot.press("enter")
            await pilot.pause()
            self.assertEqual(app.focused, text_area)

            await pilot.press("ctrl+q")
            self.assertFalse(app.is_running)

    async def test_add_shortcut_creates_timestamp_note(self) -> None:
        app = Notebook()
        async with app.run_test(size=(80, 24)) as pilot:
            table = app.query_one("#notes", DataTable)
            text_area = app.query_one("#text", TextArea)

            await pilot.press("ctrl+a")
            await pilot.pause()
            self.assertEqual(table.row_count, 3)
            md_files = list(self.notes_dir.glob("20*.md"))
            self.assertEqual(len(md_files), 1)
            self.assertRegex(md_files[0].stem, r"^\d{8}-\d{6}-[A-Z][a-z]{2}$")
            self.assertEqual(app.focused, text_area)
            self.assertIsNotNone(app._current_note)
            assert app._current_note is not None
            self.assertEqual(app._current_note.name, md_files[0].stem)

    async def test_global_shortcuts_work_while_search_focused(self) -> None:
        app = Notebook()
        async with app.run_test(size=(80, 24)) as pilot:
            table = app.query_one("#notes", DataTable)
            search_input = app.query_one("#search", Input)

            await pilot.press("ctrl+s")
            self.assertEqual(app.focused, search_input)

            await pilot.press("ctrl+a")
            await pilot.pause()
            self.assertEqual(table.row_count, 3)

            await pilot.press("ctrl+q")
            self.assertFalse(app.is_running)

    async def test_small_viewport_renders_without_crashing(self) -> None:
        app = Notebook()
        async with app.run_test(size=(10, 5)) as pilot:
            await pilot.press("ctrl+q")
            self.assertFalse(app.is_running)

    async def test_footer_shortcut_order_stable_across_focus(self) -> None:
        app = Notebook()
        async with app.run_test(size=(80, 24)) as pilot:
            await pilot.pause()
            footer = app.query_one(Footer)
            expected = ["ctrl+a", "ctrl+s", "ctrl+f", "ctrl+q"]

            self.assertEqual(
                [
                    k.key
                    for k in footer.query(FooterKey)
                    if not k.has_class("-command-palette")
                ],
                expected,
            )

            await pilot.press("tab")
            self.assertEqual(
                [
                    k.key
                    for k in footer.query(FooterKey)
                    if not k.has_class("-command-palette")
                ],
                expected,
            )

            await pilot.press("tab")
            self.assertEqual(
                [
                    k.key
                    for k in footer.query(FooterKey)
                    if not k.has_class("-command-palette")
                ],
                expected,
            )

    async def test_toggle_format_and_edit_saves_note(self) -> None:
        app = Notebook()
        async with app.run_test(size=(80, 24)) as pilot:
            await pilot.pause()
            search = app.query_one("#search", Input)
            notes_panel = app.query_one("#notes-panel", Panel)
            text_panel = app.query_one("#text-panel", Panel)
            markdown = app.query_one("#markdown", Markdown)
            text_area = app.query_one("#text", TextArea)

            self.assertTrue(search.display)
            self.assertTrue(notes_panel.display)
            self.assertFalse(markdown.display)
            self.assertTrue(text_area.display)
            self.assertFalse(text_area.read_only)

            text_area.focus()
            await pilot.pause()
            current_note = app._current_note
            assert current_note is not None
            await pilot.press("end", "!")
            await pilot.pause()
            self.assertTrue(
                current_note.path.read_text(encoding="utf-8").endswith("!")
            )

            await pilot.press("ctrl+f")
            await pilot.pause()
            self.assertFalse(search.display)
            self.assertFalse(notes_panel.display)
            self.assertTrue(markdown.display)
            self.assertFalse(text_area.display)
            self.assertEqual(
                text_panel.outer_size.height, app.query_one("#content").size.height
            )

            await pilot.press("ctrl+f")
            await pilot.pause()
            self.assertTrue(search.display)
            self.assertTrue(notes_panel.display)
            self.assertFalse(markdown.display)
            self.assertTrue(text_area.display)

    async def test_sort_by_column_header_and_multi_tags(self) -> None:
        (self.notes_dir / "alpha-cat.md").write_text(
            "first #one #two", encoding="utf-8"
        )
        app = Notebook()
        async with app.run_test(size=(100, 24)) as pilot:
            await pilot.pause()
            table = app.query_one("#notes", DataTable)
            name_col = list(table.columns)[0]
            tags_col = list(table.columns)[2]

            self.assertEqual(table.get_cell("alpha-cat", tags_col), "one, two")

            name_label = table.columns[name_col].label
            table.post_message(
                DataTable.HeaderSelected(table, name_col, 0, name_label)
            )
            await pilot.pause()
            ordered = [row.key.value for row in table.ordered_rows]
            self.assertEqual(ordered, ["alpha-cat", "beta-dog"])

            table.post_message(
                DataTable.HeaderSelected(table, name_col, 0, name_label)
            )
            await pilot.pause()
            ordered_desc = [row.key.value for row in table.ordered_rows]
            self.assertEqual(ordered_desc, ["beta-dog", "alpha-cat"])
            self.assertIsNotNone(app._current_note)
            assert app._current_note is not None
            self.assertEqual(app._current_note.name, "beta-dog")


if __name__ == "__main__":
    unittest.main()
