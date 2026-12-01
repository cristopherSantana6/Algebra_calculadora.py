"""Presentación en español de los 131 ejercicios y orientación de resolución.

Este módulo solo traduce metadatos y recomienda controles que existen realmente
en las vistas actuales. No modifica ni ejecuta algoritmos matemáticos.
"""
from __future__ import annotations

import re
from copy import deepcopy

MODULOS = {
    "entrada": "Entrada de Matriz",
    "matrices": "Operaciones Matriciales",
    "matriz_vector": "Matriz por Vector",
    "vectores": "Operaciones de Vectores",
    "lu": "Factorización LU",
    "posicional": "Notación Posicional",
    "errores": "Errores Numéricos",
    "biseccion": "Método de Bisección",
    "newton": "Método de Newton-Raphson",
    "iterativos": "Métodos de Jacobi y Gauss-Seidel",
}

TIPOS_SOLVER = {
    "gauss_jordan": "Sistema de ecuaciones por operaciones elementales",
    "gauss_jordan_parametric": "Sistema lineal con variables básicas y libres",
    "linear_system": "Sistema de ecuaciones lineales",
    "matrix_equation": "Representación matricial de un sistema Ax = b",
    "word_problem_linear_system": "Problema aplicado modelado como sistema lineal",
    "chemical_balance": "Balanceo químico por conservación de átomos y carga",
    "network_flow": "Sistema de conservación de flujos",
    "mixture_linear_system": "Sistema de mezcla y análisis de consistencia",
    "economic_input_output": "Modelo de equilibrio económico",
    "resource_allocation": "Sistema de asignación de recursos",
    "investment_linear_system": "Sistema de distribución de inversiones",
    "linear_combination": "Combinación lineal y espacio generado",
    "parameter_linear_combination": "Combinación lineal con parámetro",
    "vector_equation": "Ecuación vectorial",
    "rref": "Reducción a forma escalonada reducida",
    "rref_classification": "Clasificación de matrices escalonadas",
    "determinant": "Cálculo de determinantes",
    "determinant_independence": "Independencia lineal mediante determinantes",
    "det_product": "Propiedad multiplicativa del determinante",
    "inverse": "Cálculo de matriz inversa",
    "invertibility": "Comprobación de invertibilidad",
    "inverse_adjugate": "Matriz inversa por adjunta y cofactores",
    "inverse_gauss_jordan": "Matriz inversa por Gauss-Jordan",
    "cramer": "Resolución de sistemas por la regla de Cramer",
    "matrix_expression": "Operación matricial compuesta",
    "matrix_property": "Verificación de propiedades matriciales",
    "matrix_distributive": "Propiedad distributiva del producto matriz-vector",
    "matrix_vector": "Producto de una matriz por un vector",
    "vector_operations": "Operaciones con vectores",
    "vector_independence": "Independencia lineal de vectores",
    "polynomial_independence": "Independencia lineal de polinomios",
    "lu_solve": "Factorización LU y resolución por sustitución",
    "positional_notation": "Notación posicional y conversión de bases",
    "differential_error": "Aproximación diferencial y error",
    "true_error": "Error verdadero y error relativo porcentual",
    "maclaurin_exp": "Aproximación mediante serie de Maclaurin",
    "bisection": "Aproximación de raíces por Bisección",
    "newton_raphson": "Aproximación de raíces por Newton-Raphson",
    "jacobi": "Resolución iterativa por Jacobi",
    "gauss_seidel": "Resolución iterativa por Gauss-Seidel",
}

