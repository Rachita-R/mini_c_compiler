"""
ir_generator.py  –  Three-Address Code (TAC) Generation
Each instruction is a tuple:  (op, arg1, arg2, result)
"""

# This file traverses the AST recursively and generates Three Address Code using 
# temporary variables, labels, and quadruple instructions for declarations, 
# expressions, arrays, loops, and conditional statements.

class IRGenerator:
    def __init__(self):
        self.instructions = []
        self._temp_count = 0
        self._label_count = 0

    # ── Helpers ───────────────────────────────────────────
    def new_temp(self):
        self._temp_count += 1
        return f"t{self._temp_count}"

    def new_label(self):
        self._label_count += 1
        return f"L{self._label_count}"

    def emit(self, op, arg1=None, arg2=None, result=None):
        self.instructions.append((op, arg1, arg2, result))

    # ── Entry point ───────────────────────────────────────
    def generate(self, node):
        if node is None:
            return None
        kind = node[0]

        if kind == 'program':
            for stmt in node[1]:
                self.generate(stmt)

        elif kind == 'block':
            for stmt in node[1]:
                self.generate(stmt)

        # ── Declarations ─────────────────────────────────
        elif kind == 'decl':
            _, var_type, name, init_expr = node
            self.emit('DECL', var_type, None, name)
            if init_expr:
                val = self.generate(init_expr)
                self.emit('=', val, None, name)

        elif kind == 'array_decl':
            _, var_type, name, size = node
            self.emit('ARRAY_DECL', var_type, size, name)

        # ── Assignment ────────────────────────────────────
        elif kind == 'assign':
            _, name, expr = node
            val = self.generate(expr)
            self.emit('=', val, None, name)

        elif kind == 'array_assign':
            _, name, idx_expr, val_expr = node
            idx = self.generate(idx_expr)
            val = self.generate(val_expr)
            self.emit('[]=', val, idx, name)

        # ── if / if-else ──────────────────────────────────
        elif kind == 'if':
            cond = self.generate(node[1])
            false_lbl = self.new_label()
            end_lbl   = self.new_label()
            self.emit('IF_FALSE', cond, None, false_lbl)
            self.generate(node[2])         # then-body
            self.emit('GOTO', None, None, end_lbl)
            self.emit('LABEL', None, None, false_lbl)
            self.emit('LABEL', None, None, end_lbl)

        elif kind == 'if_else':
            cond = self.generate(node[1])
            false_lbl = self.new_label()
            end_lbl   = self.new_label()
            self.emit('IF_FALSE', cond, None, false_lbl)
            self.generate(node[2])         # then-body
            self.emit('GOTO', None, None, end_lbl)
            self.emit('LABEL', None, None, false_lbl)
            self.generate(node[3])         # else-body
            self.emit('LABEL', None, None, end_lbl)

        # ── while ─────────────────────────────────────────
        elif kind == 'while':
            start_lbl = self.new_label()
            end_lbl   = self.new_label()
            self.emit('LABEL', None, None, start_lbl)
            cond = self.generate(node[1])
            self.emit('IF_FALSE', cond, None, end_lbl)
            self.generate(node[2])         
            self.emit('GOTO', None, None, start_lbl)
            self.emit('LABEL', None, None, end_lbl)

        # ── for ───────────────────────────────────────────
        elif kind == 'for':
            self.generate(node[1])         # init
            start_lbl = self.new_label()
            end_lbl   = self.new_label()
            self.emit('LABEL', None, None, start_lbl)
            cond = self.generate(node[2])  # condition
            self.emit('IF_FALSE', cond, None, end_lbl)
            self.generate(node[4])         # body
            self.generate(node[3])         # update
            self.emit('GOTO', None, None, start_lbl)
            self.emit('LABEL', None, None, end_lbl)

        # ── print ─────────────────────────────────────────
        elif kind == 'print':
            val = self.generate(node[1])
            self.emit('PRINT', val, None, None)

        # ── Binary op ─────────────────────────────────────
        elif kind == 'binop':
            _, op, left, right = node
            l = self.generate(left)
            r = self.generate(right)
            t = self.new_temp()
            self.emit(op, l, r, t)
            return t

        # ── Relational op ─────────────────────────────────
        elif kind == 'relop':
            _, op, left, right = node
            l = self.generate(left)
            r = self.generate(right)
            t = self.new_temp()
            self.emit(op, l, r, t)
            return t

        elif kind == 'unary_minus':
            val = self.generate(node[1])
            t = self.new_temp()
            self.emit('NEG', val, None, t)
            return t

        # ── Terminals ─────────────────────────────────────
        elif kind == 'num':
            return str(node[1])

        elif kind == 'id':
            return node[1]

        elif kind == 'array_access':
            _, name, idx_expr = node
            idx = self.generate(idx_expr)
            t = self.new_temp()
            self.emit('[]', name, idx, t)
            return t

        return None

    # ── Pretty-print TAC ─────────────────────────────────
    def print_tac(self):
        print("\n" + "═"*55)
        print("        THREE-ADDRESS CODE (TAC)")
        print("═"*55)
        for i, (op, a1, a2, res) in enumerate(self.instructions, 1):
            line = self._format(op, a1, a2, res)
            print(f"  {i:>3}: {line}")
        print("═"*55 + "\n")

    def _format(self, op, a1, a2, res):
        if op == 'LABEL':
            return f"{res}:"
        if op == 'GOTO':
            return f"goto {res}"
        if op == 'IF_FALSE':
            return f"if_false {a1} goto {res}"
        if op == 'PRINT':
            return f"print {a1}"
        if op == 'DECL':
            return f"declare {a1} {res}"
        if op == 'ARRAY_DECL':
            return f"array_declare {a1} {res}[{a2}]"
        if op == '=':
            return f"{res} = {a1}"
        if op == '[]=':
            return f"{res}[{a2}] = {a1}"
        if op == '[]':
            return f"{res} = {a1}[{a2}]"
        if op == 'NEG':
            return f"{res} = -{a1}"
        # binary / relational
        return f"{res} = {a1} {op} {a2}"
