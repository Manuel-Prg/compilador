import tkinter as tk
from ply import lex, yacc
import graphviz

# --- Definición de tokens para el lexer ---
reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'print': 'PRINT',
    'then': 'THEN',
}

tokens = (
    'NUMBER', 
    'PLUS', 
    'MINUS', 
    'TIMES', 
    'DIVIDE', 
    'LPAREN', 
    'RPAREN',
    'LBRACE', 
    'RBRACE', 
    'STRING', 
    'IDENTIFIER', 
    'LESS', 
    'GREATER', 
    'EQUALS', 
    'SEMICOLON',
    'NEWLINE'  # Añadimos token para salto de línea
) + tuple(reserved.values())

# Expresiones regulares para tokens simples
t_PLUS = r'\+'
t_MINUS = r'-'
t_TIMES = r'\*'
t_DIVIDE = r'/'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_EQUALS = r'=='
t_LESS = r'<'
t_GREATER = r'>'
t_SEMICOLON = r';'


# Identificadores y palabras reservadas
def t_IDENTIFIER(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = reserved.get(t.value, 'IDENTIFIER')
    return t

# Expresión regular para cadenas de texto
def t_STRING(t):
    r'\".*?\"'
    t.value = t.value.strip('"')
    return t

# Expresión regular para números
def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

# Manejo mejorado de saltos de línea
def t_NEWLINE(t):
    r'\n+'
    t.lexer.lineno += len(t.value)
    return t

# Ignorar espacios y tabulaciones
t_ignore = ' \t'

def t_error(t):
    print(f"Token ilegal: {t.value[0]}")
    t.lexer.skip(1)

# Crear el lexer
lexer = lex.lex()

# --- Definición de la gramática ---
precedence = (
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
)

def p_program(p):
    '''program : statements
               | statements NEWLINE'''  # Permitimos salto de línea al final
    p[0] = ('inicio', p[1])

def p_statements(p):
    '''statements : statement
                 | statements NEWLINE statement
                 | statements statement'''
    if len(p) == 2:
        p[0] = [p[1]]
    elif len(p) == 3:
        p[1].append(p[2])
        p[0] = p[1]
    else:
        p[1].append(p[3])  # Para el caso de statements NEWLINE statement
        p[0] = p[1]

def p_empty_statement(p):
    '''statement : NEWLINE'''
    p[0] = None

def p_statement(p):
    '''statement : if_statement
                | print_statement
                | expression SEMICOLON'''
    p[0] = p[1]

def p_if_statement(p):
    '''if_statement : IF LPAREN expression RPAREN THEN block
                   | IF LPAREN expression RPAREN THEN block ELSE block'''
    if len(p) == 7:
        p[0] = ('if', p[3], p[6])
    else:
        p[0] = ('if_else', p[3], p[6], p[8])

def p_block(p):
    '''block : LBRACE statements RBRACE
             | LBRACE RBRACE'''
    if len(p) == 4:
        p[0] = ('bloque', p[2])
    else:
        p[0] = ('bloque', [])

def p_print_statement(p):
    'print_statement : PRINT LPAREN expression RPAREN SEMICOLON'
    p[0] = ('imprimir', p[3])

def p_expression_binop(p):
    '''expression : expression PLUS expression
                 | expression MINUS expression
                 | expression TIMES expression
                 | expression DIVIDE expression
                 | expression LESS expression
                 | expression GREATER expression
                 | expression EQUALS expression'''
    p[0] = ('binop', p[2], p[1], p[3])

def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]

def p_expression_literal(p):
    '''expression : NUMBER
                 | STRING'''
    p[0] = ('literal', p[1])

def p_expression_identifier(p):
    'expression : IDENTIFIER'
    p[0] = ('variable', p[1])

def p_error(p):
    if p:
        print(f"Error de sintaxis en '{p.value}', línea {p.lineno}")
    else:
        print("Error de sintaxis: Fin de archivo inesperado")


