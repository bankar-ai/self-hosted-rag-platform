"""Document and section label put in front of a passage (ERP-138).

A passage such as "Exit load: 0.50% ..." rarely says which document it comes from, so similar
documents (three fund factsheets) get mixed up. The label is built from data already stored with
each chunk and is applied when embedding, reranking and prompting; the stored text is never changed.
"""

import re
from pathlib import PurePath

MAX_HEADER_CHARS = 200
_WHITESPACE = re.compile(r"\s+")


def _one_line(value: str) -> str:
    return _WHITESPACE.sub(" ", value).strip()


def passage_header(source_filename: str, section_path: list[str]) -> str:
    """Return `Document: <name> | Section: <a > b>` on one line, at most `MAX_HEADER_CHARS` long.

    The document name is the filename without its extension. The section part is omitted when the
    chunk has no headings. Line breaks and runs of whitespace (the filename is user-supplied) are
    collapsed so the label cannot add lines to a prompt.
    """
    header = f"Document: {_one_line(PurePath(_one_line(source_filename)).stem)}"
    section = _one_line(" > ".join(section_path))
    if section:
        header += f" | Section: {section}"
    if len(header) > MAX_HEADER_CHARS:
        header = header[: MAX_HEADER_CHARS - 3].rstrip() + "..."
    return header


def passage_with_context(source_filename: str, section_path: list[str], text: str) -> str:
    """Return `text` with its `passage_header` on the line above."""
    return f"{passage_header(source_filename, section_path)}\n{text}"
