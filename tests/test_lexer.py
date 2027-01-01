import pytest
from easycode.lexer import lex, LexError


def kinds(source):
    return [t.kind for t in lex(source)]


def values(source):
    return [t.value for t in lex(source)]


def test_set_statement():
    assert kinds("Set x to 5.") == ["WORD", "WORD", "WORD", "NUMBER", "DOT", "EOF"]
    assert values("Set x to 5.") == ["set", "x", "to", 5, ".", None]


def test_say_text():
    assert values('Say "Hello there".') == ["say", "Hello there", ".", None]
    assert kinds('Say "Hello there".') == ["WORD", "TEXT", "DOT", "EOF"]


def test_decimal_number():
    assert values("Set price to 99.5.") == ["set", "price", "to", 99.5, ".", None]


def test_words_are_lowercased():
    assert values("SET Total TO 1.") == ["set", "total", "to", 1, ".", None]


def test_comma_in_list():
    assert kinds("the list 1, 2, 3") == ["WORD", "WORD", "NUMBER", "COMMA", "NUMBER", "COMMA", "NUMBER", "EOF"]


def test_line_and_column():
    tokens = lex("Set x to 1.\nSay x.")
    say = tokens[5]
    assert (say.value, say.line, say.col) == ("say", 2, 1)


def test_unterminated_text():
    with pytest.raises(LexError) as err:
        lex('Say "Hello.')
    assert "Line 1" in str(err.value)
    assert "closing quote" in str(err.value)


def test_unknown_character():
    with pytest.raises(LexError) as err:
        lex("Set x to 5 @ 3.")
    assert "Line 1" in str(err.value)
    assert "@" in str(err.value)