# Función para generar el árbol
def generar_arbol(nodo, dot=None, parent=None):
    if dot is None:
        dot = graphviz.Digraph()
    if nodo is None:
        return dot

    nodo_id = str(id(nodo))

    if isinstance(nodo, tuple):
        if nodo[0] == "binop":
            etiqueta = nodo[1]
            dot.node(nodo_id, etiqueta)
            if parent:
                dot.edge(parent, nodo_id)
            for subnodo in nodo[2:]:
                generar_arbol(subnodo, dot, nodo_id)
        elif nodo[0] == "if":
            dot.node(nodo_id, "IF")
            if parent:
                dot.edge(parent, nodo_id)
            
            # Condición
            cond_id = str(id(nodo)) + "_cond"
            dot.node(cond_id, "condición")
            dot.edge(nodo_id, cond_id)
            generar_arbol(nodo[1], dot, cond_id)
            
            # Bloque then
            then_id = str(id(nodo)) + "_then"
            dot.node(then_id, "then")
            dot.edge(nodo_id, then_id)
            generar_arbol(nodo[2], dot, then_id)
        
        elif nodo[0] == "if_else":
            dot.node(nodo_id, "IF-ELSE")
            if parent:
                dot.edge(parent, nodo_id)
            
            # Condición
            cond_id = str(id(nodo)) + "_cond"
            dot.node(cond_id, "condición")
            dot.edge(nodo_id, cond_id)
            generar_arbol(nodo[1], dot, cond_id)
            
            # Bloque then
            then_id = str(id(nodo)) + "_then"
            dot.node(then_id, "then")
            dot.edge(nodo_id, then_id)
            generar_arbol(nodo[2], dot, then_id)
            
            # Bloque else
            else_id = str(id(nodo)) + "_else"
            dot.node(else_id, "else")
            dot.edge(nodo_id, else_id)
            generar_arbol(nodo[3], dot, else_id)
        
        elif nodo[0] == "literal":
            dot.node(nodo_id, str(nodo[1]))
            if parent:
                dot.edge(parent, nodo_id)
        elif nodo[0] == "variable":
            dot.node(nodo_id, f"var({nodo[1]})")
            if parent:
                dot.edge(parent, nodo_id)
        elif nodo[0] == "bloque":
            dot.node(nodo_id, "bloque")
            if parent:
                dot.edge(parent, nodo_id)
            if len(nodo) > 1:
                generar_arbol(nodo[1], dot, nodo_id)
        elif nodo[0] == "imprimir":
            dot.node(nodo_id, "print")
            if parent:
                dot.edge(parent, nodo_id)
            generar_arbol(nodo[1], dot, nodo_id)
        else:
            dot.node(nodo_id, str(nodo[0]))
            if parent:
                dot.edge(parent, nodo_id)
            for subnodo in nodo[1:]:
                generar_arbol(subnodo, dot, nodo_id)
    elif isinstance(nodo, list):
        for subnodo in nodo:
            generar_arbol(subnodo, dot, parent)
    else:
        dot.node(nodo_id, str(nodo))
        if parent:
            dot.edge(parent, nodo_id)

    return dot

# --- Interfaz gráfica ---
def analizar_ecuacion():
    ecuacion = entrada_ecuacion.get("1.0", "end-1c")  # Quitamos el strip() para mantener los saltos de línea
    texto_salida.delete("1.0", tk.END)

    try:
        # Análisis léxico
        lexer.input(ecuacion)
        tokens_detectados = []
        while True:
            tok = lexer.token()
            if not tok:
                break
            if tok.type != 'NEWLINE':  # Opcional: no mostrar los tokens de salto de línea
                tokens_detectados.append(f"{tok.type}({tok.value})")

        texto_salida.insert(tk.END, "Tokens detectados:\n" + "\n".join(tokens_detectados) + "\n\n")

        # Análisis sintáctico
        resultado = parser.parse(ecuacion)
        if resultado:
            texto_salida.insert(tk.END, "Análisis Sintáctico:\nLa expresión es válida.\n\n")
            dot = generar_arbol(resultado)
            dot.render('arbol', view=True)
            texto_salida.insert(tk.END, "Árbol de sintaxis generado: arbol.pdf\n")
        else:
            texto_salida.insert(tk.END, "Error en el análisis sintáctico: Expresión inválida.\n")
    except Exception as e:
        texto_salida.insert(tk.END, f"Error durante el análisis: {e}\n")


# Configuración de la ventana principal
ventana = tk.Tk()
ventana.title("Analizador de Expresiones")
ventana.geometry("500x600")

# Entrada de texto para la expresión
tk.Label(ventana, text="Introduce la expresión a analizar:").pack(pady=5)
entrada_ecuacion = tk.Text(ventana, height=10, width=50)
entrada_ecuacion.pack(pady=10)

# Botón para analizar
boton_analizar = tk.Button(ventana, text="Analizar", command=analizar_ecuacion, bg="lightblue")
boton_analizar.pack(pady=10)

# Área de salida para los resultados
tk.Label(ventana, text="Resultados del análisis:").pack(pady=5)
texto_salida = tk.Text(ventana, height=20, width=50, state="normal", bg="lightgray")
texto_salida.pack(pady=10)

# Crear el parser y ejecutar la interfaz
parser = yacc.yacc()
ventana.mainloop()