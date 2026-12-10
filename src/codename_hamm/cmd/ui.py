import sys

from codename_dolly.app import require_tty

from codename_hamm.internal.notebook import Notebook


def ui() -> None:
    require_tty("hamm ui", stdin=sys.stdin, stdout=sys.stdout)
    Notebook().run()
