from codename_hamm.internal import notes
from codename_hamm.internal.notes import Note


def search(query: str = "") -> list[Note]:
    return notes.search(query)
