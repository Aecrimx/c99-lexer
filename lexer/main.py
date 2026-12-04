from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

C99_KEYWORDS = [
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "inline", "int", "long", "register", "restrict", "return", "short",
    "signed", "sizeof", "static", "struct", "switch", "typedef", "union",
    "unsigned", "void", "volatile", "while", "_Bool", "_Complex", "_Imaginary",
]

class TokenType:
    ERROR = -1
    EOF = -2
    IDENT = 0
    KEYWORD = 1
    INIT_CONST = 2
    FLOAT_CONST = 3
    CHAR_CONST = 4
    STRING_CONST = 5
    OP = 6
    PUNCT = 7
    SKIP = 8 # pt comentarii(atat // si /* */ ), whitespace

    LABELS = {
        IDENT: "identificator",
        KEYWORD: "cuvant cheie",
        INIT_CONST: "constanta intreaga",
        FLOAT_CONST: "constanta flotanta",
        CHAR_CONST: "constanta caracter",
        STRING_CONST: "constanta sir",
        OP: "operator",
        PUNCT: "separator",
    }

@dataclass(frozen=True)
class Token:
    type : int
    value : int

class StringTable:
    def __init__(self):
        self._strings: List[str] = []
        self._index: Dict[str, int] = {}

    def insert(self, s: str) -> int:
        if s in self._index:
            return self._index[s]
        idx = len(self._strings)
        self._strings.append(s)
        self._index[s] = idx
        return idx

    def get(self, idx: int) -> str:
        return self._strings[idx]

# DFA

#====stari=====
START = "START"

#finale
F_IDENT = "F_IDENT"
F_INT = "F_INT"
F_FLOAT = "F_FLOAT"
F_CHAR = "F_CHAR"
F_STRING = "F_STRING"
F_OP = "F_OP"
F_PUNCT = "F_PUNCT"
F_SKIP = "F_SKIP"

#intermediare, nefinale
S_DOT = "S_DOT"              # dupa '.' fie float .ceva sau punct
S_DOT2 = "S_DOT2"            # dupa '..', asteapta al treilea pt ... (va_list)
S_EXP = "S_EXP"              # dupa e, E, const numerica
S_EXP_SIGN = "S_EXP_SIGN"    # dupa +/- in exponent
S_STR_ESC = "S_STR_ESC"      # dupa \ in string
S_CHAR_ESC = "S_CHAR_ESC"    # dupa '\' in char
S_SLASH = "S_SLASH"          # dupa '/' (poate fi '//', '/*', '/=' sau '/')
S_LINE_CMT = "S_LINE_CMT"    # in comentariu '//'
S_BLK_CMT = "S_BLK_CMT"      # in comentariu '/*'
S_BLK_STAR = "S_BLK_STAR"    # dupa '*' in comentariu '/*'
S_PLUS = "S_PLUS"            # dupa '+'
S_MINUS = "S_MINUS"          # dupa '-'
S_AMP = "S_AMP"              # dupa '&'
S_PIPE = "S_PIPE"            # dupa '|'
S_LT = "S_LT"                # dupa '<'
S_SHL = "S_SHL"              # dupa '<<'
S_GT = "S_GT"                # dupa '>'
S_SHR = "S_SHR"              # dupa '>>'
S_EQ_ONE = "S_EQ_ONE"        # pentru operatori cu forma 'x=' ('=', '!', '*', '%', '^')
S_ZERO = "S_ZERO"            # dupa '0' (poate urma 0x...)
S_HEX_X = "S_HEX_X"          # dupa '0x', asteapta cifre hexa
F_HEX = "F_HEX"              # constanta hexa
F_INT_SUF = "F_INT_SUF"      # sufix intreg (u, l, ul, ...)
F_FLOAT_EXP = "F_FLOAT_EXP"  # cifrele exponentului
F_FLOAT_SUF = "F_FLOAT_SUF"  # sufix flotant (f, l)

FINAL_TO_TOKEN_TYPE: Dict[str, int] = {
    F_IDENT: TokenType.IDENT,
    F_INT: TokenType.INIT_CONST,
    F_FLOAT: TokenType.FLOAT_CONST,
    F_CHAR: TokenType.CHAR_CONST,
    F_STRING: TokenType.STRING_CONST,
    F_OP: TokenType.OP,
    F_PUNCT: TokenType.PUNCT,
    F_SKIP: TokenType.SKIP,
    S_ZERO: TokenType.INIT_CONST,
    F_HEX: TokenType.INIT_CONST,
    F_INT_SUF: TokenType.INIT_CONST,
    F_FLOAT_EXP: TokenType.FLOAT_CONST,
    F_FLOAT_SUF: TokenType.FLOAT_CONST,
    # stari de operator care sunt si ele finale (operator de un caracter)
    S_DOT: TokenType.OP,
    S_SLASH: TokenType.OP,
    S_PLUS: TokenType.OP,
    S_MINUS: TokenType.OP,
    S_AMP: TokenType.OP,
    S_PIPE: TokenType.OP,
    S_LT: TokenType.OP,
    S_SHL: TokenType.OP,
    S_GT: TokenType.OP,
    S_SHR: TokenType.OP,
    S_EQ_ONE: TokenType.OP,
}

