import ply.lex as lex

# ─────────────────────────────────────────────
#  Reserved keywords
# ─────────────────────────────────────────────
reserved = {
    'int'   : 'INT',
    'float' : 'FLOAT',
    'if'    : 'IF',
    'else'  : 'ELSE',
    'while' : 'WHILE',
    'for'   : 'FOR',
    'print' : 'PRINT',
    'return': 'RETURN',
}

# ─────────────────────────────────────────────
#  Token list
# ─────────────────────────────────────────────
tokens = list(reserved.values()) + [
    # Literals
    'ID', 'FLOAT_NUM', 'NUMBER',

    # Arithmetic operators
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MOD',

    # Relational operators
    'LT', 'GT', 'LE', 'GE', 'EQ', 'NEQ',

    # Assignment
    'EQUALS',

    # Delimiters
    'SEMICOLON', 'COMMA',
    'LPAREN', 'RPAREN',
    'LBRACE', 'RBRACE',
    'LBRACKET', 'RBRACKET',
]

# ─────────────────────────────────────────────
#  Simple token regex rules
# ─────────────────────────────────────────────
t_PLUS      = r'\+'
t_MINUS     = r'-'
t_TIMES     = r'\*'
t_DIVIDE    = r'/'
t_MOD       = r'%'

t_LE        = r'<='
t_GE        = r'>='
t_EQ        = r'=='
t_NEQ       = r'!='
t_LT        = r'<'
t_GT        = r'>'

t_EQUALS    = r'='

t_SEMICOLON = r';'
t_COMMA     = r','

t_LPAREN    = r'\('
t_RPAREN    = r'\)'

t_LBRACE    = r'\{'
t_RBRACE    = r'\}'

t_LBRACKET  = r'\['
t_RBRACKET  = r'\]'

# ─────────────────────────────────────────────
#  Float numbers
# ─────────────────────────────────────────────
def t_FLOAT_NUM(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

# ─────────────────────────────────────────────
#  Integer numbers
# ─────────────────────────────────────────────
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

# ─────────────────────────────────────────────
#  Identifiers + keywords
# ─────────────────────────────────────────────
def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'ID')
    return t

# ─────────────────────────────────────────────
#  Ignore spaces and tabs
# ─────────────────────────────────────────────
t_ignore = ' \t'

# ─────────────────────────────────────────────
#  Track line numbers
# ─────────────────────────────────────────────
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# ─────────────────────────────────────────────
#  Single-line comments
# ─────────────────────────────────────────────
def t_COMMENT(t):
    r'//.*'
    pass

# ─────────────────────────────────────────────
#  Error handling
# ─────────────────────────────────────────────
def t_error(t):
    print(f"[LEXER ERROR] Line {t.lineno}: Invalid character '{t.value[0]}'")
    t.lexer.skip(1)

# ─────────────────────────────────────────────
#  Build lexer
# ─────────────────────────────────────────────
lexer = lex.lex()


