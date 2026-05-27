from parser import AndCond, OrCond

class SemanticAnalyzer:
    def __init__(self, symbol_table):
        self.symbol_table = symbol_table
        self.loop_switch_depth = 0
        self.loop_depth = 0

    def analyze(self, ast):
        self.visit(ast)

    def visit(self, node):
        method_name = 'visit_' + type(node).__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f'No visit_{type(node).__name__} method in SemanticAnalyzer')

    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_VarDecl(self, node):
        # Register the variable in the symbol table (allocates memory address)
        self.symbol_table.set_address(node.name)
        if node.init:
            self.visit(node.init)

    def visit_Assign(self, node):
        if self.symbol_table.get_address(node.name) is None:
            raise Exception(f"Semantic Error: Variable '{node.name}' not declared before use")
        self.visit(node.expr)

    def visit_IncrStmt(self, node):
        if self.symbol_table.get_address(node.name) is None:
            raise Exception(f"Semantic Error: Variable '{node.name}' not declared")

    def visit_DecrStmt(self, node):
        if self.symbol_table.get_address(node.name) is None:
            raise Exception(f"Semantic Error: Variable '{node.name}' not declared")

    def visit_CoutStmt(self, node):
        self.visit(node.expr)

    def visit_CinStmt(self, node):
        if self.symbol_table.get_address(node.var_name) is None:
            raise Exception(f"Semantic Error: Variable '{node.var_name}' not declared")

    def visit_ReturnStmt(self, node):
        self.visit(node.expr)

    def visit_BreakStmt(self, node):
        if self.loop_switch_depth == 0:
            raise Exception("Semantic Error: 'break' used outside of a switch or loop")

    def visit_ContinueStmt(self, node):
        if self.loop_depth == 0:
            raise Exception("Semantic Error: 'continue' used outside of a loop")

    def visit_SwitchStmt(self, node):
        self.visit(node.expr)
        self.loop_switch_depth += 1
        for case in node.cases:
            for stmt in case.body:
                self.visit(stmt)
        if node.default_body:
            for stmt in node.default_body:
                self.visit(stmt)
        self.loop_switch_depth -= 1

    def visit_Num(self, node):
        pass

    def visit_Var(self, node):
        if self.symbol_table.get_address(node.value) is None:
            raise Exception(f"Semantic Error: Variable '{node.value}' not declared")

    def visit_BinOp(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_Condition(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_AndCond(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_OrCond(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_IfStmt(self, node):
        self.visit(node.condition)
        for stmt in node.then_body:
            self.visit(stmt)
        if node.else_body:
            for stmt in node.else_body:
                self.visit(stmt)

    def visit_WhileStmt(self, node):
        self.visit(node.condition)
        self.loop_depth += 1
        self.loop_switch_depth += 1
        for stmt in node.body:
            self.visit(stmt)
        self.loop_depth -= 1
        self.loop_switch_depth -= 1

    def visit_DoWhileStmt(self, node):
        self.loop_depth += 1
        self.loop_switch_depth += 1
        for stmt in node.body:
            self.visit(stmt)
        self.loop_depth -= 1
        self.loop_switch_depth -= 1
        self.visit(node.condition)

    def visit_ForStmt(self, node):
        if node.init:
            self.visit(node.init)
        if node.condition:
            self.visit(node.condition)
        
        self.loop_depth += 1
        self.loop_switch_depth += 1
        for stmt in node.body:
            self.visit(stmt)
        self.loop_depth -= 1
        self.loop_switch_depth -= 1
        
        if node.update:
            self.visit(node.update)