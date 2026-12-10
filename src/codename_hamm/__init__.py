from typing import Annotated

import typer

from codename_hamm.cmd.add import add
from codename_hamm.cmd.search import search
from codename_hamm.cmd.ui import ui

app = typer.Typer(name="hamm", no_args_is_help=True)


@app.command(name="ui", help="Open the interactive notebook UI")
def ui_command() -> None:
    try:
        ui()
    except OSError as error:
        typer.echo(f"hamm: {error}", err=True)
        raise typer.Exit(code=1) from None


@app.command(name="add", help="Create a new note")
def add_command(
    tags: Annotated[
        list[str] | None, typer.Argument(help="Optional tags for the note")
    ] = None,
) -> None:
    note = add(tags=tags)
    typer.echo(note.name)


@app.command(name="search", help="Search notes by name or content")
def search_command(
    query: Annotated[str, typer.Argument(help="Search text or glob")] = "",
) -> None:
    for note in search(query):
        typer.echo(note.name)


def main() -> None:
    app()
