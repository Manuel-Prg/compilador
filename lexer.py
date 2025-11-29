from ply import lex

# Palabras reservadas
reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'print': 'PRINT',
    'then': 'THEN',
    'while': 'WHILE',
    'for': 'FOR',
    'in': 'IN',
    'to': 'TO',
    # Funciones matemáticas
    'sin': 'SIN',
    'cos': 'COS',
    'tan': 'TAN',
    'sqrt': 'SQRT',
    'pow': 'POW',
    'abs': 'ABS',
    'log': 'LOG',
    'exp': 'EXP',
    'floor': 'FLOOR',
    'ceil': 'CEIL',
    'round': 'ROUND',
    'min': 'MIN',
    'max': 'MAX'
}

# Tokens
tokens = (
    'NUMBER', 'FLOAT', 'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MOD', 'POWER',
    'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'STRING', 'IDENTIFIER',
    'LESS', 'GREATER', 'LESSEQUAL', 'GREATEREQUAL', 'EQUALS', 'NOTEQUAL',
    'SEMICOLON', 'NEWLINE', 'ASSIGN', 'AND', 'OR', 'NOT',
    'LBRACKET', 'RBRACKET', 'ARRAY_ASSIGN',
    'INCREMENT', 'DECREMENT', 'QUESTION', 'COLON', 'COMMA'
) + tuple(reserved.values())

# Tokens con expresiones regulares (orden importa para tokens con prefijos comunes)
t_POWER = r'\*\*'
t_INCREMENT = r'\+\+'
t_DECREMENT = r'--'
t_LESSEQUAL = r'<='
t_GREATEREQUAL = r'>='
t_NOTEQUAL = r'!='
t_EQUALS = r'=='
t_ARRAY_ASSIGN = r':='
t_AND = r'&&'
t_OR = r'\|\|'

# Tokens simples
t_PLUS = r'\+'
t_MINUS = r'-'
t_TIMES = r'\*'
t_DIVIDE = r'/'
t_MOD = r'%'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_ASSIGN = r'='
t_LESS = r'<'
t_GREATER = r'>'
t_SEMICOLON = r';'
t_NOT = r'!'
t_LBRACKET = r'\['
t_RBRACKET = r'\]'
t_QUESTION = r'\?'
t_COLON = r':'
t_COMMA = r','

# Ignorar comentarios de una línea
def t_COMMENT_SINGLE(t):
    r'//.*'
    pass  # No retornar nada, ignorar el comentario

# Ignorar comentarios de bloque
def t_COMMENT_MULTI(t):
    r'/\*(.|\n)*?\*/'
    t.lexer.lineno += t.value.count('\n')
    pass  # No retornar nada, ignorar el comentario

# Identificadores y palabras reservadas
def t_IDENTIFIER(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = reserved.get(t.value, 'IDENTIFIER')
    return t

# Cadenas de texto
def t_STRING(t):
    r'\"([^\\\n]|(\\.))*?\"'
    t.value = t.value.strip('"')
    return t

# Números decimales (debe ir antes que NUMBER)
def t_FLOAT(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

# Números enteros
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

# Saltos de línea
def t_NEWLINE(t):
    r'\n+'
    t.lexer.lineno += len(t.value)
    return t

# Ignorar espacios y tabulaciones
t_ignore = ' \t\r'

# Manejo de errores
def t_error(t):
    print(f"Carácter ilegal '{t.value[0]}' en línea {t.lineno}")
    t.lexer.skip(1)

# Crear el lexer
lexer = lex.lex()