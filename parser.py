import ply.yacc as yacc
from lexer import tokens  # noqa: F401  (PLY needs 'tokens' in scope)

# ═══════════════════════════════════════════════════════════
#  Grammar rules → each rule builds an AST node (a tuple)
# ═══════════════════════════════════════════════════════════

# ── Program ──────────────────────────────────────────────
def p_program(p):
    'program : statement_list'
    p[0] = ('program', p[1])

# ── Statement list ────────────────────────────────────────
def p_statement_list_multiple(p):
    'statement_list : statement_list statement'
    p[0] = p[1] + [p[2]]

def p_statement_list_single(p):
    'statement_list : statement'
    p[0] = [p[1]]

# ── Statements ────────────────────────────────────────────
def p_statement(p):
    '''statement : decl_statement
                 | assign_statement
                 | if_statement
                 | while_statement
                 | for_statement
                 | print_statement
                 | block_statement'''
    p[0] = p[1]

# Variable declaration: int x;  OR  int x = expr;
def p_decl_statement_noinit(p):
    'decl_statement : type ID SEMICOLON'
    p[0] = ('decl', p[1], p[2], None)

def p_decl_statement_init(p):
    'decl_statement : type ID EQUALS expression SEMICOLON'
    p[0] = ('decl', p[1], p[2], p[4])

# Array declaration: int arr[10];
def p_decl_array(p):
    'decl_statement : type ID LBRACKET NUMBER RBRACKET SEMICOLON'
    p[0] = ('array_decl', p[1], p[2], p[4])

# Assignment: x = expr;
def p_assign_statement(p):
    'assign_statement : ID EQUALS expression SEMICOLON'
    p[0] = ('assign', p[1], p[3])

# Array element assignment: arr[i] = expr;
def p_assign_array_element(p):
    'assign_statement : ID LBRACKET expression RBRACKET EQUALS expression SEMICOLON'
    p[0] = ('array_assign', p[1], p[3], p[6])

# Type keywords
def p_type(p):
    '''type : INT
            | FLOAT'''
    p[0] = p[1]

# ── if-else ───────────────────────────────────────────────
def p_if_statement(p):
    'if_statement : IF LPAREN expression RPAREN block_statement ELSE block_statement'
    p[0] = ('if_else', p[3], p[5], p[7])

def p_if_statement_no_else(p):
    'if_statement : IF LPAREN expression RPAREN block_statement'
    p[0] = ('if', p[3], p[5])

# ── while loop ────────────────────────────────────────────
def p_while_statement(p):
    'while_statement : WHILE LPAREN expression RPAREN block_statement'
    p[0] = ('while', p[3], p[5])

# ── for loop ──────────────────────────────────────────────
def p_for_statement(p):
    'for_statement : FOR LPAREN for_init expression SEMICOLON for_update RPAREN block_statement'
    p[0] = ('for', p[3], p[4], p[6], p[8])

def p_for_init_decl(p):
    'for_init : type ID EQUALS expression SEMICOLON'
    p[0] = ('decl', p[1], p[2], p[4])

def p_for_init_assign(p):
    'for_init : ID EQUALS expression SEMICOLON'
    p[0] = ('assign', p[1], p[3])

def p_for_update(p):
    'for_update : ID EQUALS expression'
    p[0] = ('assign', p[1], p[3])

# ── Block { ... } ────────────────────────────────────────
def p_block_statement(p):
    'block_statement : LBRACE statement_list RBRACE'
    p[0] = ('block', p[2])

def p_block_statement_empty(p):
    'block_statement : LBRACE RBRACE'
    p[0] = ('block', [])

# ── print() ───────────────────────────────────────────────
def p_print_statement(p):
    'print_statement : PRINT LPAREN expression RPAREN SEMICOLON'
    p[0] = ('print', p[3])

# ── Expressions (with correct precedence via separate rules)
def p_expression_binop(p):
    '''expression : expression PLUS  expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression
                  | expression MOD   expression'''
    p[0] = ('binop', p[2], p[1], p[3])

def p_expression_relop(p):
    '''expression : expression LT  expression
                  | expression GT  expression
                  | expression LE  expression
                  | expression GE  expression
                  | expression EQ  expression
                  | expression NEQ expression'''
    p[0] = ('relop', p[2], p[1], p[3])

def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]

def p_expression_number(p):
    'expression : NUMBER'
    p[0] = ('num', p[1], 'int')

def p_expression_float(p):
    'expression : FLOAT_NUM'
    p[0] = ('num', p[1], 'float')

def p_expression_id(p):
    'expression : ID'
    p[0] = ('id', p[1])

def p_expression_array_access(p):
    'expression : ID LBRACKET expression RBRACKET'
    p[0] = ('array_access', p[1], p[3])

# ── Operator precedence (low → high) ─────────────────────
precedence = (
    ('left', 'LT', 'GT', 'LE', 'GE', 'EQ', 'NEQ'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'MOD'),
    ('right', 'UMINUS'),
)

def p_expression_uminus(p):
    'expression : MINUS expression %prec UMINUS'
    p[0] = ('unary_minus', p[2])

def p_error(p):
    if p:
        print(f"[PARSER ERROR] Line {p.lineno}: Unexpected token '{p.value}'")
    else:
        print("[PARSER ERROR] Unexpected end of input")

# Build the parser
parser = yacc.yacc(debug=False, errorlog=yacc.NullLogger())
