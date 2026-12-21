import pytest

from pipeline.extract import PageText
from rag.chunk import CHUNK_SIZE, chunk_pages


def long_text(words=600):
    """Return text of numbered words, so word boundaries are easy to check."""
    return " ".join(f"word{i}" for i in range(words))


def test_short_page_becomes_one_chunk_with_its_page_number():
    chunks = chunk_pages([PageText(3, "Binary search needs sorted data.")])

    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0
    assert chunks[0].page_start == 3
    assert chunks[0].page_end == 3
    assert chunks[0].content == "Binary search needs sorted data."


def test_long_page_is_split_and_no_chunk_is_too_long():
    chunks = chunk_pages([PageText(1, long_text())])

    assert len(chunks) > 1
    assert all(len(c.content) <= CHUNK_SIZE for c in chunks)
    assert all(c.page_start == 1 and c.page_end == 1 for c in chunks)


def test_chunks_do_not_cut_words_in_half():
    chunks = chunk_pages([PageText(1, long_text())])
    valid_words = {f"word{i}" for i in range(600)}

    for chunk in chunks:
        for word in chunk.content.split():
            assert word in valid_words, f"broken word: {word!r}"


def test_neighbouring_chunks_overlap():
    chunks = chunk_pages([PageText(1, long_text())])

    # The last few words of one chunk should appear at the start of the next.
    last_words = chunks[0].content.split()[-3:]
    next_words = chunks[1].content.split()
    assert any(word in next_words for word in last_words)


def test_chunk_indexes_run_in_order_across_pages():
    pages = [PageText(1, "First page text."), PageText(2, long_text())]

    chunks = chunk_pages(pages)

    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))
    assert chunks[0].page_start == 1
    assert chunks[1].page_start == 2


def test_empty_and_blank_pages_produce_no_chunks():
    pages = [PageText(1, ""), PageText(2, "   \n  "), PageText(3, "Real content.")]

    chunks = chunk_pages(pages)

    assert len(chunks) == 1
    assert chunks[0].page_start == 3


def test_invalid_overlap_is_rejected():
    with pytest.raises(ValueError):
        chunk_pages([PageText(1, "text")], size=100, overlap=100)
