"""
semantic.py  –  Symbol Table construction + Type Checking
"""

# ═══════════════════════════════════════════════════════════
#  Symbol Table
# ═══════════════════════════════════════════════════════════
class SymbolTable:
    def __init__(self):
        self.scopes = [{}]          # stack of scopes; index 0 = global
        self.all_entries = []       # flat list for pretty-printing

    # ── Scope management ─────────────────────────────────
    def push_scope(self):
        self.scopes.append({})

    def pop_scope(self):
        if len(self.scopes) > 1:
            self.scopes.pop()

    @property
    def current_scope_name(self):
        return 'global' if len(self.scopes) == 1 else 'local'

    # ── Variable operations ───────────────────────────────
    def declare(self, name, var_type, size=None):
        scope = self.scopes[-1]
        if name in scope:
            print(f"[SEMANTIC ERROR] Variable '{name}' already declared in this scope.")
            return False
        scope[name] = {'type': var_type, 'scope': self.current_scope_name, 'size': size}
        self.all_entries.append({
            'name': name, 'type': var_type,
            'scope': self.current_scope_name, 'size': size
        })
        return True

    def lookup(self, name):
        """Search from innermost to outermost scope."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    # ── Pretty-print ──────────────────────────────────────
    def print_table(self):
        print("\n" + "═"*55)
        print("             SYMBOL TABLE")
        print("═"*55)
        print(f"{'Name':<15} {'Type':<10} {'Scope':<10} {'Size':<6}")
        print("─"*55)
        for e in self.all_entries:
            size_str = str(e['size']) if e['size'] else '-'
            print(f"{e['name']:<15} {e['type']:<10} {e['scope']:<10} {size_str:<6}")
        print("═"*55 + "\n")


# ═══════════════════════════════════════════════════════════
#  Semantic Analyser
# ═══════════════════════════════════════════════════════════
class SemanticAnalyser:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors = []

    def error(self, msg):
        self.errors.append(msg)
        print(f"[SEMANTIC ERROR] {msg}")

    # ── Entry point ───────────────────────────────────────
    def analyse(self, node):
        if node is None:
            return None
        kind = node[0]

        if kind == 'program':
            for stmt in node[1]:
                self.analyse(stmt)

        elif kind == 'block':
            self.symbol_table.push_scope()
            for stmt in node[1]:
                self.analyse(stmt)
            self.symbol_table.pop_scope()

        elif kind == 'decl':
            _, var_type, name, init_expr = node
            self.symbol_table.declare(name, var_type)
            if init_expr:
                init_type = self.analyse(init_expr)
                self._check_assign_compat(var_type, init_type, name)

        elif kind == 'array_decl':
            _, var_type, name, size = node
            self.symbol_table.declare(name, var_type, size=size)

        elif kind == 'assign':
            _, name, expr = node
            info = self.symbol_table.lookup(name)
            if info is None:
                self.error(f"Variable '{name}' used before declaration.")
            else:
                expr_type = self.analyse(expr)
                self._check_assign_compat(info['type'], expr_type, name)

        elif kind == 'array_assign':
            _, name, idx_expr, val_expr = node
            info = self.symbol_table.lookup(name)
            if info is None:
                self.error(f"Array '{name}' used before declaration.")
            self.analyse(idx_expr)
            self.analyse(val_expr)

        elif kind == 'if':
            self.analyse(node[1])   # condition
            self.analyse(node[2])   # body

        elif kind == 'if_else':
            self.analyse(node[1])   # condition
            self.analyse(node[2])   # then-body
            self.analyse(node[3])   # else-body

        elif kind == 'while':
            self.analyse(node[1])   # condition
            self.analyse(node[2])   # body

        elif kind == 'for':
            self.symbol_table.push_scope()
            self.analyse(node[1])   # init
            self.analyse(node[2])   # condition
            self.analyse(node[3])   # update
            self.analyse(node[4])   # body
            self.symbol_table.pop_scope()

        elif kind == 'print':
            self.analyse(node[1])

        # ── Expressions ──────────────────────────────────
        elif kind == 'binop':
            _, op, left, right = node
            lt = self.analyse(left)
            rt = self.analyse(right)
            return self._result_type(lt, rt)

        elif kind == 'relop':
            _, op, left, right = node
            self.analyse(left)
            self.analyse(right)
            return 'int'   # relational result is always int (0/1)

        elif kind == 'unary_minus':
            return self.analyse(node[1])

        elif kind == 'num':
            return node[2]   # 'int' or 'float'

        elif kind == 'id':
            info = self.symbol_table.lookup(node[1])
            if info is None:
                self.error(f"Variable '{node[1]}' used before declaration.")
                return 'unknown'
            return info['type']

        elif kind == 'array_access':
            _, name, idx = node
            info = self.symbol_table.lookup(name)
            if info is None:
                self.error(f"Array '{name}' used before declaration.")
                return 'unknown'
            self.analyse(idx)
            return info['type']

        return None

    # ── Type helpers ─────────────────────────────────────
    def _result_type(self, t1, t2):
        if t1 == 'float' or t2 == 'float':
            return 'float'
        return 'int'

    def _check_assign_compat(self, lhs_type, rhs_type, name):
        if rhs_type is None or rhs_type == 'unknown':
            return
        if lhs_type == 'int' and rhs_type == 'float':
            self.error(f"Type mismatch: cannot assign float to int variable '{name}'.")
