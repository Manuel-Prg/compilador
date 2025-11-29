# gui.py - Interfaz Gráfica Moderna para Analizador Semántico
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from lexer import lexer
from parser import parser
from ast_generator import generar_arbol
import os

class ModernAnalyzerGUI:
    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Analizador Semántico - Compiladores")
        self.ventana.geometry("1200x800")
        self.ventana.minsize(1000, 600)
        
        # Variables
        self.tema_oscuro = tk.BooleanVar(value=False)
        self.archivo_actual = None
        self.linea_error = None
        
        # Colores para temas
        self.colores_claro = {
            'bg': '#F5F5F5',
            'fg': '#212121',
            'editor_bg': '#FFFFFF',
            'editor_fg': '#212121',
            'toolbar_bg': '#E0E0E0',
            'button_bg': '#2196F3',
            'button_fg': '#FFFFFF',
            'output_bg': '#FAFAFA',
            'accent': '#2196F3',
            'error': '#F44336',
            'success': '#4CAF50',
            'line_num_bg': '#E8E8E8',
            'line_num_fg': '#757575'
        }
        
        self.colores_oscuro = {
            'bg': '#1E1E1E',
            'fg': '#E0E0E0',
            'editor_bg': '#252526',
            'editor_fg': '#D4D4D4',
            'toolbar_bg': '#2D2D30',
            'button_bg': '#0E639C',
            'button_fg': '#FFFFFF',
            'output_bg': '#1E1E1E',
            'accent': '#007ACC',
            'error': '#F48771',
            'success': '#89D185',
            'line_num_bg': '#2D2D30',
            'line_num_fg': '#858585'
        }
        
        self.colores = self.colores_claro
        
        self.inicializar_gui()
        self.aplicar_tema()
        
    def inicializar_gui(self):
        # Barra de herramientas superior
        self.crear_toolbar()
        
        # Panel principal con divisor
        self.panel_principal = tk.PanedWindow(self.ventana, orient=tk.HORIZONTAL, 
                                             sashwidth=5, bg=self.colores['bg'])
        self.panel_principal.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel izquierdo - Editor
        self.crear_panel_editor()
        
        # Panel derecho - Resultados
        self.crear_panel_resultados()
        
        # Barra de estado
        self.crear_barra_estado()
        
        # Cargar ejemplo inicial
        self.cargar_ejemplo_basico()
        
    def crear_toolbar(self):
        toolbar = tk.Frame(self.ventana, bg=self.colores['toolbar_bg'], height=50)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # Botones de archivo
        btn_nuevo = tk.Button(toolbar, text="📄 Nuevo", command=self.nuevo_archivo,
                             bg=self.colores['button_bg'], fg=self.colores['button_fg'],
                             relief=tk.FLAT, padx=15, pady=8, cursor='hand2')
        btn_nuevo.pack(side=tk.LEFT, padx=5, pady=5)
        
        btn_abrir = tk.Button(toolbar, text="📂 Abrir", command=self.abrir_archivo,
                             bg=self.colores['button_bg'], fg=self.colores['button_fg'],
                             relief=tk.FLAT, padx=15, pady=8, cursor='hand2')
        btn_abrir.pack(side=tk.LEFT, padx=5, pady=5)
        
        btn_guardar = tk.Button(toolbar, text="💾 Guardar", command=self.guardar_archivo,
                               bg=self.colores['button_bg'], fg=self.colores['button_fg'],
                               relief=tk.FLAT, padx=15, pady=8, cursor='hand2')
        btn_guardar.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Separador
        tk.Frame(toolbar, width=2, bg=self.colores['fg']).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Botón analizar (destacado)
        btn_analizar = tk.Button(toolbar, text="▶ Analizar", command=self.analizar_codigo,
                                bg=self.colores['success'], fg='#FFFFFF',
                                relief=tk.FLAT, padx=20, pady=8, font=('Arial', 10, 'bold'),
                                cursor='hand2')
        btn_analizar.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Botón limpiar
        btn_limpiar = tk.Button(toolbar, text="🗑 Limpiar", command=self.limpiar_salida,
                               bg=self.colores['error'], fg='#FFFFFF',
                               relief=tk.FLAT, padx=15, pady=8, cursor='hand2')
        btn_limpiar.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Separador
        tk.Frame(toolbar, width=2, bg=self.colores['fg']).pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        # Menú de ejemplos
        tk.Label(toolbar, text="Ejemplos:", bg=self.colores['toolbar_bg'],
                fg=self.colores['fg']).pack(side=tk.LEFT, padx=5)
        
        self.combo_ejemplos = ttk.Combobox(toolbar, values=[
            "Básico", "Funciones Matemáticas", "Expresiones Ternarias",
            "Bucles y Condicionales", "Operadores Avanzados"
        ], state='readonly', width=20)
        self.combo_ejemplos.set("Básico")
        self.combo_ejemplos.bind('<<ComboboxSelected>>', self.cargar_ejemplo)
        self.combo_ejemplos.pack(side=tk.LEFT, padx=5)
        
        # Toggle tema (derecha)
        self.btn_tema = tk.Checkbutton(toolbar, text="🌙 Tema Oscuro", variable=self.tema_oscuro,
                                      command=self.cambiar_tema, bg=self.colores['toolbar_bg'],
                                      fg=self.colores['fg'], selectcolor=self.colores['toolbar_bg'],
                                      cursor='hand2')
        self.btn_tema.pack(side=tk.RIGHT, padx=10)
        
    def crear_panel_editor(self):
        frame_editor = tk.Frame(self.panel_principal, bg=self.colores['bg'])
        
        # Título
        tk.Label(frame_editor, text="Editor de Código", font=('Arial', 12, 'bold'),
                bg=self.colores['bg'], fg=self.colores['fg']).pack(pady=5)
        
        # Frame para editor con números de línea
        editor_container = tk.Frame(frame_editor, bg=self.colores['editor_bg'])
        editor_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Números de línea
        self.line_numbers = tk.Text(editor_container, width=4, padx=5, takefocus=0,
                                    border=0, background=self.colores['line_num_bg'],
                                    foreground=self.colores['line_num_fg'],
                                    state='disabled', wrap='none')
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        # Editor de texto
        self.editor = scrolledtext.ScrolledText(editor_container, wrap=tk.NONE,
                                               font=('Consolas', 11),
                                               bg=self.colores['editor_bg'],
                                               fg=self.colores['editor_fg'],
                                               insertbackground=self.colores['accent'],
                                               selectbackground=self.colores['accent'],
                                               selectforeground='#FFFFFF',
                                               undo=True, maxundo=-1)
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind para actualizar números de línea
        self.editor.bind('<KeyRelease>', self.actualizar_numeros_linea)
        self.editor.bind('<MouseWheel>', self.actualizar_numeros_linea)
        
        self.panel_principal.add(frame_editor)
        
    def crear_panel_resultados(self):
        frame_resultados = tk.Frame(self.panel_principal, bg=self.colores['bg'])
        
        # Título
        tk.Label(frame_resultados, text="Resultados del Análisis", font=('Arial', 12, 'bold'),
                bg=self.colores['bg'], fg=self.colores['fg']).pack(pady=5)
        
        # Notebook para pestañas
        self.notebook = ttk.Notebook(frame_resultados)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Pestaña de Tokens
        self.frame_tokens = tk.Frame(self.notebook, bg=self.colores['output_bg'])
        self.texto_tokens = scrolledtext.ScrolledText(self.frame_tokens, wrap=tk.WORD,
                                                      font=('Consolas', 10),
                                                      bg=self.colores['output_bg'],
                                                      fg=self.colores['fg'],
                                                      state='disabled')
        self.texto_tokens.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.notebook.add(self.frame_tokens, text="🔤 Tokens")
        
        # Pestaña de Árbol Sintáctico
        self.frame_arbol = tk.Frame(self.notebook, bg=self.colores['output_bg'])
        self.texto_arbol = scrolledtext.ScrolledText(self.frame_arbol, wrap=tk.WORD,
                                                     font=('Consolas', 10),
                                                     bg=self.colores['output_bg'],
                                                     fg=self.colores['fg'],
                                                     state='disabled')
        self.texto_arbol.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.notebook.add(self.frame_arbol, text="🌳 Árbol Sintáctico")
        
        # Pestaña de Errores
        self.frame_errores = tk.Frame(self.notebook, bg=self.colores['output_bg'])
        self.texto_errores = scrolledtext.ScrolledText(self.frame_errores, wrap=tk.WORD,
                                                       font=('Consolas', 10),
                                                       bg=self.colores['output_bg'],
                                                       fg=self.colores['error'],
                                                       state='disabled')
        self.texto_errores.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.notebook.add(self.frame_errores, text="⚠ Errores")
        
        # Pestaña de Estadísticas
        self.frame_stats = tk.Frame(self.notebook, bg=self.colores['output_bg'])
        self.texto_stats = scrolledtext.ScrolledText(self.frame_stats, wrap=tk.WORD,
                                                     font=('Consolas', 10),
                                                     bg=self.colores['output_bg'],
                                                     fg=self.colores['fg'],
                                                     state='disabled')
        self.texto_stats.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.notebook.add(self.frame_stats, text="📊 Estadísticas")
        
        self.panel_principal.add(frame_resultados)
        
    def crear_barra_estado(self):
        self.barra_estado = tk.Label(self.ventana, text="Listo", bd=1, relief=tk.SUNKEN,
                                    anchor=tk.W, bg=self.colores['toolbar_bg'],
                                    fg=self.colores['fg'], font=('Arial', 9))
        self.barra_estado.pack(side=tk.BOTTOM, fill=tk.X)
        
    def actualizar_numeros_linea(self, event=None):
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', tk.END)
        
        lineas = self.editor.get('1.0', tk.END).split('\n')
        numeros = '\n'.join(str(i) for i in range(1, len(lineas)))
        
        self.line_numbers.insert('1.0', numeros)
        self.line_numbers.config(state='disabled')
        
    def cambiar_tema(self):
        if self.tema_oscuro.get():
            self.colores = self.colores_oscuro
            self.btn_tema.config(text="☀ Tema Claro")
        else:
            self.colores = self.colores_claro
            self.btn_tema.config(text="🌙 Tema Oscuro")
        self.aplicar_tema()
        
    def aplicar_tema(self):
        # Aplicar colores a todos los widgets
        self.ventana.config(bg=self.colores['bg'])
        self.panel_principal.config(bg=self.colores['bg'])
        
        # Actualizar editor
        self.editor.config(bg=self.colores['editor_bg'], fg=self.colores['editor_fg'],
                          insertbackground=self.colores['accent'])
        self.line_numbers.config(bg=self.colores['line_num_bg'], fg=self.colores['line_num_fg'])
        
        # Actualizar áreas de salida
        for texto in [self.texto_tokens, self.texto_arbol, self.texto_stats]:
            texto.config(bg=self.colores['output_bg'], fg=self.colores['fg'])
        self.texto_errores.config(bg=self.colores['output_bg'], fg=self.colores['error'])
        
    def analizar_codigo(self):
        codigo = self.editor.get('1.0', tk.END).strip()
        if not codigo:
            messagebox.showwarning("Advertencia", "No hay código para analizar")
            return
            
        # Limpiar salidas anteriores
        self.limpiar_salida()
        self.barra_estado.config(text="Analizando...", fg=self.colores['accent'])
        self.ventana.update()
        
        try:
            # Análisis léxico
            lexer.input(codigo)
            tokens_detectados = []
            num_tokens = 0
            
            while True:
                tok = lexer.token()
                if not tok:
                    break
                if tok.type != 'NEWLINE':
                    tokens_detectados.append(f"{tok.type:20} → {tok.value}")
                    num_tokens += 1
            
            # Mostrar tokens
            self.texto_tokens.config(state='normal')
            self.texto_tokens.insert(tk.END, "═" * 50 + "\n")
            self.texto_tokens.insert(tk.END, "  ANÁLISIS LÉXICO - TOKENS DETECTADOS\n")
            self.texto_tokens.insert(tk.END, "═" * 50 + "\n\n")
            self.texto_tokens.insert(tk.END, '\n'.join(tokens_detectados))
            self.texto_tokens.config(state='disabled')
            
            # Análisis sintáctico
            resultado = parser.parse(codigo, lexer=lexer)
            
            if resultado:
                self.texto_arbol.config(state='normal')
                self.texto_arbol.insert(tk.END, "═" * 50 + "\n")
                self.texto_arbol.insert(tk.END, "  ANÁLISIS SINTÁCTICO EXITOSO\n")
                self.texto_arbol.insert(tk.END, "═" * 50 + "\n\n")
                self.texto_arbol.insert(tk.END, "✓ La expresión es sintácticamente válida\n\n")
                
                # Generar árbol
                dot = generar_arbol(resultado)
                dot.render('arbol', view=True, cleanup=True)
                self.texto_arbol.insert(tk.END, "✓ Árbol de sintaxis generado: arbol.pdf\n")
                self.texto_arbol.insert(tk.END, "\nEl árbol se ha abierto automáticamente.\n")
                self.texto_arbol.config(state='disabled')
                
                # Estadísticas
                lineas = codigo.split('\n')
                self.texto_stats.config(state='normal')
                self.texto_stats.insert(tk.END, "═" * 50 + "\n")
                self.texto_stats.insert(tk.END, "  ESTADÍSTICAS DEL CÓDIGO\n")
                self.texto_stats.insert(tk.END, "═" * 50 + "\n\n")
                self.texto_stats.insert(tk.END, f"📝 Líneas de código: {len(lineas)}\n")
                self.texto_stats.insert(tk.END, f"🔤 Total de tokens: {num_tokens}\n")
                self.texto_stats.insert(tk.END, f"📊 Caracteres: {len(codigo)}\n")
                self.texto_stats.insert(tk.END, f"\n✓ Análisis completado exitosamente\n")
                self.texto_stats.config(state='disabled')
                
                self.barra_estado.config(text="✓ Análisis completado exitosamente",
                                        fg=self.colores['success'])
            else:
                self.texto_errores.config(state='normal')
                self.texto_errores.insert(tk.END, "⚠ Error en el análisis sintáctico\n")
                self.texto_errores.insert(tk.END, "La expresión contiene errores de sintaxis.\n")
                self.texto_errores.config(state='disabled')
                self.notebook.select(2)  # Cambiar a pestaña de errores
                self.barra_estado.config(text="✗ Error en el análisis", fg=self.colores['error'])
                
        except Exception as e:
            self.texto_errores.config(state='normal')
            self.texto_errores.insert(tk.END, f"⚠ Error durante el análisis:\n\n{str(e)}\n")
            self.texto_errores.config(state='disabled')
            self.notebook.select(2)
            self.barra_estado.config(text="✗ Error en el análisis", fg=self.colores['error'])
            
    def limpiar_salida(self):
        for texto in [self.texto_tokens, self.texto_arbol, self.texto_errores, self.texto_stats]:
            texto.config(state='normal')
            texto.delete('1.0', tk.END)
            texto.config(state='disabled')
            
    def nuevo_archivo(self):
        if messagebox.askyesno("Nuevo Archivo", "¿Desea crear un nuevo archivo?"):
            self.editor.delete('1.0', tk.END)
            self.archivo_actual = None
            self.limpiar_salida()
            self.actualizar_numeros_linea()
            self.barra_estado.config(text="Nuevo archivo", fg=self.colores['fg'])
            
    def abrir_archivo(self):
        archivo = filedialog.askopenfilename(
            title="Abrir archivo",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if archivo:
            with open(archivo, 'r', encoding='utf-8') as f:
                contenido = f.read()
            self.editor.delete('1.0', tk.END)
            self.editor.insert('1.0', contenido)
            self.archivo_actual = archivo
            self.actualizar_numeros_linea()
            self.barra_estado.config(text=f"Archivo: {os.path.basename(archivo)}",
                                    fg=self.colores['fg'])
            
    def guardar_archivo(self):
        if self.archivo_actual:
            with open(self.archivo_actual, 'w', encoding='utf-8') as f:
                f.write(self.editor.get('1.0', tk.END))
            self.barra_estado.config(text=f"✓ Guardado: {os.path.basename(self.archivo_actual)}",
                                    fg=self.colores['success'])
        else:
            self.guardar_como()
            
    def guardar_como(self):
        archivo = filedialog.asksaveasfilename(
            title="Guardar como",
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        if archivo:
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(self.editor.get('1.0', tk.END))
            self.archivo_actual = archivo
            self.barra_estado.config(text=f"✓ Guardado: {os.path.basename(archivo)}",
                                    fg=self.colores['success'])
            
    def cargar_ejemplo(self, event=None):
        ejemplo = self.combo_ejemplos.get()
        ejemplos = {
            "Básico": """// Ejemplo básico
x = 10;
y = 20;
resultado = x + y * 2;
print(resultado);
""",
            "Funciones Matemáticas": """// Funciones matemáticas
angulo = 3.14159 / 2;
seno = sin(angulo);
coseno = cos(angulo);
raiz = sqrt(16.0);
potencia = pow(2, 8);
valor_abs = abs(-5.5);
print(seno);
print(raiz);
""",
            "Expresiones Ternarias": """// Operador ternario
a = 10;
b = 20;
max = (a > b) ? a : b;
min = (a < b) ? a : b;
print(max);
""",
            "Bucles y Condicionales": """// Estructuras de control
x = 15;

if (x > 10) then {
    print("Mayor que 10");
} else {
    print("Menor o igual a 10");
}

for (i in 1 to 5) {
    print(i);
}

contador = 0;
while (contador < 3) {
    print(contador);
    contador++;
}
""",
            "Operadores Avanzados": """// Operadores avanzados
x = 10;
y = 3;

// Operadores aritméticos
suma = x + y;
resta = x - y;
mult = x * y;
div = x / y;
modulo = x % y;
potencia = x ** 2;

// Operadores de comparación
mayor = x > y;
menor_igual = x <= y;
diferente = x != y;

// Incremento/decremento
x++;
y--;

// Expresiones complejas
resultado = (x + y) * 2 - sqrt(25.0);
print(resultado);
"""
        }
        
        self.editor.delete('1.0', tk.END)
        self.editor.insert('1.0', ejemplos.get(ejemplo, ejemplos["Básico"]))
        self.actualizar_numeros_linea()
        self.limpiar_salida()
        
    def cargar_ejemplo_basico(self):
        self.cargar_ejemplo()
        
    def iniciar(self):
        self.actualizar_numeros_linea()
        self.ventana.mainloop()

if __name__ == "__main__":
    app = ModernAnalyzerGUI()
    app.iniciar()