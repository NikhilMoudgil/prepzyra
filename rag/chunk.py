"""Split page text into searchable chunks.

Chunks never cross a page boundary, so every citation points to one page.
Each chunk keeps the page it came from, and chunks are numbered in order
across the whole document.
"""

from dataclasses import dataclass

from pipeline.extract import PageText

CHUNK_SIZE = 800  # characters
OVERLAP = 100  # characters shared between neighbouring chunks


@dataclass(frozen=True)
class Chunk:
    chunk_index: int  # 0-based, in document order
    page_start: int  # 1-based
    page_end: int  # 1-based, same as page_start for now
    content: str


def chunk_pages(
    pages: list[PageText], size: int = CHUNK_SIZE, overlap: int = OVERLAP
) -> list[Chunk]:
    """Turn extracted pages into chunks ready for embedding."""
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be zero or more, and smaller than size")

    chunks: list[Chunk] = []
    for page in pages:
        # Collapse line breaks and repeated spaces, so chunk sizes are predictable.
        text = " ".join(page.text.split())
        for piece in _split_text(text, size, overlap):
            chunks.append(
                Chunk(
                    chunk_index=len(chunks),
                    page_start=page.page_number,
                    page_end=page.page_number,
                    content=piece,
                )
            )
    return chunks


def _split_text(text: str, size: int, overlap: int) -> list[str]:
    """Split one page's text into pieces, preferring to break at spaces."""
    pieces: list[str] = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))

        # Break at the last space in the window, unless that leaves a very short piece.
        if end < len(text):
            space = text.rfind(" ", start, end)
            if space > start + size // 2:
                end = space

        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)

        if end >= len(text):
            break

        # Start the next piece `overlap` characters back, at a word boundary.
        next_start = end - overlap
        space = text.find(" ", next_start, end)
        if space != -1:
            next_start = space + 1

        # Always move forward, so the loop cannot get stuck.
        start = max(next_start, start + 1)

    return pieces
