from factory.departments import _caption_chunks


def test_caption_chunks_balance_long_phrases_without_orphaning_last_word():
    chunks = _caption_chunks("This sky island is losing its light... can one explorer save it?")
    assert chunks == [
        "This sky island is losing its light...",
        "can one explorer save it?",
    ]
    assert all(len(chunk) <= 42 for chunk in chunks)


def test_caption_chunks_keep_collectible_instruction_as_readable_phrases():
    chunks = _caption_chunks("Search the island and collect all three missing wind keys!")
    assert chunks == [
        "Search the island and collect",
        "all three missing wind keys!",
    ]
    assert all(len(chunk) <= 42 for chunk in chunks)


def test_caption_chunks_leave_short_lines_unchanged():
    assert _caption_chunks("Wake the ancient beacon!") == ["Wake the ancient beacon!"]
