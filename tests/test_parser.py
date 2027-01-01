import pytest
from easycode.ast_nodes import Number, Text, Name, BinOp, Set, Say, Program
from easycode.parser import parse, ParseError


def test_set_number():
    assert parse("Set x to 5.") == Program([Set("x", Number(5))])


def test_say_text():
    assert parse('Say "Hello".') == Program([Say(Text("Hello"))])


def test_multi_word_name():
    assert parse("Set total days to 50.") == Program([Set("total days", Number(50))])


def test_name_in_expression():
    assert parse("Say days present.") == Program([Say(Name("days present"))])


def test_times_before_plus():
    tree = parse("Say 2 plus 3 times 4.")
    assert tree == Program([Say(BinOp("+", Number(2), BinOp("*", Number(3), Number(4))))])


def test_divided_by():
    tree = parse("Say days present divided by total days.")
    assert tree == Program([Say(BinOp("/", Name("days present"), Name("total days")))])


def test_left_to_right():
    tree = parse("Say 10 minus 3 minus 2.")
    assert tree == Program([Say(BinOp("-", BinOp("-", Number(10), Number(3)), Number(2)))])


def test_join_text_with_plus():
    tree = parse('Say "Total is " plus total.')
    assert tree == Program([Say(BinOp("+", Text("Total is "), Name("total")))])


def test_two_statements():
    tree = parse("Set x to 1.\nSay x.")
    assert tree == Program([Set("x", Number(1)), Say(Name("x"))])


def test_missing_to():
    with pytest.raises(ParseError) as err:
        parse("Set x 5.")
    assert "Line 1" in str(err.value)
    assert "'to'" in str(err.value)


def test_missing_full_stop():
    with pytest.raises(ParseError) as err:
        parse("Say 5")
    assert "full stop" in str(err.value)


def test_unknown_sentence_start():
    with pytest.raises(ParseError) as err:
        parse("Hello there.")
    assert "Line 1" in str(err.value)
    assert "Set" in str(err.value) and "Say" in str(err.value)


def test_missing_value():
    with pytest.raises(ParseError) as err:
        parse("Set x to.")
    assert "Line 1" in str(err.value)
