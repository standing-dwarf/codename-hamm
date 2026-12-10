<p align="center">
  <img src="assets/image.png" width="800" align="center"/>
</p>

# codename-hamm

`hamm` is a small CLI and TUI for managing Markdown notes stored in `~/hamm`. It was inspired by [Notational Velocity](https://en.wikipedia.org/wiki/Notational_Velocity).

## Install

Requires Python 3.11 or later and [uv](https://docs.astral.sh/uv/). Run `make install` to install `hamm` as a uv tool. Ensure uv's executable directory is on `PATH` (`uv tool update-shell` can configure it).

## Usage

Notes are saved in `~/hamm` as timestamped Markdown files (`YYYYMMDD-HHMMSS-<Day>.md`, e.g. `20261209-134826-Wed.md`). Inline `#tag` identifiers in a note's body are automatically extracted as tags.

There are two ways to use `hamm`:
- interactive TUI
- quick CLI commands

### Interactive TUI

Run `hamm ui` to open the notebook in your terminal:
- filter notes live from the search bar (`Ctrl+S`), or press `Enter` to jump to the first match
- click column headers (`name`, `content`, `tags`, `updated_at`) to sort
- select a note to edit it in place—changes auto-save as you type
- press `Ctrl+A` to create a new note and start writing immediately
- press `Ctrl+F` to toggle full-screen rendered Markdown view

### CLI commands

Use `hamm` directly from the shell to create or find notes:
- run `hamm add` (or `hamm add work ideas`) to create a new note, optionally pre-populated with `#tags`
- run `hamm search` to list all notes sorted by most recently modified, or `hamm search <query>` to filter by name, glob pattern, or content

## Cheatsheet

| Command | Description |
| --- | --- |
| `hamm ui` | Open the interactive Textual notebook TUI (requires a TTY). Keys: `Ctrl+A` add a note, `Ctrl+S` focus search, `Ctrl+F` toggle formatted Markdown preview, `Ctrl+Q` quit. |
| `hamm add [TAGS...]` | Create a new timestamped Markdown note in `~/hamm` (optionally seeded with `#tags`) and print its name. |
| `hamm search [QUERY]` | Search notes by name, glob pattern (`*`, `?`, `[`), or content, sorted by most recently modified (lists all notes if `QUERY` is omitted). |

## Development

Run `make setup` to install development dependencies and enable the Git hooks. They lint and format Python files with Ruff and type-check the project with ty when you commit; run `uv run pre-commit run --all-files` to check tracked files manually, or `uv run --locked ty check` to run the type checker alone. The hooks may modify files, which you can review and stage before committing again.

Run the test suite with `make test`; uv will set up the project environment.
