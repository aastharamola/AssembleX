class AST: pass

class Program(AST):
    def __init__(self, statements): self.statements = statements

class VarDecl(AST):
    def __init__(self, name, init=None): self.name = name; self.init = init

class Assign(AST):
    def __init__(self, name, expr): self.name = name; self.expr = expr

class IncrStmt(AST):
    def __init__(self, name): self.name = name

class DecrStmt(AST):
    def __init__(self, name): self.name = name

class CoutStmt(AST):
    def __init__(self, expr): self.expr = expr

class CinStmt(AST):
    def __init__(self, var_name): self.var_name = var_name

class IfStmt(AST):
    def __init__(self, condition, then_body, else_body=None):
        self.condition = condition; self.then_body = then_body; self.else_body = else_body

class WhileStmt(AST):
    def __init__(self, condition, body): self.condition = condition; self.body = body

class ForStmt(AST):
    def __init__(self, init, condition, update, body):
        self.init = init; self.condition = condition
        self.update = update; self.body = body

class Condition(AST):
    def __init__(self, left, op, right):
        self.left = left; self.op = op.type; self.token = op; self.right = right

class BinOp(AST):
    def __init__(self, left, op, right):
        self.left = left; self.op = op.type; self.token = op; self.right = right

class Num(AST):
    def __init__(self, token): self.token = token; self.value = token.value

class Var(AST):
    def __init__(self, token): self.token = token; self.value = token.value

class ReturnStmt(AST):
    def __init__(self, expr): self.expr = expr

class BreakStmt(AST):
    pass

class CaseClause(AST):
    def __init__(self, value, body):
        self.value = value   # integer literal
        self.body  = body    # list of statements

class SwitchStmt(AST):
    def __init__(self, expr, cases, default_body=None):
        self.expr         = expr
        self.cases        = cases         # list of CaseClause
        self.default_body = default_body  # list of stmts or None

class ContinueStmt(AST):
    pass

class DoWhileStmt(AST):
    def __init__(self, body, condition): self.body = body; self.condition = condition

class AndCond(AST):
    def __init__(self, left, right): self.left = left; self.right = right

class OrCond(AST):
    def __init__(self, left, right): self.left = left; self.right = right

class _FakeTok:
    def __init__(self, type, value): self.type = type; self.value = value


