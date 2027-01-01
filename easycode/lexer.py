"""EasyCode lexer: turns source text into a list of tokens."""
import re
from dataclasses import dataclass


class LexError(Exception):
    """A plain-English error found while reading the text."""


@dataclass
class Token:
    kind: str      # WORD, NUMBER, TEXT, DOT, COMMA, EOF
    value: object
    line: int
    col: int


TOKEN_SPEC = [
    ("NUMBER", r"\d+(?:\.\d+)?"),
    ("TEXT",   r'"[^"\n]*"'),
    ("BADTEXT", r'"'),               # a quote with no closing quote
    ("WORD",   r"[A-Za-z_]+"),
    ("DOT",    r"\."),
    ("COMMA",  r","),
    ("NEWLINE", r"\n"),
    ("SKIP",   r"[ \t\r]+"),
    ("BAD",    r"."),
]
MASTER = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))


def lex(source):
    tokens = []
    line, line_start = 1, 0
    for m in MASTER.finditer(source):
        kind, text = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == "NEWLINE":
            line, line_start = line + 1, m.end()
        elif kind == "SKIP":
            continue
        elif kind == "NUMBER":
            value = float(text) if "." in text else int(text)
            tokens.append(Token("NUMBER", value, line, col))
        elif kind == "TEXT":
            tokens.append(Token("TEXT", text[1:-1], line, col))
        elif kind == "WORD":
            tokens.append(Token("WORD", text.lower(), line, col))
        elif kind in ("DOT", "COMMA"):
            tokens.append(Token(kind, text, line, col))
        elif kind == "BADTEXT":
            raise LexError(f"Line {line}: this text has no closing quote. Add a \" at the end.")
        else:
            raise LexError(f"Line {line}: I don't understand the character '{text}'.")
    tokens.append(Token("EOF", None, line, len(source) - line_start + 1))
    return tokens
