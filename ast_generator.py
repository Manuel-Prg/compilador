# ast_generator.py
import graphviz

def generar_arbol(nodo, dot=None, parent=None):
    if dot is None:
        dot = graphviz.Digraph()
        # Configuración visual mejorada
        dot.attr('node', shape='box', style='rounded,filled', fontname='Arial', fontsize='10')
        dot.attr('edge', fontname='Arial', fontsize='9')
        dot.attr(rankdir='TB')
    
    if nodo is None:
        return dot

    nodo_id = str(id(nodo))

    if isinstance(nodo, tuple):
        tipo = nodo[0]
        
        # Expresión ternaria
        if tipo == "ternary":
            dot.node(nodo_id, "?:", fillcolor='#FFE4B5', color='#FF8C00')
            if parent:
                dot.edge(parent, nodo_id)
            
            cond_id = str(id(nodo)) + "_cond"
            dot.node(cond_id, "condición", fillcolor='#E0E0E0')
            dot.edge(nodo_id, cond_id)
            generar_arbol(nodo[1], dot, cond_id)
            
            true_id = str(id(nodo)) + "_true"
            dot.node(true_id, "si verdadero", fillcolor='#90EE90')
            dot.edge(nodo_id, true_id)
            generar_arbol(nodo[2], dot, true_id)
            
            false_id = str(id(nodo)) + "_false"
            dot.node(false_id, "si falso", fillcolor='#FFB6C1')
            dot.edge(nodo_id, false_id)
            generar_arbol(nodo[3], dot, false_id)
        
        # Funciones matemáticas
        elif tipo == "function":
            func_name = nodo[1].upper()
            dot.node(nodo_id, func_name, fillcolor='#87CEEB', color='#4682B4')
            if parent:
                dot.edge(parent, nodo_id)
            
            for i, arg in enumerate(nodo[2]):
                arg_id = str(id(nodo)) + f"_arg{i}"
                dot.node(arg_id, f"arg{i+1}", fillcolor='#E0E0E0')
                dot.edge(nodo_id, arg_id)
                generar_arbol(arg, dot, arg_id)
        
        # Operadores unarios
        elif tipo == "unary":
            operador = nodo[1]
            etiqueta = f"unary {operador}"
            dot.node(nodo_id, etiqueta, fillcolor='#DDA0DD')
            if parent:
                dot.edge(parent, nodo_id)
            generar_arbol(nodo[2], dot, nodo_id)
        
        # Incremento/decremento prefijo
        elif tipo == "prefix":
            operador = nodo[1]
            dot.node(nodo_id, f"prefix {operador}", fillcolor='#F0E68C')
            if parent:
                dot.edge(parent, nodo_id)
            var_id = str(id(nodo)) + "_var"
            dot.node(var_id, nodo[2], fillcolor='#98FB98')
            dot.edge(nodo_id, var_id)
        
        # Incremento/decremento postfijo
        elif tipo == "postfix":
            operador = nodo[1]
            dot.node(nodo_id, f"postfix {operador}", fillcolor='#F0E68C')
            if parent:
                dot.edge(parent, nodo_id)
            var_id = str(id(nodo)) + "_var"
            dot.node(var_id, nodo[2], fillcolor='#98FB98')
            dot.edge(nodo_id, var_id)
        
        # Número decimal
        elif tipo == "float":
            dot.node(nodo_id, str(nodo[1]), fillcolor='#FFE4E1', color='#CD5C5C')
            if parent:
                dot.edge(parent, nodo_id)
        
        # Statement de expresión
        elif tipo == "expr_stmt":
            dot.node(nodo_id, "expr;", fillcolor='#E6E6FA')
            if parent:
                dot.edge(parent, nodo_id)
            generar_arbol(nodo[1], dot, nodo_id)
        
        # Asignación de arreglo
        elif tipo == "array_assign":
            dot.node(nodo_id, ":=", fillcolor='#FFD700')
            if parent:
                dot.edge(parent, nodo_id)
            
            array_id = str(id(nodo)) + "_array"
            dot.node(array_id, "[]", fillcolor='#FFA500')
            dot.edge(nodo_id, array_id)
            
            var_id = str(id(nodo)) + "_var"
            dot.node(var_id, nodo[1], fillcolor='#98FB98')
            dot.edge(array_id, var_id)
            
            generar_arbol(nodo[2], dot, array_id)
            generar_arbol(nodo[3], dot, nodo_id)
            
        # Acceso a arreglo
        elif tipo == "array_access":
            dot.node(nodo_id, "[]", fillcolor='#FFA500')
            if parent:
                dot.edge(parent, nodo_id)
            
            id_node = str(id(nodo)) + "_id"
            dot.node(id_node, nodo[1], fillcolor='#98FB98')
            dot.edge(nodo_id, id_node)
            
            generar_arbol(nodo[2], dot, nodo_id)
        
        # Operadores binarios
        elif tipo == "binop":
            dot.node(nodo_id, str(nodo[1]), fillcolor='#ADD8E6')
            if parent:
                dot.edge(parent, nodo_id)
            for subnodo in nodo[2:]:
                generar_arbol(subnodo, dot, nodo_id)
        
        # Operadores lógicos
        elif tipo == "logop":
            operador = nodo[1]
            if operador == "&&":
                etiqueta = "AND"
            elif operador == "||":
                etiqueta = "OR"
            elif operador == "!":
                etiqueta = "NOT"
            else:
                etiqueta = operador
                
            dot.node(nodo_id, etiqueta, fillcolor='#FFB6C1')
            if parent:
                dot.edge(parent, nodo_id)
            
            if len(nodo) > 3:
                generar_arbol(nodo[2], dot, nodo_id)
                generar_arbol(nodo[3], dot, nodo_id)
            else:
                generar_arbol(nodo[2], dot, nodo_id)
                
        # Valores literales
        elif tipo in ["number", "string", "var"]:
            if tipo == "number":
                color = '#E0FFE0'
            elif tipo == "string":
                color = '#FFFACD'
            else:  # var
                color = '#98FB98'
            
            dot.node(nodo_id, str(nodo[1]), fillcolor=color)
            if parent:
                dot.edge(parent, nodo_id)
                
        # Asignación
        elif tipo == "assign":
            dot.node(nodo_id, "=", fillcolor='#FFD700')
            if parent:
                dot.edge(parent, nodo_id)
            var_id = str(id(nodo)) + "_var"
            dot.node(var_id, nodo[1], fillcolor='#98FB98')
            dot.edge(nodo_id, var_id)
            generar_arbol(nodo[2], dot, nodo_id)
            
        # While
        elif tipo == "while":
            dot.node(nodo_id, "WHILE", fillcolor='#DDA0DD')
            if parent:
                dot.edge(parent, nodo_id)
            generar_arbol(nodo[1], dot, nodo_id)
            for stmt in nodo[2]:
                if stmt is not None:
                    generar_arbol(stmt, dot, nodo_id)
                    
        # For
        elif tipo == "for":
            dot.node(nodo_id, "FOR", fillcolor='#DDA0DD')
            if parent:
                dot.edge(parent, nodo_id)
            var_id = str(id(nodo)) + "_var"
            dot.node(var_id, f"var: {nodo[1]}", fillcolor='#98FB98')
            dot.edge(nodo_id, var_id)
            inicio_id = str(id(nodo)) + "_inicio"
            dot.node(inicio_id, "desde", fillcolor='#E0E0E0')
            dot.edge(nodo_id, inicio_id)
            generar_arbol(nodo[2], dot, inicio_id)
            fin_id = str(id(nodo)) + "_fin"
            dot.node(fin_id, "hasta", fillcolor='#E0E0E0')
            dot.edge(nodo_id, fin_id)
            generar_arbol(nodo[3], dot, fin_id)
            for stmt in nodo[4]:
                if stmt is not None:
                    generar_arbol(stmt, dot, nodo_id)
        
        # If
        elif tipo == "if":
            dot.node(nodo_id, "IF", fillcolor='#87CEFA')
            if parent:
                dot.edge(parent, nodo_id)
            generar_arbol(nodo[1], dot, nodo_id)
            for stmt in nodo[2]:
                if stmt is not None:
                    generar_arbol(stmt, dot, nodo_id)
        
        # If-Else
        elif tipo == "if_else":
            dot.node(nodo_id, "IF-ELSE", fillcolor='#87CEFA')
            if parent:
                dot.edge(parent, nodo_id)
            cond_id = str(id(nodo)) + "_cond"
            dot.node(cond_id, "condición", fillcolor='#E0E0E0')
            dot.edge(nodo_id, cond_id)
            generar_arbol(nodo[1], dot, cond_id)
            if_id = str(id(nodo)) + "_if"
            dot.node(if_id, "IF", fillcolor='#90EE90')
            dot.edge(nodo_id, if_id)
            for stmt in nodo[2]:
                if stmt is not None:
                    generar_arbol(stmt, dot, if_id)
            else_id = str(id(nodo)) + "_else"
            dot.node(else_id, "ELSE", fillcolor='#FFB6C1')
            dot.edge(nodo_id, else_id)
            for stmt in nodo[3]:
                if stmt is not None:
                    generar_arbol(stmt, dot, else_id)
        
        # Print
        elif tipo == "print":
            dot.node(nodo_id, "print", fillcolor='#F0E68C')
            if parent:
                dot.edge(parent, nodo_id)
            generar_arbol(nodo[1], dot, nodo_id)
            
        # Inicio del programa
        elif tipo == "inicio":
            dot.node(nodo_id, "PROGRAMA", fillcolor='#B0C4DE', shape='box', style='rounded,filled,bold')
            for stmt in nodo[1]:
                if stmt is not None:
                    generar_arbol(stmt, dot, nodo_id)
                    
    elif isinstance(nodo, list):
        for subnodo in nodo:
            if subnodo is not None:
                generar_arbol(subnodo, dot, parent)

    return dot