class Parser:
    COMPARISON_OPS = {'GT', 'LT', 'EQ', 'NEQ', 'GTE', 'LTE'}

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0
        self.current_token = tokens[0] if tokens else None

    def error(self, msg="Invalid syntax"):
        line = self.current_token.line if self.current_token else 'unknown'
        raise Exception(f"Syntax Error: {msg} at line {line}")

    def eat(self, token_type):
        if self.current_token and self.current_token.type == token_type:
            self.pos += 1
            self.current_token = self.tokens[self.pos] if self.pos < len(self.tokens) else None
        else:
            actual = self.current_token.type if self.current_token else 'EOF'
            self.error(f"Expected '{token_type}', got '{actual}'")

    def eat_keyword(self, value):
        if self.current_token and self.current_token.type == 'KEYWORD' and self.current_token.value == value:
            self.pos += 1
            self.current_token = self.tokens[self.pos] if self.pos < len(self.tokens) else None
        else:
            actual = self.current_token.value if self.current_token else 'EOF'
            self.error(f"Expected keyword '{value}', got '{actual}'")

    def factor(self):
        tok = self.current_token
        if not tok: self.error("Unexpected end of input")
        if tok.type == 'NUMBER':     self.eat('NUMBER');     return Num(tok)
        if tok.type == 'IDENTIFIER': self.eat('IDENTIFIER'); return Var(tok)
        if tok.type == 'LPAREN':
            self.eat('LPAREN'); node = self.expr(); self.eat('RPAREN'); return node
        self.error(f"Unexpected token '{tok.value}' in expression")

    def term(self):
        node = self.factor()
        while self.current_token and self.current_token.type in ('MUL', 'DIV'):
            op = self.current_token; self.eat(op.type)
            node = BinOp(node, op, self.factor())
        return node

    def expr(self):
        node = self.term()
        while self.current_token and self.current_token.type in ('PLUS', 'MINUS'):
            op = self.current_token; self.eat(op.type)
            node = BinOp(node, op, self.term())
        return node

    def simple_condition(self):
        left = self.expr()
        if not self.current_token or self.current_token.type not in self.COMPARISON_OPS:
            actual = self.current_token.type if self.current_token else 'EOF'
            self.error(f"Expected comparison operator (==, !=, <, >, <=, >=), got '{actual}'")
        op = self.current_token; self.eat(op.type)
        return Condition(left, op, self.expr())

    def condition(self):
        left = self.simple_condition()
        while self.current_token and self.current_token.type in ('AND', 'OR'):
            op = self.current_token.type; self.eat(op)
            right = self.simple_condition()
            left = AndCond(left, right) if op == 'AND' else OrCond(left, right)
        return left

    def block(self):
        self.eat('LBRACE')
        stmts = []
        while self.current_token and self.current_token.type != 'RBRACE':
            stmts.append(self.statement())
        self.eat('RBRACE')
        return stmts

    def block_or_stmt(self):
        if self.current_token and self.current_token.type == 'LBRACE':
            return self.block()
        return [self.statement()]

    def update_clause(self):
        tok = self.current_token
        if tok and tok.type == 'IDENTIFIER':
            name = tok.value
            self.eat('IDENTIFIER')
            if self.current_token and self.current_token.type == 'INCR':
                self.eat('INCR'); return IncrStmt(name)
            if self.current_token and self.current_token.type == 'DECR':
                self.eat('DECR'); return DecrStmt(name)
            if self.current_token and self.current_token.type == 'ASSIGN':
                self.eat('ASSIGN'); return Assign(name, self.expr())
        self.error("Invalid for-loop update clause")

    def statement(self):
        tok = self.current_token

        if tok.type == 'KEYWORD' and tok.value == 'int':
            self.eat_keyword('int')
            name_tok = self.current_token; self.eat('IDENTIFIER')
            init = None
            if self.current_token and self.current_token.type == 'ASSIGN':
                self.eat('ASSIGN'); init = self.expr()
            self.eat('SEMICOLON')
            return VarDecl(name_tok.value, init)

        if tok.type == 'KEYWORD' and tok.value == 'cout':
            self.eat_keyword('cout'); self.eat('LSHIFT')
            e = self.expr(); self.eat('SEMICOLON')
            return CoutStmt(e)

        if tok.type == 'KEYWORD' and tok.value == 'cin':
            self.eat_keyword('cin'); self.eat('RSHIFT')
            var_tok = self.current_token; self.eat('IDENTIFIER')
            self.eat('SEMICOLON')
            return CinStmt(var_tok.value)

        if tok.type == 'KEYWORD' and tok.value == 'if':
            self.eat_keyword('if'); self.eat('LPAREN')
            cond = self.condition(); self.eat('RPAREN')
            then_body = self.block_or_stmt(); else_body = None
            if self.current_token and self.current_token.type == 'KEYWORD' and self.current_token.value == 'else':
                self.eat_keyword('else'); else_body = self.block_or_stmt()
            return IfStmt(cond, then_body, else_body)

        if tok.type == 'KEYWORD' and tok.value == 'while':
            self.eat_keyword('while'); self.eat('LPAREN')
            cond = self.condition(); self.eat('RPAREN')
            return WhileStmt(cond, self.block_or_stmt())

        if tok.type == 'KEYWORD' and tok.value == 'for':
            self.eat_keyword('for'); self.eat('LPAREN')
            init = None
            if self.current_token and self.current_token.type != 'SEMICOLON':
                if self.current_token.type == 'KEYWORD' and self.current_token.value == 'int':
                    self.eat_keyword('int')
                    name_tok = self.current_token; self.eat('IDENTIFIER')
                    iv = None
                    if self.current_token and self.current_token.type == 'ASSIGN':
                        self.eat('ASSIGN'); iv = self.expr()
                    init = VarDecl(name_tok.value, iv)
                elif self.current_token.type == 'IDENTIFIER':
                    name = self.current_token.value; self.eat('IDENTIFIER')
                    self.eat('ASSIGN'); init = Assign(name, self.expr())
            self.eat('SEMICOLON')
            cond = None
            if self.current_token and self.current_token.type != 'SEMICOLON':
                cond = self.condition()
            self.eat('SEMICOLON')
            update = None
            if self.current_token and self.current_token.type != 'RPAREN':
                update = self.update_clause()
            self.eat('RPAREN')
            return ForStmt(init, cond, update, self.block())

        if tok.type == 'KEYWORD' and tok.value == 'return':
            self.eat_keyword('return'); e = self.expr(); self.eat('SEMICOLON')
            return ReturnStmt(e)

        if tok.type == 'KEYWORD' and tok.value == 'break':
            self.eat_keyword('break'); self.eat('SEMICOLON')
            return BreakStmt()

        if tok.type == 'KEYWORD' and tok.value == 'continue':
            self.eat_keyword('continue'); self.eat('SEMICOLON')
            return ContinueStmt()

        if tok.type == 'KEYWORD' and tok.value == 'do':
            self.eat_keyword('do')
            body = self.block()
            self.eat_keyword('while'); self.eat('LPAREN')
            cond = self.condition(); self.eat('RPAREN'); self.eat('SEMICOLON')
            return DoWhileStmt(body, cond)

        if tok.type == 'KEYWORD' and tok.value == 'switch':
            self.eat_keyword('switch'); self.eat('LPAREN')
            expr = self.expr(); self.eat('RPAREN')
            self.eat('LBRACE')
            cases        = []
            default_body = None
            while self.current_token and self.current_token.type != 'RBRACE':
                t = self.current_token
                if t.type == 'KEYWORD' and t.value == 'case':
                    self.eat_keyword('case')
                    val_tok = self.current_token; self.eat('NUMBER')
                    self.eat('COLON')
                    body = []
                    while self.current_token and self.current_token.type != 'RBRACE' and not (
                        self.current_token.type == 'KEYWORD' and
                        self.current_token.value in ('case', 'default')
                    ):
                        body.append(self.statement())
                    cases.append(CaseClause(val_tok.value, body))
                elif t.type == 'KEYWORD' and t.value == 'default':
                    self.eat_keyword('default'); self.eat('COLON')
                    body = []
                    while self.current_token and self.current_token.type != 'RBRACE' and not (
                        self.current_token.type == 'KEYWORD' and
                        self.current_token.value in ('case', 'default')
                    ):
                        body.append(self.statement())
                    default_body = body
                else:
                    self.error(f"Expected 'case' or 'default' inside switch block")
            self.eat('RBRACE')
            return SwitchStmt(expr, cases, default_body)

        if tok.type == 'IDENTIFIER':
            name = tok.value; self.eat('IDENTIFIER')
            if self.current_token and self.current_token.type == 'INCR':
                self.eat('INCR'); self.eat('SEMICOLON'); return IncrStmt(name)
            if self.current_token and self.current_token.type == 'DECR':
                self.eat('DECR'); self.eat('SEMICOLON'); return DecrStmt(name)
            _compound = {
                'PLUS_ASSIGN': 'PLUS', 'MINUS_ASSIGN': 'MINUS',
                'MUL_ASSIGN':  'MUL',  'DIV_ASSIGN':   'DIV'
            }
            if self.current_token and self.current_token.type in _compound:
                op_type = _compound[self.current_token.type]
                self.eat(self.current_token.type)
                rhs = self.expr(); self.eat('SEMICOLON')
                fake_op = _FakeTok(op_type, op_type)
                return Assign(name, BinOp(Var(tok), fake_op, rhs))
            self.eat('ASSIGN'); e = self.expr(); self.eat('SEMICOLON')
            return Assign(name, e)

        self.error(f"Invalid statement starting with '{tok.value}'")

    def parse(self):
        if not self.tokens: return Program([])
        t = self.tokens
        if (len(t) >= 4
                and t[0].type == 'KEYWORD' and t[0].value == 'int'
                and t[1].type == 'KEYWORD' and t[1].value == 'main'
                and t[2].type == 'LPAREN'  and t[3].type == 'RPAREN'):
            self.eat_keyword('int'); self.eat_keyword('main')
            self.eat('LPAREN'); self.eat('RPAREN')
            return Program(self.block())
        stmts = []
        while self.current_token:
            stmts.append(self.statement())
        return Program(stmts)