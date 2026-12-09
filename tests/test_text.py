from bonham_keel.text import clean_text


def test_clean_text_keeps_ordinary_text_and_whitespace():
    text = "Résumé\tline\r\nnext 日本語 😀"
    assert clean_text(text) == text


def test_clean_text_turns_vertical_tab_and_form_feed_into_line_breaks():
    assert clean_text("a\x0bb\x0cc") == "a\nb\nc"


def test_clean_text_removes_what_xml_forbids():
    controls = "".join(chr(c) for c in [*range(0x00, 0x09), *range(0x0E, 0x20)])
    assert clean_text(f"a{controls}b￾￿c\ud800d\udfffe") == "abcde"


def test_clean_text_keeps_the_neighbours_of_what_it_removes():
    assert clean_text("�\U00010000\x7f") == "�\U00010000\x7f"
