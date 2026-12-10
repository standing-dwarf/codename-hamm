from codename_dolly.app import FramedApp
from codename_dolly.widgets.markdown import Markdown
from codename_dolly.widgets.panel import Panel
from codename_dolly.widgets.search_list import SearchInput
from codename_dolly.widgets.text_area import TextArea
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.widgets import DataTable, Footer, Input
from textual.widgets.data_table import ColumnKey

from codename_hamm.internal import notes
from codename_hamm.internal.notes import Note


class Notebook(FramedApp):
    CSS = """
    #content {
        height: 1fr;
    }
    #notes-panel {
        height: 4fr;
    }
    #notes {
        height: 1fr;
    }
    #text-panel {
        height: 5fr;
    }
    #text,
    #markdown {
        height: 1fr;
    }
    """

    BINDINGS = [
        Binding("ctrl+a", "add_note", "Add", priority=True),
        Binding("ctrl+s", "focus_search", "Search", priority=True),
        Binding("ctrl+f", "toggle_format", "Format", priority=True),
        Binding("ctrl+q", "quit", "Quit", priority=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._notes: list[Note] = []
        self._notes_by_name: dict[str, Note] = {}
        self._current_note: Note | None = None
        self._loading_note = False
        self._formatted = False
        self._sort_column: ColumnKey | None = None
        self._sort_reverse = False

    def compose(self) -> ComposeResult:
        with Vertical(id="content"):
            yield SearchInput(placeholder="Search notes...", title="Search", id="search")
            with Panel(title="Notes", id="notes-panel"):
                yield DataTable(id="notes", cursor_type="row")
            with Panel(title="Text", id="text-panel"):
                yield Markdown(id="markdown")
                yield TextArea(id="text")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#notes", DataTable)
        table.add_column("name")
        table.add_column("content", width=32)
        table.add_column("tags", width=20)
        table.add_column("updated_at")
        self._apply_format()
        self._refresh_notes()
        table.focus()

    def on_input_changed(self, event: Input.Changed) -> None:
        self._refresh_notes(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if not self._notes:
            return
        table = self.query_one("#notes", DataTable)
        table.move_cursor(row=0)
        table.focus()
        self._show_note(0)

    def on_text_area_changed(self, event: TextArea.Changed) -> None:
        if self._loading_note or self._current_note is None:
            return
        self._current_note.path.write_text(event.text_area.text, encoding="utf-8")
        table = self.query_one("#notes", DataTable)
        if self._current_note.name in table.rows:
            columns = list(table.columns)
            table.update_cell(
                self._current_note.name,
                columns[1],
                self._current_note.preview,
            )
            table.update_cell(
                self._current_note.name,
                columns[2],
                ", ".join(self._current_note.tags),
            )
            table.update_cell(
                self._current_note.name,
                columns[3],
                self._current_note.updated_at,
                update_width=True,
            )

    def on_data_table_header_selected(
        self, event: DataTable.HeaderSelected
    ) -> None:
        if self._sort_column == event.column_key:
            self._sort_reverse = not self._sort_reverse
        else:
            self._sort_column = event.column_key
            self._sort_reverse = False
        table = self.query_one("#notes", DataTable)
        table.sort(event.column_key, reverse=self._sort_reverse)
        if self._notes:
            table.move_cursor(row=0)
            self._show_note(0)

    def on_data_table_row_highlighted(
        self, event: DataTable.RowHighlighted
    ) -> None:
        self._show_note(event.cursor_row)

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self._show_note(event.cursor_row)
        if self._formatted:
            self.query_one("#markdown", Markdown).focus()
        else:
            self.query_one("#text", TextArea).focus()

    def action_add_note(self) -> None:
        note = notes.create()
        search_input = self.query_one("#search", Input)
        if search_input.value:
            search_input.value = ""
        self._refresh_notes()
        table = self.query_one("#notes", DataTable)
        for index, item in enumerate(self._notes):
            if item.path == note.path:
                table.move_cursor(row=index)
                self._show_note(index)
                break
        if self._formatted:
            self._formatted = False
            self._apply_format()
        self.query_one("#text", TextArea).focus()

    def action_focus_search(self) -> None:
        self.query_one("#search", Input).focus()

    def action_toggle_format(self) -> None:
        self._formatted = not self._formatted
        if self._formatted:
            text = self.query_one("#text", TextArea).text
            self.query_one("#markdown", Markdown).set_text(text)
        self._apply_format()
        if self._formatted:
            self.query_one("#markdown", Markdown).focus()
        else:
            self.query_one("#text", TextArea).focus()

    def _apply_format(self) -> None:
        self.query_one("#search", SearchInput).display = not self._formatted
        self.query_one("#notes-panel", Panel).display = not self._formatted
        self.query_one("#markdown", Markdown).display = self._formatted
        self.query_one("#text", TextArea).display = not self._formatted

    def _refresh_notes(self, query: str = "") -> None:
        self._notes = notes.search(query)
        self._notes_by_name = {note.name: note for note in self._notes}
        count = len(self._notes)
        label = "note" if count == 1 else "notes"
        self.set_frame_title("hamm", f"{count} {label}")
        table = self.query_one("#notes", DataTable)
        table.clear()
        for note in self._notes:
            table.add_row(
                note.name,
                note.preview,
                ", ".join(note.tags),
                note.updated_at,
                key=note.name,
            )
        if self._sort_column is not None and self._sort_column in table.columns:
            table.sort(self._sort_column, reverse=self._sort_reverse)
        if self._notes:
            table.move_cursor(row=0)
            self._show_note(0)
        else:
            self._show_note(None)

    def _show_note(self, index: int | None) -> None:
        text_area = self.query_one("#text", TextArea)
        markdown = self.query_one("#markdown", Markdown)
        table = self.query_one("#notes", DataTable)
        if index is None or not (0 <= index < table.row_count):
            self._current_note = None
            self._loading_note = True
            text_area.set_text("")
            markdown.set_text("")
            self._loading_note = False
            return
        row_key = table.ordered_rows[index].key.value
        note = self._notes_by_name.get(str(row_key))
        if note is None:
            return
        self._current_note = note
        content = note.content
        self._loading_note = True
        text_area.set_text(content)
        markdown.set_text(content)
        self._loading_note = False
