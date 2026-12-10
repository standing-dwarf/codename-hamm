from codename_hamm.internal import notes
from codename_hamm.internal.notes import Note


def add(tags: list[str] | None = None) -> Note:
    return notes.create(tags=tags)
