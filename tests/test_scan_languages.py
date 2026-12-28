from languages import ROWS
from scan_languages import SCAN_KEYS, scan_words


def test_all_language_options_have_scanner_labels():
    for language in ROWS:
        assert set(scan_words(language)) == set(SCAN_KEYS)
