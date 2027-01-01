"""EasyCode parser: turns tokens into a syntax tree (AST)."""
from easycode.lexer import lex
from easycode.ast_nodes import Number, Text, Name, BinOp, Set, Say, Program

RESERVED = {
    "set", "to", "say", "ask", "into", "if", "then", "otherwise", "end", "repeat",
    "times", "while", "for", "each", "in", "from", "define", "with", "give", "back",
    "add", "subtract", "plus", "minus", "divided", "by", "is", "greater", "less",
    "than", "at", "least", "most", "equal", "not", "and", "or", "yes", "no", "list",
    "the", "of", "note",
}


class ParseError(Exception):
    """A plain-English error found while reading the sentences."""


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ----- helpers -----
    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def at_word(self, *words):
        tok = self.peek()
        return tok.kind == "WORD" and tok.value in words

    def describe(self, tok):
        return "the end of the text" if tok.kind == "EOF" else f"'{tok.value}'"

    def error(self, tok, message):
        return ParseError(f"Line {tok.line}: {message}")

    def expect_word(self, word, after):
        tok = self.peek()
        if not self.at_word(word):
            raise self.error(tok, f"after {after} I expected the word '{word}' but found {self.describe(tok)}.")
        return self.advance()

    def expect_dot(self):
        tok = self.peek()
        if tok.kind != "DOT":
            raise self.error(tok, "every sentence must end with a full stop.")
        self.advance()

    # ----- program and statements -----
    def program(self):
        statements = []
        while self.peek().kind != "EOF":
            statements.append(self.statement())
        return Program(statements)

    def statement(self):
        if self.at_word("set"):
            return self.set_statement()
        if self.at_word("say"):
            return self.say_statement()
        tok = self.peek()
        raise self.error(tok, f"a sentence cannot start with {self.describe(tok)}. Try Set or Say.")

    def set_statement(self):
        self.advance()  # Set
        name = self.name("Set")
        self.expect_word("to", f"'Set {name}'")
        value = self.expression()
        self.expect_dot()
        return Set(name, value)

    def say_statement(self):
        self.advance()  # Say
        value = self.expression()
        self.expect_dot()
        return Say(value)

    # ----- names and expressions -----
    def name(self, after):
        words = []
        while self.peek().kind == "WORD" and self.peek().value not in RESERVED:
            words.append(self.advance().value)
        if not words:
            tok = self.peek()
            raise self.error(tok, f"I expected a name after '{after}' but found {self.describe(tok)}.")
        return " ".join(words)

    def expression(self):          # plus and minus: lowest priority
        node = self.term()
        while self.at_word("plus", "minus"):
            op = "+" if self.advance().value == "plus" else "-"
            node = BinOp(op, node, self.term())
        return node

    def term(self):                # times and divided by: higher priority
        node = self.factor()
        while self.at_word("times", "divided"):
            if self.advance().value == "times":
                op = "*"
            else:
                self.expect_word("by", "'divided'")
                op = "/"
            node = BinOp(op, node, self.factor())
        return node

    def factor(self):
        tok = self.peek()
        if tok.kind == "NUMBER":
            return Number(self.advance().value)
        if tok.kind == "TEXT":
            return Text(self.advance().value)
        if tok.kind == "WORD" and tok.value not in RESERVED:
            return Name(self.name("here"))
        raise self.error(tok, f"I expected a number, text or a name here but found {self.describe(tok)}.")


def parse(source):
    return Parser(lex(source)).program()
