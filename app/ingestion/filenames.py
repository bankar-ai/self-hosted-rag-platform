"""Turn a client-supplied upload filename into a safe display label (ERP-117).

The result is only ever stored and shown. It is never used to build a filesystem path.
"""

import re
import unicodedata

MAX_FILENAME_LENGTH = 200
_FALLBACK = "upload.pdf"


def safe_filename(name: str) -> str:
    """Return the last path component of `name`, without control characters, length-capped.

    Both forward and back slashes count as separators: the client's operating system is unknown.
    Falls back to `upload.pdf` when nothing usable remains.
    """
    last = re.split(r"[/\\]", name)[-1]
    last = "".join(c for c in last if unicodedata.category(c) not in ("Cc", "Cs")).strip()
    if not last.strip("."):
        return _FALLBACK
    if len(last) <= MAX_FILENAME_LENGTH:
        return last
    suffix = last[-4:] if last.lower().endswith(".pdf") else ""
    return last[: MAX_FILENAME_LENGTH - len(suffix)] + suffix
