from parser import (Num, Var, BinOp, Assign, VarDecl, CoutStmt, CinStmt,
                    Program, IfStmt, WhileStmt, ForStmt,
                    Condition, ReturnStmt, IncrStmt, DecrStmt,
                    SwitchStmt, CaseClause, BreakStmt,
                    ContinueStmt, DoWhileStmt, AndCond, OrCond)


class CodeGenerator:
    def __init__(self, symbol_table):
        self.symbol_table    = symbol_table
        self.instructions    = []
        self._label_counter  = 0
        self._break_labels   = []
        self._continue_labels= []

    def emit(self, instruction):
        self.instructions.append(instruction)

    def new_label(self):
        lbl = self._label_counter
        self._label_counter += 1
        return lbl

    def generate(self, ast):
        self.visit(ast)
        self.emit("HLT            ; Stop execution")
        return self.instructions

    def visit(self, node):
        return getattr(self, 'visit_' + type(node).__name__, self.generic_visit)(node)

    def generic_visit(self, node):
        raise Exception(f'No visit_{type(node).__name__} method in CodeGenerator')

    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_VarDecl(self, node):
        addr = self.symbol_table.get_address(node.name)
        self.emit(f"Variable '{node.name}' declared → address {addr:04X}H")
        if node.init is not None:
            self.visit(node.init)
            self.emit(f"STA {addr:04X}H    ; Store initial value → '{node.name}'")
        else:
            self.emit(f"MVI A, 00H     ; Zero-initialize '{node.name}'")
            self.emit(f"STA {addr:04X}H    ; Store 0 → '{node.name}'")

    def visit_Assign(self, node):
        addr = self.symbol_table.get_address(node.name)
        self.visit(node.expr)
        self.emit(f"STA {addr:04X}H    ; Store A → '{node.name}'")

    def visit_IncrStmt(self, node):
        addr = self.symbol_table.get_address(node.name)
        self.emit(f"LDA {addr:04X}H    ; Load '{node.name}' → A")
        self.emit("INR A          ; A = A + 1")
        self.emit(f"STA {addr:04X}H    ; Store back → '{node.name}'")

    def visit_DecrStmt(self, node):
        addr = self.symbol_table.get_address(node.name)
        self.emit(f"LDA {addr:04X}H    ; Load '{node.name}' → A")
        self.emit("DCR A          ; A = A - 1")
        self.emit(f"STA {addr:04X}H    ; Store back → '{node.name}'")

    def visit_CoutStmt(self, node):
        self.visit(node.expr)
        self.emit("OUT 01H        ; Output A to port 01H")

    def visit_CinStmt(self, node):
        addr = self.symbol_table.get_address(node.var_name)
        self.emit("IN  01H        ; Read from port 01H → A")
        self.emit(f"STA {addr:04X}H    ; Store input → '{node.var_name}'")

    def visit_ReturnStmt(self, node):
        self.visit(node.expr)
        self.emit("; return — result in A")

    def visit_BreakStmt(self, node):
        self.emit(f"JMP {self._break_labels[-1]}  ; break")

    def visit_ContinueStmt(self, node):
        self.emit(f"JMP {self._continue_labels[-1]}  ; continue")

    def visit_SwitchStmt(self, node):
        lbl       = self.new_label()
        end_label = f"SWITCH_END_{lbl}"
        self._break_labels.append(end_label)

        for i, case in enumerate(node.cases):
            case_skip = f"CASE_{lbl}_{i}_SKIP"
            self.visit(node.expr)
            val = int(case.value) & 0xFF
            self.emit(f"CPI {val:02X}H       ; Compare A with {val} (case {val})")
            self.emit(f"JNZ {case_skip}    ; Not equal → skip this case")
            for stmt in case.body:
                self.visit(stmt)
            self.emit(f"{case_skip}:")

        if node.default_body is not None:
            self.emit("; default:")
            for stmt in node.default_body:
                self.visit(stmt)

        self.emit(f"{end_label}:")
        self._break_labels.pop()

    def visit_Num(self, node):
        val = int(node.value) & 0xFF
        self.emit(f"MVI A, {val:02X}H    ; Load constant {val} → A")

    def visit_Var(self, node):
        addr = self.symbol_table.get_address(node.value)
        self.emit(f"LDA {addr:04X}H    ; Load '{node.value}' → A")

    def visit_BinOp(self, node):
        self.visit(node.left)
        self.emit("PUSH PSW       ; Save left operand (A) to stack")
        self.visit(node.right)
        self.emit("MOV B, A       ; Move right operand → B")
        self.emit("POP PSW        ; Restore left operand → A")

        if node.op == 'PLUS':
            self.emit("ADD B          ; A = A + B")
        elif node.op == 'MINUS':
            self.emit("SUB B          ; A = A - B")
        elif node.op == 'MUL':
            lbl = self.new_label()
            loop = f"MUL_LOOP_{lbl}"; endm = f"MUL_END_{lbl}"
            self.emit(f"; Multiply: A × B → A")
            self.emit("MOV D, A       ; D = multiplicand")
            self.emit("MVI C, 00H     ; C = result = 0")
            self.emit(f"{loop}:")
            self.emit("MOV A, B       ; A = counter")
            self.emit(f"JZ  {endm}    ; if B == 0, done")
            self.emit("MOV A, C       ; A = current result")
            self.emit("ADD D          ; A = result + multiplicand")
            self.emit("MOV C, A       ; update result")
            self.emit("DCR B          ; B--")
            self.emit(f"JMP {loop}")
            self.emit(f"{endm}:")
            self.emit("MOV A, C       ; A = final product")
        elif node.op == 'DIV':
            lbl  = self.new_label()
            loop = f"DIV_LOOP_{lbl}"; endd = f"DIV_END_{lbl}"
            self.emit("; Divide: A ÷ B → A  (B==0 → result 0)")
            self.emit("MVI C, 00H     ; C = quotient = 0")
            self.emit("MOV D, A       ; Save dividend → D")
            self.emit("MOV A, B       ; Check divisor")
            self.emit(f"JZ  {endd}    ; divisor is 0 → return 0")
            self.emit("MOV A, D       ; Restore dividend → A")
            self.emit(f"{loop}:")
            self.emit("CMP B          ; A < B ?")
            self.emit(f"JM  {endd}    ; done")
            self.emit("SUB B          ; A = A - B")
            self.emit("INR C          ; quotient++")
            self.emit(f"JMP {loop}")
            self.emit(f"{endd}:")
            self.emit("MOV A, C       ; A = quotient")

    def visit_IfStmt(self, node):
        lbl         = self.new_label()
        else_label  = f"ELSE_{lbl}"
        endif_label = f"ENDIF_{lbl}"
        false_label = else_label if node.else_body else endif_label

        self._emit_condition(node.condition, false_label)
        for stmt in node.then_body:
            self.visit(stmt)

        if node.else_body:
            self.emit(f"JMP {endif_label}")
            self.emit(f"{else_label}:")
            for stmt in node.else_body:
                self.visit(stmt)

        self.emit(f"{endif_label}:")

    def visit_WhileStmt(self, node):
        lbl = self.new_label()
        wl  = f"WHILE_{lbl}"; el = f"ENDWHILE_{lbl}"
        self._break_labels.append(el)
        self._continue_labels.append(wl)
        self.emit(f"{wl}:")
        self._emit_condition(node.condition, el)
        for stmt in node.body:
            self.visit(stmt)
        self.emit(f"JMP {wl}")
        self.emit(f"{el}:")
        self._break_labels.pop()
        self._continue_labels.pop()

    def visit_DoWhileStmt(self, node):
        lbl      = self.new_label()
        body_lbl = f"DO_{lbl}"; cond_lbl = f"DOCOND_{lbl}"; end_lbl = f"ENDDO_{lbl}"
        self._break_labels.append(end_lbl)
        self._continue_labels.append(cond_lbl)
        self.emit(f"{body_lbl}:")
        for stmt in node.body:
            self.visit(stmt)
        self.emit(f"{cond_lbl}:")
        self._emit_cond_if_true(node.condition, body_lbl)
        self.emit(f"{end_lbl}:")
        self._break_labels.pop()
        self._continue_labels.pop()

    def visit_ForStmt(self, node):
        lbl       = self.new_label()
        fl        = f"FOR_{lbl}"; upd = f"FOR_UPD_{lbl}"; el = f"ENDFOR_{lbl}"
        self._break_labels.append(el)
        self._continue_labels.append(upd)
        if node.init:
            self.visit(node.init)
        self.emit(f"{fl}:")
        if node.condition:
            self._emit_condition(node.condition, el)
        for stmt in node.body:
            self.visit(stmt)
        self.emit(f"{upd}:")
        if node.update:
            self.visit(node.update)
        self.emit(f"JMP {fl}")
        self.emit(f"{el}:")
        self._break_labels.pop()
        self._continue_labels.pop()

    def _emit_condition(self, cond, false_label):
        if isinstance(cond, AndCond):
            self._emit_condition(cond.left, false_label)
            self._emit_condition(cond.right, false_label)
        elif isinstance(cond, OrCond):
            lbl        = self.new_label()
            skip_right = f"OR_SKIP_{lbl}"
            self._emit_cond_if_true(cond.left, skip_right)
            self._emit_condition(cond.right, false_label)
            self.emit(f"{skip_right}:")
        else:
            self.visit(cond.right)
            self.emit("MOV C, A       ; Save right operand → C")
            self.visit(cond.left)
            self.emit("CMP C          ; Compare: A − C")
            op = cond.op
            if   op == 'EQ':  self.emit(f"JNZ {false_label}")
            elif op == 'NEQ': self.emit(f"JZ  {false_label}")
            elif op == 'GT':
                self.emit(f"JM  {false_label}")
                self.emit(f"JZ  {false_label}")
            elif op == 'LT':  self.emit(f"JP  {false_label}")
            elif op == 'GTE': self.emit(f"JM  {false_label}")
            elif op == 'LTE':
                lbl2  = self.new_label(); ok = f"LTE_OK_{lbl2}"
                self.emit(f"JM  {ok}")
                self.emit(f"JZ  {ok}")
                self.emit(f"JMP {false_label}")
                self.emit(f"{ok}:")

    def _emit_cond_if_true(self, cond, true_label):
        if isinstance(cond, AndCond):
            lbl  = self.new_label(); skip = f"AND_SKIP_{lbl}"
            self._emit_condition(cond.left,  skip)
            self._emit_condition(cond.right, skip)
            self.emit(f"JMP {true_label}")
            self.emit(f"{skip}:")
        elif isinstance(cond, OrCond):
            self._emit_cond_if_true(cond.left,  true_label)
            self._emit_cond_if_true(cond.right, true_label)
        else:
            self.visit(cond.right)
            self.emit("MOV C, A       ; Save right operand → C")
            self.visit(cond.left)
            self.emit("CMP C          ; Compare: A − C")
            op = cond.op
            if   op == 'EQ':  self.emit(f"JZ  {true_label}")
            elif op == 'NEQ': self.emit(f"JNZ {true_label}")
            elif op == 'GT':
                lbl  = self.new_label(); skip = f"GT_SKIP_{lbl}"
                self.emit(f"JM  {skip}")
                self.emit(f"JZ  {skip}")
                self.emit(f"JMP {true_label}")
                self.emit(f"{skip}:")
            elif op == 'LT':  self.emit(f"JM  {true_label}")
            elif op == 'GTE': self.emit(f"JP  {true_label}")
            elif op == 'LTE':
                self.emit(f"JM  {true_label}")
                self.emit(f"JZ  {true_label}")