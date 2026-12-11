from fed_dictate.config import DEFAULT_DICTIONARY
from fed_dictate.texttools import apply_dictionary, clean_transcript


def test_dictionary_replaces_known_names():
    text = "git fed built this for fed promptly and muse three"
    assert apply_dictionary(text, DEFAULT_DICTIONARY) == "Git-FED built this for FedPromptly and Muse3"


def test_clean_transcript_spacing_and_capitalization():
    assert clean_transcript("  hello   world . this works ", {}) == "Hello world. This works"


def test_clean_transcript_applies_dictionary():
    assert clean_transcript("desktop buddy three is running", DEFAULT_DICTIONARY) == "Desktop Buddy 3 is running"
