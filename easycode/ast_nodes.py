"""EasyCode syntax tree: the shapes a parsed program is made of."""
from dataclasses import dataclass, field


@dataclass
class Number:
    value: float


@dataclass
class Text:
    value: str


@dataclass
class Name:
    name: str


@dataclass
class BinOp:
    op: str          # "+", "-", "*", "/"
    left: object
    right: object


@dataclass
class Set:
    name: str
    value: object


@dataclass
class Say:
    value: object


@dataclass
class Program:
    statements: list = field(default_factory=list)