class Token:
    def __init__(self, type, value, line):
        self.type  = type
        self.value = value
        self.line  = line

    def to_dict(self):
        return {"type": self.type, "value": self.value, "line": self.line}


class Lexer:
    KEYWORDS = {'int', 'if', 'else', 'while', 'for', 'cout', 'cin',
                'return', 'main', 'void',
                'switch', 'case', 'default', 'break',
                'do', 'continue'}

    SINGLE_CHAR_TOKENS = {
        '(': 'LPAREN', ')': 'RPAREN',
        '{': 'LBRACE', '}': 'RBRACE',
        ';': 'SEMICOLON', ':': 'COLON',
    }

    def __init__(self, text):
        self.text = text
        self.pos  = 0
        self.line = 1
        self.current_char = text[0] if text else None

    def advance(self):
        self.pos += 1
        self.current_char = self.text[self.pos] if self.pos < len(self.text) else None

    def peek(self):
        np = self.pos + 1
        return self.text[np] if np < len(self.text) else None

    def error(self, msg=None):
        raise Exception(f"Lexical Error on line {self.line}: {msg or f'Invalid character \"{self.current_char}\"'}")

    def skip_whitespace(self):
        while self.current_char and self.current_char.isspace():
            if self.current_char == '\n':
                self.line += 1
            self.advance()

    def skip_line_comment(self):
        while self.current_char and self.current_char != '\n':
            self.advance()

    def skip_block_comment(self):
        while self.current_char:
            if self.current_char == '*' and self.peek() == '/':
                self.advance(); self.advance(); return
            if self.current_char == '\n':
                self.line += 1
            self.advance()
        self.error("Unterminated block comment")

    def read_number(self):
        num = ''
        while self.current_char and self.current_char.isdigit():
            num += self.current_char; self.advance()
        return Token('NUMBER', int(num), self.line)

    def read_identifier_or_keyword(self):
        word = ''
        while self.current_char and (self.current_char.isalnum() or self.current_char == '_'):
            word += self.current_char; self.advance()
        if word in self.KEYWORDS:
            return Token('KEYWORD', word, self.line)
        return Token('IDENTIFIER', word, self.line)

    def read_slash(self):
        self.advance()
        if self.current_char == '/':  self.advance(); self.skip_line_comment(); return None
        if self.current_char == '*':  self.advance(); self.skip_block_comment(); return None
        if self.current_char == '=':  self.advance(); return Token('DIV_ASSIGN', '/=', self.line)
        return Token('DIV', '/', self.line)

    def read_compound(self, ch):
        self.advance()
        nxt = self.current_char
        if ch == '=' and nxt == '=': self.advance(); return Token('EQ',           '==', self.line)
        if ch == '!' and nxt == '=': self.advance(); return Token('NEQ',          '!=', self.line)
        if ch == '>' and nxt == '=': self.advance(); return Token('GTE',          '>=', self.line)
        if ch == '>' and nxt == '>': self.advance(); return Token('RSHIFT',       '>>', self.line)
        if ch == '<' and nxt == '=': self.advance(); return Token('LTE',          '<=', self.line)
        if ch == '<' and nxt == '<': self.advance(); return Token('LSHIFT',       '<<', self.line)
        if ch == '+' and nxt == '+': self.advance(); return Token('INCR',         '++', self.line)
        if ch == '+' and nxt == '=': self.advance(); return Token('PLUS_ASSIGN',  '+=', self.line)
        if ch == '-' and nxt == '-': self.advance(); return Token('DECR',         '--', self.line)
        if ch == '-' and nxt == '=': self.advance(); return Token('MINUS_ASSIGN', '-=', self.line)
        if ch == '*' and nxt == '=': self.advance(); return Token('MUL_ASSIGN',   '*=', self.line)
        if ch == '&' and nxt == '&': self.advance(); return Token('AND',          '&&', self.line)
        if ch == '|' and nxt == '|': self.advance(); return Token('OR',           '||', self.line)
        mapping = {'=': 'ASSIGN', '>': 'GT', '<': 'LT', '+': 'PLUS', '-': 'MINUS', '*': 'MUL'}
        if ch in mapping: return Token(mapping[ch], ch, self.line)
        if ch == '!': self.error("Expected '=' after '!'")
        if ch == '&': self.error("Expected '&' after '&' — use &&")
        if ch == '|': self.error("Expected '|' after '|' — use ||")

    def tokenize(self):
        tokens = []
        while self.current_char is not None:
            ch = self.current_char
            if ch.isspace():
                self.skip_whitespace()
            elif ch.isdigit():
                tokens.append(self.read_number())
            elif ch.isalpha() or ch == '_':
                tokens.append(self.read_identifier_or_keyword())
            elif ch == '/':
                tok = self.read_slash()
                if tok: tokens.append(tok)
            elif ch in ('=', '!', '>', '<', '+', '-', '*', '&', '|'):
                tok = self.read_compound(ch)
                if tok: tokens.append(tok)
            elif ch in self.SINGLE_CHAR_TOKENS:
                tokens.append(Token(self.SINGLE_CHAR_TOKENS[ch], ch, self.line))
                self.advance()
            else:
                self.error()
        return tokens