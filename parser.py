from ply import yacc
from lexer import tokens

# Precedencia de operadores (de menor a mayor)
precedence = (
    ('right', 'QUESTION', 'COLON'),  # Operador ternario
    ('left', 'OR'),
    ('left', 'AND'),
    ('right', 'NOT'),
    ('nonassoc', 'LESS', 'GREATER', 'LESSEQUAL', 'GREATEREQUAL', 'EQUALS', 'NOTEQUAL'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'MOD'),
    ('right', 'POWER'),
    ('right', 'UMINUS', 'UPLUS'),  # Operadores unarios
    ('left', 'INCREMENT', 'DECREMENT'),
)

def p_program(p):
    '''program : statements'''
    p[0] = ('inicio', p[1])

def p_statements(p):
    '''statements : statement
                 | statements statement'''
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[1].append(p[2])
        p[0] = p[1]

def p_statement(p):
    '''statement : if_statement
                | while_statement
                | for_statement
                | print_statement
                | assign_statement
                | array_assign_statement
                | expression_statement
                | NEWLINE'''
    p[0] = p[1]

def p_expression_statement(p):
    '''expression_statement : expression SEMICOLON'''
    p[0] = ('expr_stmt', p[1])

def p_assign_statement(p):
    'assign_statement : IDENTIFIER ASSIGN expression SEMICOLON'
    p[0] = ('assign', p[1], p[3])

def p_array_assign_statement(p):
    'array_assign_statement : IDENTIFIER LBRACKET expression RBRACKET ARRAY_ASSIGN expression SEMICOLON'
    p[0] = ('array_assign', p[1], p[3], p[6])

def p_expression_array(p):
    'expression : IDENTIFIER LBRACKET expression RBRACKET'
    p[0] = ('array_access', p[1], p[3])

# Expresión ternaria
def p_expression_ternary(p):
    'expression : expression QUESTION expression COLON expression'
    p[0] = ('ternary', p[1], p[3], p[5])

# Operadores lógicos
def p_expression_logical(p):
    '''expression : expression AND expression
                 | expression OR expression
                 | NOT expression'''
    if len(p) == 4:
        p[0] = ('logop', p[2], p[1], p[3])
    else:
        p[0] = ('logop', 'NOT', p[2])

# Operadores de comparación
def p_expression_comparison(p):
    '''expression : expression LESS expression
                 | expression GREATER expression
                 | expression LESSEQUAL expression
                 | expression GREATEREQUAL expression
                 | expression EQUALS expression
                 | expression NOTEQUAL expression'''
    p[0] = ('logop', p[2], p[1], p[3])

def p_if_statement(p):
    '''if_statement : IF LPAREN expression RPAREN THEN LBRACE statements RBRACE
                   | IF LPAREN expression RPAREN THEN LBRACE statements RBRACE ELSE LBRACE statements RBRACE'''
    if len(p) == 9:
        p[0] = ('if', p[3], p[7])
    else:
        p[0] = ('if_else', p[3], p[7], p[11])

def p_while_statement(p):
    'while_statement : WHILE LPAREN expression RPAREN LBRACE statements RBRACE'
    p[0] = ('while', p[3], p[6])

def p_for_statement(p):
    'for_statement : FOR LPAREN IDENTIFIER IN expression TO expression RPAREN LBRACE statements RBRACE'
    p[0] = ('for', p[3], p[5], p[7], p[10])

def p_print_statement(p):
    'print_statement : PRINT LPAREN expression RPAREN SEMICOLON'
    p[0] = ('print', p[3])

# Operadores binarios aritméticos
def p_expression_binop(p):
    '''expression : expression PLUS expression
                 | expression MINUS expression
                 | expression TIMES expression
                 | expression DIVIDE expression
                 | expression MOD expression
                 | expression POWER expression'''
    p[0] = ('binop', p[2], p[1], p[3])

# Operadores unarios
def p_expression_unary(p):
    '''expression : MINUS expression %prec UMINUS
                 | PLUS expression %prec UPLUS'''
    p[0] = ('unary', p[1], p[2])

# Operadores de incremento/decremento (prefijo)
def p_expression_increment_prefix(p):
    '''expression : INCREMENT IDENTIFIER
                 | DECREMENT IDENTIFIER'''
    p[0] = ('prefix', p[1], p[2])

# Operadores de incremento/decremento (postfijo)
def p_expression_increment_postfix(p):
    '''expression : IDENTIFIER INCREMENT
                 | IDENTIFIER DECREMENT'''
    p[0] = ('postfix', p[2], p[1])

# Funciones matemáticas con un argumento
def p_expression_function_single(p):
    '''expression : SIN LPAREN expression RPAREN
                 | COS LPAREN expression RPAREN
                 | TAN LPAREN expression RPAREN
                 | SQRT LPAREN expression RPAREN
                 | ABS LPAREN expression RPAREN
                 | LOG LPAREN expression RPAREN
                 | EXP LPAREN expression RPAREN
                 | FLOOR LPAREN expression RPAREN
                 | CEIL LPAREN expression RPAREN
                 | ROUND LPAREN expression RPAREN'''
    p[0] = ('function', p[1], [p[3]])

# Funciones matemáticas con dos argumentos
def p_expression_function_double(p):
    '''expression : POW LPAREN expression COMMA expression RPAREN
                 | MIN LPAREN expression COMMA expression RPAREN
                 | MAX LPAREN expression COMMA expression RPAREN'''
    p[0] = ('function', p[1], [p[3], p[5]])

# Expresiones entre paréntesis
def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]

# Valores literales
def p_expression_number(p):
    'expression : NUMBER'
    p[0] = ('number', p[1])

def p_expression_float(p):
    'expression : FLOAT'
    p[0] = ('float', p[1])

def p_expression_string(p):
    'expression : STRING'
    p[0] = ('string', p[1])

def p_expression_identifier(p):
    'expression : IDENTIFIER'
    p[0] = ('var', p[1])

# Manejo de errores mejorado
def p_error(p):
    if p:
        print(f"Error de sintaxis en '{p.value}' (tipo: {p.type}), línea {p.lineno}, posición {p.lexpos}")
        print(f"Se esperaba uno de los siguientes tokens después del último token válido")
    else:
        print("Error de sintaxis: Fin de archivo inesperado")
        print("Verifica que todas las llaves, paréntesis y corchetes estén balanceados")

parser = yacc.yacc()