METODOS_SOLVER = {
    "gauss_jordan": ("Eliminación de Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Gauss-Jordan reduce la matriz aumentada hasta su forma escalonada reducida y permite identificar pivotes, variables libres e inconsistencias."),
    "gauss_jordan_parametric": ("Gauss-Jordan con clasificación y variables libres", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "La forma escalonada reducida permite identificar las variables pivote, las libres y la clasificación del sistema."),
    "linear_system": ("Eliminación de Gauss", "Resolver con Gauss", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "La eliminación de Gauss transforma el sistema en uno equivalente y permite resolver sus incógnitas."),
    "matrix_equation": ("Gauss-Jordan aplicado a Ax = b", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "La matriz aumentada representa Ax = b; Gauss-Jordan permite resolverla y verificar la solución."),
    "word_problem_linear_system": ("Modelación y eliminación de Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Las variables del enunciado se convierten en incógnitas de un sistema lineal que se resuelve por filas."),
    "chemical_balance": ("Sistema homogéneo y Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "La conservación de cada elemento (y de la carga cuando aplica) produce un sistema homogéneo. Gauss-Jordan permite obtener sus relaciones y variables libres."),
    "network_flow": ("Conservación nodal y Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Cada nodo aporta una ecuación de conservación. La forma reducida muestra la familia de flujos; después se aplican las restricciones de no negatividad."),
    "mixture_linear_system": ("Gauss-Jordan y clasificación de consistencia", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Se comparan todas las restricciones de la mezcla. La reducción permite detectar si el sistema completo es consistente o incompatible."),
    "economic_input_output": ("Sistema de equilibrio y Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "El modelo de intercambio se convierte en un sistema lineal con un precio conocido; Gauss-Jordan determina los precios restantes."),
    "resource_allocation": ("Sistema lineal y Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Las restricciones de recursos forman un sistema de ecuaciones con una incógnita por producto; Gauss-Jordan determina las cantidades."),
    "investment_linear_system": ("Sistema lineal y Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "El capital total, el interés anual y la restricción entre tasas forman tres ecuaciones lineales para las tres inversiones."),
    "linear_combination": ("Sistema de coeficientes de una combinación lineal por Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Los vectores generadores se colocan como columnas de una matriz aumentada; Gauss-Jordan determina sus coeficientes y permite clasificar el sistema."),
    "parameter_linear_combination": ("Combinación lineal con parámetro por Gauss-Jordan", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "La pertenencia al espacio generado se expresa como un sistema para los coeficientes; Gauss-Jordan permite estudiar los valores del parámetro que lo hacen consistente."),
    "vector_equation": ("Conversión de ecuación vectorial a sistema", "Gauss-Jordan", "Entrada de Matriz", "debajo de la matriz aumentada",
                     "Los vectores se colocan como columnas de una matriz y sus coeficientes se determinan resolviendo el sistema."),
    "rref": ("Reducción por filas a forma escalonada reducida", "RREF", "Operaciones Matriciales", "en el grupo «RREF y clasificación»",
                     "La forma escalonada reducida permite identificar pivotes y describir la estructura de la matriz."),
    "rref_classification": ("Clasificación de matrices escalonadas", "Clasificar", "Operaciones Matriciales", "en el grupo «RREF y clasificación»",
                     "La inspección de pivotes y filas permite determinar si la matriz está escalonada o escalonada reducida."),
    "determinant": ("Determinante por cofactores", "Cofactores", "Operaciones Matriciales", "en el grupo «Determinante»",
                     "La expansión por cofactores calcula el determinante usando menores y signos alternados. La vista también dispone de reducción y Sarrus cuando corresponda."),
    "determinant_independence": ("Determinante por cofactores", "Cofactores", "Operaciones Matriciales", "en el grupo «Determinante»",
                     "El determinante de la matriz formada por los vectores permite decidir si son linealmente independientes cuando la matriz es cuadrada."),
    "det_product": ("Propiedad multiplicativa del determinante", "det(AB)", "Operaciones Matriciales", "en el grupo «Operaciones del examen»",
                     "Se calculan det(A), det(B) y det(AB) para comprobar si det(AB) = det(A)det(B)."),
    "inverse": ("Matriz inversa por el procedimiento configurado", "Gauss-Jordan", "Operaciones Matriciales", "en el grupo «Inversa A⁻¹»",
                     "La matriz aumentada o el método por adjunta permite obtener A⁻¹ y comprobar que A·A⁻¹ = I."),
    "invertibility": ("Criterio del determinante para la invertibilidad", "Cofactores", "Operaciones Matriciales", "en el grupo «Determinante»",
                     "Una matriz cuadrada es invertible si y solo si su determinante es distinto de cero."),
    "inverse_adjugate": ("Inversa por adjunta y cofactores", "Adjunta", "Operaciones Matriciales", "en el grupo «Inversa A⁻¹»",
                     "Se calcula det(A) y la matriz adjunta; después se divide la adjunta entre el determinante."),
    "inverse_gauss_jordan": ("Inversa por Gauss-Jordan", "Gauss-Jordan", "Operaciones Matriciales", "en el grupo «Inversa A⁻¹»",
                     "Se reduce la matriz aumentada [A | I] hasta obtener [I | A⁻¹]."),
    "cramer": ("Regla de Cramer", "Cramer", "Operaciones Matriciales", "en el grupo «Sistema Ax = b»",
                     "Con det(A) distinto de cero, cada incógnita se obtiene sustituyendo una columna por b y calculando el cociente de determinantes."),
    "matrix_expression": ("Operación matricial indicada en el enunciado", "Aᵀ − AB", "Operaciones Matriciales", "en el grupo «Operaciones del examen»",
                     "Se respeta el orden de las operaciones y las dimensiones de cada producto matricial."),
    "matrix_property": ("Verificación de propiedad de transpuesta y escalar", "Propiedad r", "Operaciones Matriciales", "en el grupo «Operaciones del examen»",
                     "Se calculan ambos lados de la identidad y se comparan sus matrices resultantes."),
    "matrix_distributive": ("Verificación de la propiedad distributiva", "Verificar A(u+v)", "Matriz por Vector", "debajo de los vectores",
                     "Se comparan A(u+v) y Au+Av mediante productos matriz-vector."),
    "matrix_vector": ("Producto matriz por vector", "Calcular A·v", "Matriz por Vector", "debajo de la matriz",
                     "Cada componente del resultado se obtiene multiplicando una fila de A por el vector v."),
    "vector_operations": ("Suma y resta de vectores", "Suma A + B", "Operaciones de Vectores", "debajo de los vectores",
                     "Las operaciones se realizan componente a componente. Para u−2v, el cargador deja el escalar 2 preparado y la resta aplica ese múltiplo."),
    "vector_independence": ("Análisis de independencia lineal", "Analizar dependencia lineal", "Operaciones de Vectores", "en el panel derecho",
                     "Se estudia el sistema homogéneo formado por los vectores; solo la solución trivial indica independencia lineal."),
    "polynomial_independence": ("Análisis de independencia lineal de polinomios", "Analizar dependencia lineal", "Operaciones de Vectores", "en el panel derecho",
                     "Cada polinomio se representa mediante su vector de coeficientes y se analiza el sistema homogéneo asociado."),
    "lu_solve": ("Factorización LU y sustitución hacia delante y atrás", "Resolver Ax = b", "Factorización LU", "debajo de la matriz",
                     "La factorización A = LU permite resolver primero Ly = b y después Ux = y."),
    "positional_notation": ("Conversión de notación posicional", "Convertir número", "Notación Posicional", "en el panel izquierdo",
                     "La conversión se realiza descomponiendo el número según la base de origen y reconstruyéndolo en la base solicitada."),
    "differential_error": ("Aproximación diferencial", "Calcular / Analizar", "Errores Numéricos", "debajo de los datos",
                     "La diferencial aproxima el cambio de la función usando su derivada y el incremento indicado."),
    "true_error": ("Error verdadero y error relativo porcentual", "Calcular / Analizar", "Errores Numéricos", "debajo de los datos",
                     "Se compara el valor aproximado con el verdadero y se calcula el error absoluto y relativo porcentual."),
    "maclaurin_exp": ("Aproximación mediante serie de Maclaurin", "Calcular / Analizar", "Errores Numéricos", "debajo de los datos",
                     "La serie aproxima eˣ con un número finito de términos y permite comparar el error con la tolerancia."),
    "bisection": ("Método de Bisección", "Calcular raíz", "Método de Bisección", "debajo de la función y el intervalo",
                     "Bisección conserva un intervalo con cambio de signo y lo divide por la mitad en cada iteración."),
    "newton_raphson": ("Método de Newton-Raphson", "Calcular raíz aproximada", "Método de Newton-Raphson", "debajo de la función",
                     "Newton-Raphson utiliza la derivada y la recta tangente para construir la siguiente aproximación."),
    "jacobi": ("Método iterativo de Jacobi", "Resolver sistema", "Métodos de Jacobi y Gauss-Seidel", "debajo de la matriz",
                     "Jacobi calcula todas las componentes nuevas con los valores de la iteración anterior."),
    "gauss_seidel": ("Método iterativo de Gauss-Seidel", "Resolver sistema", "Métodos de Jacobi y Gauss-Seidel", "debajo de la matriz",
                     "Gauss-Seidel reutiliza inmediatamente las componentes nuevas calculadas durante la misma iteración."),
}

NOMBRES_EJERCICIO = {
    50: "Producción minera",
    51: "Balanceo de óxido de aluminio y carbón",
    52: "Balanceo de Alka-Seltzer",
    53: "Balanceo de caliza e iones hidronio",
    54: "Balanceo de sulfuro de boro",
    55: "Balanceo de la fotosíntesis",
    56: "Red de flujos",
    57: "Mezcla de cereales",
    58: "Equilibrio económico de tres sectores",
    59: "Planificación de producción",
    60: "Distribución de inversiones",
}

TIPOS_POR_EJERCICIO = {
    50: "Sistema lineal aplicado a producción minera",
    51: "Balanceo químico",
    52: "Balanceo químico",
    53: "Balanceo químico con conservación de carga",
    54: "Balanceo químico",
    55: "Balanceo químico",
    56: "Sistema de conservación de flujos con restricciones",
    57: "Sistema de mezcla con análisis de consistencia",
    58: "Modelo de equilibrio económico",
    59: "Sistema lineal de asignación de recursos",
    60: "Distribución de inversiones",
}

RESPUESTAS_TIPO_ES = {
    "applied_vector_linear_system": "Sistema lineal aplicado a producción",
    "chemical_balance": "Balanceo químico",
    "chemical_balance_with_charge": "Balanceo químico con conservación de carga",
    "network_flow": "Sistema de conservación de flujos",
    "mixture_consistency": "Sistema de mezcla y análisis de consistencia",
    "economic_exchange_equilibrium": "Modelo de equilibrio económico",
    "resource_allocation": "Sistema de asignación de recursos",
    "investment_allocation": "Distribución de inversiones",
}

ETIQUETAS_CAMPOS = {
    "id": "Número de ejercicio", "unit": "Unidad", "topic": "Tema",
    "statement": "Enunciado", "solver": "Método matemático",
    "data": "Datos conocidos", "answer": "Respuesta", "balanced_equation": "Ecuación balanceada",
    "coefficients": "Coeficientes", "reaction": "Reacción", "reason": "Razonamiento",
    "equilibrium_convention": "Convención del equilibrio", "constraints": "Restricciones",
    "general_solution": "Solución general", "requested_minimum_flows": "Flujos mínimos solicitados",
    "internal_directions": "Sentidos de las variables internas", "solution": "Solución",
    "subanswers": "Respuestas por apartado", "subsystem_solution": "Solución del subsistema",
    "cereals": "Cereales", "cheerios": "Cheerios", "quaker_natural": "Quaker 100% Natural",
    "per_portion_columns": "Valores por porción", "nutrient_rows": "Filas de nutrientes",
    "resources": "Recursos", "resulting_calories": "Calorías resultantes",
    "satisfies": "Cumple", "charge": "Carga eléctrica", "exact": "Exacto",
    "units": "Unidades",
    "payload": "Datos matemáticos", "source_page": "Página de la guía",
    "source_pdf_page": "Página del PDF", "transcription_status": "Estado de transcripción",
    "augmented_matrix": "Matriz aumentada", "A": "Matriz de coeficientes A",
    "B": "Matriz B", "C": "Matriz C", "b": "Vector de términos independientes b",
    "u": "Vector u", "v": "Vector v", "vectors": "Vectores",
    "variables": "Incógnitas", "variable_names": "Nombres de las incógnitas",
    "cases": "Casos", "subparts": "Apartados", "pairs": "Pares de vectores",
    "expressions": "Expresiones", "expression": "Expresión", "expression_tree": "Estructura de la expresión",
    "matrix": "Matriz", "matrices": "Matrices", "method": "Método",
    "function": "Función f(x)", "derivative": "Derivada f′(x)",
    "derivative_required": "Requiere derivada", "initial_guess": "Valor inicial x₀",
    "initial": "Aproximación inicial", "tolerance_percent": "Tolerancia porcentual",
    "max_iterations": "Máximo de iteraciones", "fixed_iterations": "Cantidad fija de iteraciones",
    "round_decimals": "Decimales de redondeo", "internal_precision_decimals": "Precisión interna en decimales",
    "trigonometric_units": "Unidad angular", "a": "Extremo inferior a", "left": "Límite izquierdo",
    "right": "Límite derecho", "left_lower": "Límite inferior izquierdo",
    "left_upper": "Límite superior izquierdo", "right_lower": "Límite inferior derecho",
    "right_upper": "Límite superior derecho", "binary": "Número binario",
    "decimal": "Número decimal", "decimal_b": "Segundo número decimal",
    "measurements": "Mediciones", "true": "Valor verdadero", "true_value": "Valor verdadero",
    "measured": "Valor medido", "x": "Valor de x", "dx": "Incremento diferencial Δx",
    "exact_delta_expression": "Expresión del cambio exacto", "target": "Objetivo",
    "target_units": "Unidades del objetivo", "scalar": "Escalar", "r": "Escalar r",
    "rates": "Tasas de interés", "total_invested": "Total invertido",
    "annual_interest": "Interés anual", "constraint": "Restricción",
    "investment_allocation": "Distribución de inversiones",
    "resource_allocation": "Asignación de recursos", "chemical_balance": "Balanceo químico",
    "network_flow": "Red de flujos", "external_flows": "Flujos externos",
    "internal_flows": "Flujos internos", "internal_variables": "Variables de flujo internas",
    "flow_directions": "Sentidos de los flujos", "flow_directions_verified": "Sentidos de flujo verificados",
    "diagram_nodes": "Nodos del diagrama", "node_equations": "Ecuaciones de conservación por nodo",
    "minimum_nonnegative_flows": "Flujos mínimos no negativos", "minimum_flows": "Flujos mínimos",
    "species": "Especies químicas", "sides": "Lado de la reacción",
    "elements": "Elementos químicos", "atom_counts": "Cantidad de átomos por especie",
    "charges": "Cargas eléctricas", "unknowns": "Coeficientes desconocidos",
    "cereal_names": "Nombres de los cereales", "nutrients": "Nutrientes",
    "matrix_columns": "Columnas de la matriz", "source_table_required": "Requiere tabla de la fuente",
    "exact_portions": "Porciones exactas", "solution_check": "Comprobación de la solución",
    "sectors": "Sectores económicos", "sales_percent_by_seller": "Porcentaje de ventas por sector vendedor",
    "known_price": "Precio conocido", "equilibrium_convention": "Convención del equilibrio",
    "resource_rows": "Filas de recursos", "equations": "Ecuaciones del sistema",
    "equation": "Ecuación", "rhs": "Vector del lado derecho", "op": "Operación",
    "operations": "Operaciones solicitadas", "include_product_sign": "Incluir signo del producto",
    "error_formula": "Fórmula del error", "attained_at": "Alcanzado en",
    "check_diagonal_dominance": "Comprobar dominancia diagonal",
    "stop_when_all_variables_below_tolerance": "Detener cuando todas las variables estén bajo la tolerancia",
    "notes": "Observaciones", "solver_instruction": "Instrucción del método",
    "verification_note": "Nota de verificación", "verification": "Verificación",
    "visual_review": "Revisión visual", "verified": "Verificado",
    "primitive_positive_integers": "Coeficientes enteros positivos mínimos",
    "series": "Serie", "track": "Seguimiento", "name": "Nombre",
    "combustibles_energia": "Combustibles y energía", "manufactura": "Manufactura",
    "servicios": "Servicios", "top_left": "Superior izquierdo",
    "top_right": "Superior derecho", "bottom_left": "Inferior izquierdo",
    "bottom_right": "Inferior derecho", "Al": "Aluminio", "Ca": "Calcio",
    "Na": "Sodio", "O": "Oxígeno", "H": "Hidrógeno", "C": "Carbono",
    "S": "Azufre", "B": "Boro",
}

TOKENS_ES = {
    "total": "total", "invested": "invertido", "annual": "anual",
    "interest": "interés", "rates": "tasas", "rate": "tasa",
    "constraint": "restricción", "allocation": "distribución",
    "resource": "recurso", "chemical": "químico", "balance": "balanceo",
    "mixture": "mezcla", "consistency": "consistencia", "network": "red",
    "flow": "flujo", "flows": "flujos", "economic": "económico",
    "exchange": "intercambio", "equilibrium": "equilibrio",
    "investment": "inversión", "production": "producción",
    "function": "función", "initial": "inicial", "guess": "estimación",
    "tolerance": "tolerancia", "percent": "porcentual", "maximum": "máximo",
    "iterations": "iteraciones", "iteration": "iteración",
    "derivative": "derivada", "required": "requerida", "lower": "inferior",
    "upper": "superior", "left": "izquierdo", "right": "derecho",
    "binary": "binario", "decimal": "decimal", "matrix": "matriz",
    "vector": "vector", "equation": "ecuación", "equations": "ecuaciones",
    "source": "fuente", "page": "página", "data": "datos", "answer": "respuesta", "charge": "carga", "reaction": "reacción", "table": "tabla", "per": "por", "portion": "porción", "known": "conocido",
    "price": "precio", "sales": "ventas", "seller": "vendedor",
    "buyer": "comprador", "external": "externo", "internal": "interno",
    "directions": "sentidos", "variables": "variables", "variable": "variable",
    "unknowns": "incógnitas", "species": "especies", "element": "elemento",
    "elements": "elementos", "charges": "cargas", "atoms": "átomos",
    "counts": "cantidades", "nutrients": "nutrientes", "target": "objetivo",
    "portions": "porciones", "exact": "exacto", "solution": "solución",
    "check": "comprobación", "subparts": "apartados", "cases": "casos",
    "polynomials": "polinomios", "measurements": "mediciones",
    "true": "verdadero", "measured": "medido", "expression": "expresión",
    "expressions": "expresiones", "method": "método", "round": "redondeo", "include": "incluir", "product": "producto", "fixed": "fijas",
    "decimals": "decimales", "precision": "precisión", "units": "unidades",
    "trigonometric": "trigonométricas", "stop": "detener", "when": "cuando",
    "all": "todas", "below": "debajo", "sign": "signo", "product": "producto",
    "error": "error", "formula": "fórmula", "attained": "alcanzado",
    "diagonal": "diagonal", "dominance": "dominancia", "verify": "verificar",
    "verification": "verificación", "note": "nota", "visual": "visual",
    "review": "revisión", "status": "estado", "transcription": "transcripción",
    "page": "página", "id": "identificador", "topic": "tema", "statement": "enunciado",
    "payload": "datos", "solver": "algoritmo", "matrices": "matrices",
    "scalars": "escalares", "scalar": "escalar", "rows": "filas",
    "columns": "columnas", "row": "fila", "column": "columna",
    "augmented": "aumentada", "max": "máximo", "fixed": "fijas",
}

ESTADOS_ES = {
    "transcribed_from_guide": "Transcripción de la guía",
    "transcribed_visual_confirmed": "Transcripción con revisión visual confirmada",
    "pending_visual_review": "Pendiente de revisión visual",
    "pending_transcription": "Pendiente de transcripción",
    "sin_estado": "Sin estado registrado",
}


def _titulo_generico(clave):
    """Convierte snake_case a una etiqueta española incluso si aparece una clave nueva."""
    if not isinstance(clave, str):
        return str(clave)
    if clave in ETIQUETAS_CAMPOS:
        return ETIQUETAS_CAMPOS[clave]
    if re.fullmatch(r"[A-Z][A-Za-z0-9]*", clave) and clave not in ("A", "B", "C"):
        return clave
    tokens = [t for t in re.split(r"[_\s]+", clave) if t]
    traducidos = [TOKENS_ES.get(t.lower(), t) for t in tokens]
    return " ".join(traducidos).capitalize()


def etiqueta_tipo_respuesta(tipo):
    return RESPUESTAS_TIPO_ES.get(tipo, TIPOS_SOLVER.get(tipo, _titulo_generico(tipo)))


def traducir_datos_es(valor, clave_padre=None):
    """Devuelve una copia apta para pantalla con nombres de campos en español."""
    if isinstance(valor, dict):
        salida = {}
        claves = set(valor)
        for clave, contenido in valor.items():
            etiqueta = ETIQUETAS_CAMPOS.get(clave, _titulo_generico(clave))
            if clave == "b" and "a" in claves and ("function" in claves or "tolerance_percent" in claves):
                etiqueta = "Extremo superior b"
            elif clave == "a" and "b" in claves and ("function" in claves or "tolerance_percent" in claves):
                etiqueta = "Extremo inferior a"
            elif clave == "solver":
                etiqueta = "Método matemático"
                contenido = TIPOS_SOLVER.get(contenido, etiqueta_tipo_respuesta(contenido))
            elif clave == "method":
                etiqueta = "Método"
                contenido = TIPOS_SOLVER.get(contenido, etiqueta_tipo_respuesta(contenido))
            elif clave == "type":
                etiqueta = "Tipo de problema"
                contenido = etiqueta_tipo_respuesta(contenido)
            elif clave == "transcription_status":
                contenido = ESTADOS_ES.get(contenido, "Estado de transcripción")
            salida[etiqueta] = traducir_datos_es(contenido, clave)
        return salida
    if isinstance(valor, (list, tuple)):
        return [traducir_datos_es(v, clave_padre) for v in valor]
    if isinstance(valor, str) and clave_padre == "nutrient_rows":
        return {
            "calories": "Calorías",
            "protein_g": "Proteínas (g)",
            "carbohydrates_g": "Carbohidratos (g)",
            "fat_g": "Grasas (g)",
        }.get(valor, valor)
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    return deepcopy(valor)


def _nombre_ejercicio(registro):
    numero = registro.get("id")
    if numero in NOMBRES_EJERCICIO:
        return NOMBRES_EJERCICIO[numero]
    tema = str(registro.get("topic") or "Ejercicio de Álgebra Lineal")
    if tema.startswith("Aplicación: "):
        tema = tema[len("Aplicación: "):]
    return tema[:1].upper() + tema[1:]


def _boton_y_ubicacion(registro, solver):
    payload = registro.get("payload") or {}
    numero = registro.get("id")
    if solver == "inverse":
        if payload.get("method") in ("determinant", "adjugate", "cofactor"):
            return "Adjunta", "en el grupo «Inversa A⁻¹»"
        return "Gauss-Jordan", "en el grupo «Inversa A⁻¹»"
    if solver == "matrix_expression":
        if numero == 64:
            return "(A−5/3B)C", "en el grupo «Operaciones del examen»"
        if numero == 65:
            return "A(B−1/2C)", "en el grupo «Operaciones del examen»"
        if numero == 68:
            return "Aᵀ − AB", "en el grupo «Operaciones del examen»"
    if solver == "vector_operations":
        return "Suma A + B", "debajo de los vectores"
    if solver == "determinant":
        return "Cofactores", "en el grupo «Determinante»"
    if solver == "determinant_independence":
        return "Cofactores", "en el grupo «Determinante»"
    if solver == "invertibility":
        return "Cofactores", "en el grupo «Determinante»"
    return METODOS_SOLVER[solver][1], METODOS_SOLVER[solver][3]


def presentar_ejercicio(registro):
    """Devuelve nombre, tipo, método, módulo, botón, instrucción y justificación en español."""
    solver = registro.get("solver")
    if solver not in METODOS_SOLVER:
        raise ValueError(f"No hay presentación en español para el módulo matemático de este ejercicio: {solver!r}")
    metodo, boton_base, modulo_base, ubicacion_base, motivo = METODOS_SOLVER[solver]
    boton, ubicacion = _boton_y_ubicacion(registro, solver)
    modulo = registro.get("modulo_destino", "pendiente")
    modulo_label = MODULOS.get(modulo, "Módulo por revisar")
    tipo = TIPOS_POR_EJERCICIO.get(registro.get("id"), TIPOS_SOLVER.get(solver, "Ejercicio matemático"))
    numero = registro.get("id")

    alternativas = []
    if solver == "vector_operations":
        alternativas = ["Resta A - B", "Escalar A"]
    elif solver == "determinant":
        alternativas = ["Reducción", "Sarrus"]
    elif solver == "matrix_expression" and numero == 68:
        alternativas = ["AB − Bᵀ"]
    elif solver == "inverse":
        alternativas = ["Adjunta"] if boton == "Gauss-Jordan" else ["Gauss-Jordan"]

    instruccion = (
        f"Conservá los datos cargados y pulsá «{boton}» {ubicacion}. "
        "El cálculo se ejecuta en la calculadora; el cargador no lo ejecuta por vos."
    )
    if numero == 34:
        instruccion = (
            "Para u + v, pulsá «Suma A + B». Para u − 2v, pulsá «Resta A - B»; "
            "el escalar 2 ya queda cargado en el formulario."
        )
    elif numero == 68:
        instruccion = (
            "Para Aᵀ − AB, pulsá «Aᵀ − AB». La alternativa «AB − Bᵀ» también está "
            "disponible en el grupo «Operaciones del examen»."
        )

    return {
        "id": numero,
        "nombre": _nombre_ejercicio(registro),
        "unidad": f"Unidad {registro.get('unit', '')}",
        "tipo": tipo,
        "metodo": metodo,
        "modulo": modulo_label,
        "boton": boton,
        "ubicacion_boton": ubicacion,
        "alternativas": alternativas,
        "instruccion": instruccion,
        "por_que": motivo,
        "estado_datos": ESTADOS_ES.get(
            registro.get("transcription_status"), "Estado de transcripción no registrado"
        ),
    }


# Textos visibles comprobados en las vistas existentes.
BOTONES_REALES = {
    "entrada": {"Resolver con Gauss", "Gauss-Jordan", "Ver Ax = b"},
    "matrices": {
        "A + B", "A − B", "c · A", "A · B", "Aᵀ", "Bᵀ", "(A·B)ᵀ",
        "Adjunta", "Gauss-Jordan", "Cofactores", "Reducción", "Sarrus",
        "Cramer", "Aᵀ − AB", "AB − Bᵀ", "(A−5/3B)C", "A(B−1/2C)",
        "Propiedad r", "det(AB)", "RREF", "Clasificar",
    },
    "matriz_vector": {"Calcular A·v", "Verificar A(u+v)"},
    "vectores": {"Suma A + B", "Resta A - B", "Escalar A",
                 "Evaluar combinación lineal", "Analizar dependencia lineal"},
    "lu": {"Factorizar A = LU", "Resolver Ax = b",
           "Ingresar L y U manualmente y comprobar L · U = A"},
    "posicional": {"Convertir número"},
    "errores": {"Calcular / Analizar"},
    "biseccion": {"Calcular raíz", "Limpiar", "Graficar última raíz"},
    "newton": {"Calcular raíz aproximada", "Graficar función y tangentes", "Limpiar"},
    "iterativos": {"Resolver sistema", "Restablecer ejemplo"},
}


def validar_presentacion(registros):
    """Comprueba que los 131 ejercicios tengan orientación y botón existente."""
    faltantes = []
    botones_invalidos = []
    for registro in registros:
        p = presentar_ejercicio(registro)
        modulo = registro.get("modulo_destino")
        if not all((p["nombre"], p["tipo"], p["metodo"], p["modulo"],
                    p["instruccion"], p["por_que"])):
            faltantes.append(registro.get("id"))
        if p["boton"] not in BOTONES_REALES.get(modulo, set()):
            botones_invalidos.append({
                "id": registro.get("id"),
                "modulo": modulo,
                "boton": p["boton"],
            })
        texto = repr(p).lower()
        # Solo se buscan identificadores internos snake_case. Los nombres
        # legítimos como Jacobi, Cramer y RREF no son etiquetas internas.
        identificadores_internos = (nombre for nombre in TIPOS_SOLVER if "_" in nombre)
        if any(re.search(r"(?<![a-z0-9])" + re.escape(nombre) + r"(?![a-z0-9])", texto)
               for nombre in identificadores_internos):
            faltantes.append(registro.get("id"))
    return {
        "total": len(registros),
        "sin_presentacion": sorted(set(faltantes)),
        "botones_no_existentes": botones_invalidos,
        "todos_presentables": len(registros) == 131 and not faltantes and not botones_invalidos,
    }
