"""Jack tokenizer — Nand2Tetris Projects 10/11.

Breaks a Jack source string into a stream of typed tokens (keyword, symbol,
integerConstant, stringConstant, identifier), ignoring whitespace and comments
(`// ...`, `/* ... */`, `/** ... */`).
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TokenType(Enum):
    KEYWORD = "keyword"
    SYMBOL = "symbol"
    INT_CONST = "integerConstant"
    STRING_CONST = "stringConstant"
    IDENTIFIER = "identifier"


KEYWORDS = {
    "class", "constructor", "function", "method", "field", "static", "var",
    "int", "char", "boolean", "void", "true", "false", "null", "this", "let",
    "do", "if", "else", "while", "return",
}

SYMBOLS = set("{}()[].,;+-*/&|<>=~")

# XML-escaped forms for the four special symbols.
XML_ESCAPE = {"<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;"}


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str

    def xml_value(self) -> str:
        return XML_ESCAPE.get(self.value, self.value)


class JackTokenizer:
    def __init__(self, source: str):
        self._tokens = list(_tokenize(source))
        self._pos = -1

    def has_more_tokens(self) -> bool:
        return self._pos + 1 < len(self._tokens)

    def advance(self) -> Token:
        self._pos += 1
        return self._tokens[self._pos]

    def peek(self, ahead: int = 1) -> Token | None:
        i = self._pos + ahead
        return self._tokens[i] if 0 <= i < len(self._tokens) else None

    @property
    def current(self) -> Token:
        return self._tokens[self._pos]

    @property
    def tokens(self) -> list[Token]:
        return list(self._tokens)


def _strip_comments(src: str) -> str:
    """Remove // line comments and /* ... */ (incl. /** */) block comments,
    without touching // or /* that appear inside string literals."""
    out = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c == '"':                              # string literal — copy verbatim
            out.append(c)
            i += 1
            while i < n and src[i] != '"':
                out.append(src[i])
                i += 1
            if i < n:
                out.append(src[i])
                i += 1
        elif c == "/" and i + 1 < n and src[i + 1] == "/":
            while i < n and src[i] != "\n":
                i += 1
        elif c == "/" and i + 1 < n and src[i + 1] == "*":
            i += 2
            while i + 1 < n and not (src[i] == "*" and src[i + 1] == "/"):
                i += 1
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _tokenize(source: str):
    src = _strip_comments(source)
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c.isspace():
            i += 1
        elif c in SYMBOLS:
            yield Token(TokenType.SYMBOL, c)
            i += 1
        elif c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 1
            yield Token(TokenType.STRING_CONST, src[i + 1:j])
            i = j + 1
        elif c.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            yield Token(TokenType.INT_CONST, src[i:j])
            i = j
        elif c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            word = src[i:j]
            kind = TokenType.KEYWORD if word in KEYWORDS else TokenType.IDENTIFIER
            yield Token(kind, word)
            i = j
        else:
            raise ValueError(f"unexpected character {c!r} at offset {i}")


def tokens_to_xml(source: str) -> str:
    """Produce the Project-10 tokenizer XML (`<tokens>...</tokens>`)."""
    lines = ["<tokens>"]
    for tok in _tokenize(source):
        lines.append(f"<{tok.type.value}> {tok.xml_value()} </{tok.type.value}>")
    lines.append("</tokens>")
    return "\n".join(lines) + "\n"