PUNCTUATORS = set(";(){}[]#,:?")
EQ_PREFIX_CHARS = set("=!*%^")

def is_alphabet_ident(ch: str) -> bool:
    return ch.isalpha() or ch == "_"

def is_alphanumeric_ident(ch: str) -> bool:
    return ch.isalnum() or ch == "_"

class C99Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.pos = 0
        self.length = len(source)
        self.string_table = StringTable()
        self._kw_list = sorted(C99_KEYWORDS)
        self._kw_to_idx = {kw: i for i, kw in enumerate(self._kw_list)}

    def get_token_type_label(self, token: Token) -> str:
        return TokenType.LABELS.get(token.type, "necunoscut")

    def get_token_value_label(self, token: Token) -> str:
        if token.type == TokenType.KEYWORD:
            return self._kw_list[token.value]
        if token.type in (
            TokenType.IDENT,
            TokenType.INIT_CONST,
            TokenType.FLOAT_CONST,
            TokenType.CHAR_CONST,
            TokenType.STRING_CONST,
            TokenType.OP,
            TokenType.PUNCT,
        ):
            return self.string_table.get(token.value)
        return str(token.value)

    def _step(self, state: str, ch: str) -> Optional[str]:
        if state == START:
            if ch in (" ", "\t", "\r", "\n"):
                return F_SKIP
            if is_alphabet_ident(ch):
                return F_IDENT
            if ch == "0":
                return S_ZERO
            if ch.isdigit():
                return F_INT
            if ch == ".":
                return S_DOT
            if ch == '"':
                return S_STR_ESC if False else "S_STR"
            if ch == "'":
                return "S_CHAR"
            if ch == "/":
                return S_SLASH
            if ch == "+":
                return S_PLUS
            if ch == "-":
                return S_MINUS
            if ch == "&":
                return S_AMP
            if ch == "|":
                return S_PIPE
            if ch == "<":
                return S_LT
            if ch == ">":
                return S_GT
            if ch in EQ_PREFIX_CHARS:
                return S_EQ_ONE
            if ch == "~":
                return F_OP
            if ch in PUNCTUATORS:
                return F_PUNCT
            return None

        if state == S_ZERO:
            if ch in ("x", "X"):
                return S_HEX_X
            state = F_INT  # altfel se comporta ca o constanta intreaga

        if state in (S_HEX_X, F_HEX):
            if ch in "0123456789abcdefABCDEF":
                return F_HEX
            if state == F_HEX and ch in ("u", "U", "l", "L"):
                return F_INT_SUF
            return None

        if state == F_INT_SUF:
            return F_INT_SUF if ch in ("u", "U", "l", "L") else None

        if state == F_IDENT:
            return F_IDENT if is_alphanumeric_ident(ch) else None

        if state == F_INT:
            if ch.isdigit():
                return F_INT
            if ch == ".":
                return F_FLOAT
            if ch in ("e", "E"):
                return S_EXP
            if ch in ("u", "U", "l", "L"):
                return F_INT_SUF
            return None

        if state == S_DOT:
            if ch.isdigit():
                return F_FLOAT
            if ch == ".":
                return S_DOT2
            return None

        if state == S_DOT2:
            return F_PUNCT if ch == "." else None

        if state == F_FLOAT:
            if ch.isdigit():
                return F_FLOAT
            if ch in ("e", "E"):
                return S_EXP
            if ch in ("f", "F", "l", "L"):
                return F_FLOAT_SUF
            return None

        if state == S_EXP:
            if ch in ("+", "-"):
                return S_EXP_SIGN
            if ch.isdigit():
                return F_FLOAT_EXP
            return None

        if state == S_EXP_SIGN:
            return F_FLOAT_EXP if ch.isdigit() else None

        if state == F_FLOAT_EXP:
            if ch.isdigit():
                return F_FLOAT_EXP
            if ch in ("f", "F", "l", "L"):
                return F_FLOAT_SUF
            return None

        if state == "S_STR":
            if ch == "\\":
                return S_STR_ESC
            if ch == '"':
                return F_STRING
            if ch == "\n": # Daca stringuri sunt permise pe maim ulte linii se poate sterge acest if
                return None
            return "S_STR"

        if state == S_STR_ESC:
            return "S_STR" if ch != "\n" else None

        if state == "S_CHAR":
            if ch == "\\":
                return S_CHAR_ESC
            if ch == "'":
                return F_CHAR
            if ch == "\n":
                return None
            return "S_CHAR"

        if state == S_CHAR_ESC:
            return "S_CHAR" if ch != "\n" else None

        if state == F_SKIP:
            return F_SKIP if ch in (" ", "\t", "\r", "\n") else None

        if state == S_SLASH:
            if ch == "/":
                return S_LINE_CMT
            if ch == "*":
                return S_BLK_CMT
            if ch == "=":
                return F_OP
            return None

        if state == S_LINE_CMT:
            return F_SKIP if ch == "\n" else S_LINE_CMT

        if state == S_BLK_CMT:
            return S_BLK_STAR if ch == "*" else S_BLK_CMT

        if state == S_BLK_STAR:
            if ch == "/":
                return F_SKIP
            if ch == "*":
                return S_BLK_STAR
            return S_BLK_CMT

        if state == S_PLUS:
            return F_OP if ch in ("+", "=") else None

        if state == S_MINUS:
            return F_OP if ch in ("-", "=", ">") else None

        if state == S_AMP:
            return F_OP if ch in ("&", "=") else None

        if state == S_PIPE:
            return F_OP if ch in ("|", "=") else None

        if state == S_LT:
            if ch == "=":
                return F_OP
            if ch == "<":
                return S_SHL
            return None

        if state == S_SHL:
            return F_OP if ch == "=" else None

        if state == S_GT:
            if ch == "=":
                return F_OP
            if ch == ">":
                return S_SHR
            return None

        if state == S_SHR:
            return F_OP if ch == "=" else None

        if state == S_EQ_ONE:
            return F_OP if ch == "=" else None

        return None

    def _finalise_token(self, final_state: str, lexeme: str) -> Optional[Token]:
        if final_state == F_SKIP:
            return None

        if final_state == F_IDENT:
            if lexeme in self._kw_to_idx:
                return Token(TokenType.KEYWORD, self._kw_to_idx[lexeme])
            idx = self.string_table.insert(lexeme)
            return Token(TokenType.IDENT, idx)

        tok_type = FINAL_TO_TOKEN_TYPE[final_state]
        return Token(tok_type, self.string_table.insert(lexeme))

    def gettoken(self) -> Token:
        while True:
            if self.pos >= self.length:
                return Token(TokenType.EOF, -1)

            start_pos = self.pos
            state = START
            curs_pos = start_pos

            last_final_state: Optional[str] = None
            last_final_pos: int = None

            while curs_pos < self.length:
                ch = self.source[curs_pos]
                next_state = self._step(state, ch)
                if next_state is None:
                    break
                state = next_state
                curs_pos += 1
                if state in FINAL_TO_TOKEN_TYPE:
                    last_final_state = state
                    last_final_pos = curs_pos

            if last_final_state is not None:
                lexeme = self.source[start_pos:last_final_pos]
                self.pos = last_final_pos
                token = self._finalise_token(last_final_state, lexeme)
                if token is not None:
                    return token
                # aici poate sa ie si F_SKIP(comentariu sau spatiu), se reia de la noua pozitie
                continue

            #Blocare intr-o stare nefinala fara nicio stare finala anterioare -> eroare lexicala
            err_pos = curs_pos if curs_pos < self.length else start_pos
            self.pos = err_pos + 1
            return Token(TokenType.ERROR, err_pos)


def process_file(input_path: Path) -> None:
    source = input_path.read_text(encoding="utf-8")
    lexer = C99Lexer(source)
    output_path = input_path.with_suffix(".out")

    with output_path.open("w", encoding="utf-8") as output:
        while True:
            token = lexer.gettoken()
            if token.type == TokenType.EOF:
                break
            if token.type == TokenType.ERROR:
                output.write(f"eroare lexicala - pozitia {token.value}\n")
                break
            output.write(
                f"{lexer.get_token_type_label(token)} - "
                f"{lexer.get_token_value_label(token)}\n"
            )


def main() -> None:
    test_dir = Path(__file__).resolve().parent.parent / "teste"
    input_files = sorted(
        path for path in test_dir.iterdir()
        if path.is_file() and path.suffix != ".out"
    )

    for input_path in input_files:
        process_file(input_path)


if __name__ == "__main__":
    main()

