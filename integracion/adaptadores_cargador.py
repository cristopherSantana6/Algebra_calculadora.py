"""Adaptadores entre payloads del JSON oficial y formularios Tkinter existentes.

El módulo no calcula resultados: valida/normaliza el payload y prepara las
casillas reales de la calculadora para que el usuario ejecute el algoritmo.
"""
from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
import numbers
import tkinter.ttk as ttk


SOLVER_TO_MODULE = {
    "gauss_jordan": "entrada",
    "gauss_jordan_parametric": "entrada",
    "linear_system": "entrada",
    "matrix_equation": "entrada",
    "word_problem_linear_system": "entrada",
    "resource_allocation": "entrada",
    "investment_linear_system": "entrada",
    "mixture_linear_system": "entrada",
    "network_flow": "entrada",
    "economic_input_output": "entrada",
    "chemical_balance": "entrada",
    "vector_equation": "entrada",
    "linear_combination": "entrada",
    "parameter_linear_combination": "entrada",
    "rref": "matrices",
    "rref_classification": "matrices",
    "determinant": "matrices",
    "determinant_independence": "matrices",
    "det_product": "matrices",
    "inverse": "matrices",
    "invertibility": "matrices",
    "inverse_adjugate": "matrices",
    "inverse_gauss_jordan": "matrices",
    "cramer": "matrices",
    "matrix_expression": "matrices",
    "matrix_property": "matrices",
    "matrix_distributive": "matriz_vector",
    "matrix_vector": "matriz_vector",
    "vector_operations": "vectores",
    "vector_independence": "vectores",
    "polynomial_independence": "vectores",
    "lu_solve": "lu",
    "positional_notation": "posicional",
    "differential_error": "errores",
    "true_error": "errores",
    "maclaurin_exp": "errores",
    "bisection": "biseccion",
    "newton_raphson": "newton",
    "jacobi": "iterativos",
    "gauss_seidel": "iterativos",
}


def _txt(valor):
    """Representa un dato para una Entry sin convertir fracciones a float."""
    if isinstance(valor, bool):
        return "1" if valor else "0"
    if isinstance(valor, float):
        return repr(valor)
    return str(valor)


def _validar_matriz(matriz, nombre="Matriz", max_dim=8):
    if not isinstance(matriz, (list, tuple)) or not matriz:
        raise ValueError(f"{nombre}: se esperaba una matriz no vacía.")
    filas = len(matriz)
    if filas > max_dim:
        raise ValueError(f"{nombre}: supera el máximo de {max_dim} filas.")
    if not all(isinstance(f, (list, tuple)) and f for f in matriz):
        raise ValueError(f"{nombre}: cada fila debe contener valores.")
    columnas = len(matriz[0])
    if columnas > max_dim or any(len(f) != columnas for f in matriz):
        raise ValueError(f"{nombre}: dimensiones incompatibles o irregulares.")
    # Valida que cada elemento sea numérico o una expresión simbólica permitida
    # por el enunciado (por ejemplo, h en el ejercicio 43).
    for i, fila in enumerate(matriz):
        for j, valor in enumerate(fila):
            if isinstance(valor, str) and valor.strip() == "":
                raise ValueError(f"{nombre}[{i+1},{j+1}] está vacío.")
            if not isinstance(valor, (str, numbers.Number)):
                raise ValueError(f"{nombre}[{i+1},{j+1}] tiene un tipo no permitido.")
    return filas, columnas


def _validar_vector(vector, nombre="Vector", esperado=None, max_dim=8):
    if not isinstance(vector, (list, tuple)) or not vector:
        raise ValueError(f"{nombre}: se esperaba una lista no vacía.")
    if len(vector) > max_dim or (esperado is not None and len(vector) != esperado):
        raise ValueError(f"{nombre}: cantidad de componentes incorrecta.")
    for i, valor in enumerate(vector):
        if isinstance(valor, str) and not valor.strip():
            raise ValueError(f"{nombre}[{i+1}] está vacío.")
        if not isinstance(valor, (str, numbers.Number)):
            raise ValueError(f"{nombre}[{i+1}] tiene un tipo no permitido.")
    return list(vector)


def _matriz_aumentada(payload):
    if "augmented_matrix" in payload:
        aumentada = payload["augmented_matrix"]
        m, nmas1 = _validar_matriz(aumentada, "Matriz aumentada")
        if nmas1 < 2:
            raise ValueError("La matriz aumentada debe contener A y la columna b.")
        return [list(f[:-1]) for f in aumentada], [f[-1] for f in aumentada]
    A = payload.get("A")
    b = payload.get("b")
    if A is None or b is None:
        raise ValueError("El payload no incluye matriz A y vector b.")
    m, n = _validar_matriz(A, "Matriz A")
    _validar_vector(b, "Vector b", esperado=m)
    return [list(f) for f in A], list(b)


def _llenar(entries, matriz):
    for i, fila in enumerate(matriz):
        for j, valor in enumerate(fila):
            entrada = entries[i][j]
            entrada.delete(0, "end")
            entrada.insert(0, _txt(valor))


def _llenar_vector(entries, vector):
    for entrada, valor in zip(entries, vector):
        entrada.delete(0, "end")
        entrada.insert(0, _txt(valor))


def _preparar_sistema(app, A, b, variables=None):
    m, n = _validar_matriz(A, "Matriz A")
    _validar_vector(b, "Vector b", esperado=m)
    app.numero_ecuaciones.set(m)
    app.numero_variables.set(n)
    app.generar_matriz()
    _llenar(app.matriz_entries, [list(A[i]) + [b[i]] for i in range(m)])
    app.ejercicio_variables = deepcopy(variables or [f"x{i+1}" for i in range(n)])
    app.mostrar_vista("entrada")


def _preparar_matrices(app, A, B=None, C=None, operacion=None, escalar=None):
    # Preflight completo antes de tocar dimensiones o entradas visibles.
    fa, ca = _validar_matriz(A, "Matriz A")
    B = B if B is not None else [[0]]
    fb, cb = _validar_matriz(B, "Matriz B")
    fc_cc = _validar_matriz(C, "Matriz C") if C is not None else None
    app.filas_a.set(fa)
    app.columnas_a.set(ca)
    app.filas_b.set(fb)
    app.columnas_b.set(cb)
    app.generar_matrices()
    _llenar(app.matriz_a_entries, A)
    _llenar(app.matriz_b_entries, B)

    existente = getattr(app, "_cargador_matriz_c_frame", None)
    if existente is not None and existente.winfo_exists():
        existente.destroy()
    app.matriz_c_entries = None
    if C is not None:
        fc, cc = fc_cc
        if (fc, cc) != (len(C), len(C[0])):
            raise ValueError("Las dimensiones de la matriz C no son válidas.")
        app._cargador_matriz_c_frame = ttk.Frame(
            app.marco_matrices, style="Card.TFrame"
        )
        app._cargador_matriz_c_frame.pack(fill="x", pady=(5, 10))
        app.matriz_c_entries = app.crear_entradas_matriz(
            app._cargador_matriz_c_frame, fc, cc, "Matriz C"
        )
        _llenar(app.matriz_c_entries, C)
    if escalar is not None:
        app.escalar_matriz.set(_txt(escalar))
    if operacion:
        app.operacion_matriz.set(operacion)
        app.actualizar_botones_matrices()
    app.ejercicio_matrices_apartados = []
    app.mostrar_vista("matrices")


def _preparar_vectores(app, generadores, vector_a=None, vector_b=None, escalar=None):
    if isinstance(generadores, dict):
        generadores = list(generadores.values())
    if not isinstance(generadores, (list, tuple)) or not generadores:
        raise ValueError("El ejercicio no contiene vectores.")
    dimension = len(generadores[0])
    for i, v in enumerate(generadores):
        _validar_vector(v, f"Vector {i+1}", esperado=dimension)
    if len(generadores) > 8:
        raise ValueError("La vista admite hasta 8 vectores generadores.")
    app.dimension_vector.set(dimension)
    app.cantidad_vectores.set(len(generadores))
    app.generar_vectores()
    for entries, vector in zip(app.generador_entries, generadores):
        _llenar_vector(entries, vector)
    if vector_a is not None:
        _llenar_vector(app.vector_entries, vector_a)
    if vector_b is not None:
        _llenar_vector(app.vector_b_entries, vector_b)
    if escalar is not None:
        app.escalar.set(_txt(escalar))
    app.mostrar_vista("vectores")


def _preparar_matriz_vector(app, A, u=None, v=None):
    m, n = _validar_matriz(A, "Matriz A")
    app.filas_mv.set(m)
    app.columnas_mv.set(n)
    app.generar_matriz_vector()
    _llenar(app.matriz_mv_entries, A)
    if u is not None:
        _llenar_vector(app.vector_u_mv_entries, u)
    if v is not None:
        _llenar_vector(app.vector_v_mv_entries, v)
    app.mostrar_vista("matriz_vector")


def _columnas_a_matriz(vectores):
    vectores = list(vectores)
    if not vectores:
        raise ValueError("No hay vectores para construir la matriz.")
    dimension = len(vectores[0])
    for i, vector in enumerate(vectores):
        _validar_vector(vector, f"Vector {i+1}", esperado=dimension)
    return [[vectores[j][i] for j in range(len(vectores))] for i in range(dimension)]


def _matriz_balance_quimico(payload):
    especies = payload["species"]
    lados = payload["sides"]
    elementos = list(payload["elements"])
    atomos = payload["atom_counts"]
    if len(especies) != len(lados):
        raise ValueError("La lista de especies y lados no coincide.")
    filas = []
    for elemento in elementos:
        fila = []
        for especie, lado in zip(especies, lados):
            cantidad = atomos.get(especie, {}).get(elemento, 0)
            fila.append(cantidad if lado == "L" else -cantidad)
        filas.append(fila)
    cargas = payload.get("charges")
    if cargas:
        filas.append([carga if lado == "L" else -carga
                      for carga, lado in zip(cargas, lados)])
    return filas, [0] * len(filas), especies


def _economia_a_sistema(payload):
    sectores = payload["sectors"]
    porcentajes = payload["sales_percent_by_seller"]
    n = len(sectores)
    # M[seller,buyer] contiene la participación vendida por el sector seller.
    M = [[Fraction(str(porcentajes[s][b])) / 100 for b in sectores] for s in sectores]
    A = [[(Fraction(1) if i == j else Fraction(0)) - M[j][i] for j in range(n)] for i in range(n)]
    b = [Fraction(0)] * n
    conocido = payload.get("known_price", {})
    for sector, precio in conocido.items():
        fila = sectores.index(sector)
        A[fila] = [1 if j == fila else 0 for j in range(n)]
        b[fila] = precio
    return A, b, [f"p_{s}" for s in sectores]


def _preparar_lu(app, payload):
    A, b = payload["A"], payload["b"]
    m, n = _validar_matriz(A, "Matriz A")
    _validar_vector(b, "Vector b", esperado=m)
    vista = app.lu
    vista.filas.set(m)
    vista.columnas.set(n)
    vista.generar()
    _llenar(vista.entradas, [list(A[i]) + [b[i]] for i in range(m)])
    vista.matriz_L_ejercicio = deepcopy(payload.get("L"))
    vista.matriz_U_ejercicio = deepcopy(payload.get("U"))
    app.mostrar_vista("lu")


def _preparar_biseccion(app, payload, record):
    vista = app.metodos_numericos
    vista.funcion.set(_txt(payload["function"]))
    vista.limite_a.set(_txt(payload["a"]))
    vista.limite_b.set(_txt(payload["b"]))
    vista.tolerancia.set(_txt(payload["tolerance_percent"]))
    vista.iteraciones.set(_txt(payload["max_iterations"]))
    vista.tolerancia_porcentual = True
    vista.iteraciones_fijas = payload.get("fixed_iterations")
    vista.incluir_signo_producto = bool(payload.get("include_product_sign", False))
    vista._cargador_exercise_id = record["id"]
    vista.cambiar_modulo("biseccion")
    app.mostrar_vista("metodos_numericos")


def _preparar_newton(app, payload, record):
    vista = app.metodos_numericos.newton_raphson
    vista.funcion.set(_txt(payload["function"]))
    vista.x0.set(_txt(payload["initial_guess"]))
    vista.tolerancia.set(_txt(payload["tolerance_percent"]))
    maximo = payload.get("max_iterations") or payload.get("fixed_iterations") or 100
    vista.max_iteraciones.set(_txt(maximo))
    vista.iteraciones_fijas = payload.get("fixed_iterations")
    vista._cargador_exercise_id = record["id"]
    app.metodos_numericos.cambiar_modulo("newton")
    app.mostrar_vista("metodos_numericos")


def _preparar_iterativos(app, payload, solver, record):
    vista = app.metodos_numericos.iterativos
    A = payload["A"]
    b = payload["b"]
    initial = payload.get("initial", [0] * len(A))
    m, n = _validar_matriz(A, "Matriz A")
    if m != n:
        raise ValueError("Jacobi y Gauss-Seidel requieren matriz cuadrada.")
    _validar_vector(b, "Vector b", esperado=m)
    _validar_vector(initial, "Aproximación inicial", esperado=n)
    vista.dimension.set(n)
    vista.metodo.set("Gauss-Seidel" if solver == "gauss_seidel" else "Jacobi")
    vista.tolerancia.set(_txt(payload["tolerance_percent"]))
    vista.max_iteraciones.set(_txt(payload.get("max_iterations") or 100))
    vista.tolerancia_porcentual = True
    vista._crear_campos()
    for i in range(n):
        for j in range(n):
            vista.matriz_vars[i][j].set(_txt(A[i][j]))
        vista.vector_vars[i].set(_txt(b[i]))
        vista.inicial_vars[i].set(_txt(initial[i]))
    vista._actualizar_descripcion()
    vista._cargador_exercise_id = record["id"]
    vista.padre.cambiar_modulo("iterativos")
    app.mostrar_vista("metodos_numericos")


def _preparar_posicional(app, payload):
    vista = app.metodos_numericos
    if "binary" in payload:
        vista.numero_posicional.set(_txt(payload["binary"]))
        vista.base_posicional.set("2")
    elif "decimal" in payload:
        vista.numero_posicional.set(_txt(payload["decimal"]))
        vista.base_posicional.set("10")
    elif "decimal_b" in payload:
        vista.numero_posicional.set(_txt(payload["decimal_b"]))
        vista.base_posicional.set("10")
    else:
        raise ValueError("El ejercicio no contiene un número para convertir.")
    vista._cargador_subapartados = deepcopy(payload)
    vista.cambiar_modulo("posicional")
    app.mostrar_vista("metodos_numericos")


def _preparar_errores(app, solver, payload):
    vista = app.metodos_numericos.errores_numericos
    if solver == "true_error":
        mediciones = payload["measurements"]
        seleccionado = getattr(app, "ejercicio_apartado_seleccionado", None)
        medicion = next((m for m in mediciones if m.get("name") == seleccionado), mediciones[0])
        vista.modo.set(vista.OPCIONES[0])
        vista._crear_campos()
        vista.campos["verdadero"].set(_txt(medicion["true"]))
        vista.campos["aproximado"].set(_txt(medicion["measured"]))
        vista._cargador_subapartados = deepcopy(payload["measurements"])
    elif solver == "differential_error":
        vista.modo.set(vista.OPCIONES[5])
        vista._crear_campos()
        vista.campos["funcion"].set(_txt(payload["function"]))
        vista.campos["x"].set(_txt(payload["x"]))
        vista.campos["delta"].set(_txt(payload["dx"]))
    elif solver == "maclaurin_exp":
        vista.modo.set(vista.OPCIONES[6])
        vista._crear_campos()
        vista.campos["x"].set(_txt(payload["x"]))
        vista.campos["verdadero"].set(_txt(payload["true_value"]))
        vista.campos["tolerancia"].set(_txt(payload["tolerance_percent"]))
    vista._cargador_payload = deepcopy(payload)
    vista.padre.cambiar_modulo("errores")
    app.mostrar_vista("metodos_numericos")


def _planificar_sistema(solver, payload):
    if solver == "parameter_linear_combination":
        A = _columnas_a_matriz(payload["vectors"])
        return A, payload["target"], [f"c{i+1}" for i in range(len(payload["vectors"]))]
    if solver == "chemical_balance":
        return _matriz_balance_quimico(payload)
    if solver == "economic_input_output":
        return _economia_a_sistema(payload)
    if solver == "network_flow":
        if "A" not in payload:
            raise ValueError("Falta la transcripción de ecuaciones nodales del diagrama.")
        return payload["A"], payload["b"], payload.get("variables")
    if "augmented_matrix" in payload:
        A, b = _matriz_aumentada(payload)
        return A, b, payload.get("variables")
    if "A" in payload and "b" in payload:
        return payload["A"], payload["b"], payload.get("variables")
    raise ValueError("El payload no contiene los datos de un sistema Ax=b.")


def preparar_ejercicio(app, registro):
    """Valida y carga un registro en el formulario real del módulo existente."""
    solver = registro.get("solver")
    payload = deepcopy(registro.get("payload") or {})
    if not solver or solver not in SOLVER_TO_MODULE:
        raise ValueError(f"No existe un adaptador registrado para solver={solver!r}.")
    if not payload:
        raise ValueError("El ejercicio no contiene payload matemático.")

    # La planificación y validación sucede antes de modificar cualquier Entry.
    plan_sistema = None
    if solver in {
        "gauss_jordan", "gauss_jordan_parametric", "linear_system",
        "matrix_equation", "word_problem_linear_system", "resource_allocation",
        "investment_linear_system", "mixture_linear_system", "network_flow",
        "economic_input_output", "chemical_balance", "linear_combination",
        "parameter_linear_combination",
    }:
        plan_sistema = _planificar_sistema(solver, payload)
        _validar_matriz(plan_sistema[0], "Matriz A")
        _validar_vector(plan_sistema[1], "Vector b", esperado=len(plan_sistema[0]))

    if solver == "bisection":
        required = ("function", "a", "b", "tolerance_percent", "max_iterations")
        for key in required:
            if key not in payload:
                raise ValueError(f"El payload no incluye {key}.")
        try:
            a, b = float(payload["a"]), float(payload["b"])
            tolerancia, limite = float(payload["tolerance_percent"]), int(payload["max_iterations"])
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Bisección requiere límites, tolerancia y máximo numéricos.") from None
        if not a < b or tolerancia <= 0 or limite < 1:
            raise ValueError("Bisección requiere a < b, tolerancia positiva y al menos una iteración.")
        if not str(payload["function"]).strip():
            raise ValueError("La función de Bisección no puede estar vacía.")

    if solver == "newton_raphson":
        required = ("function", "initial_guess", "tolerance_percent")
        for key in required:
            if key not in payload:
                raise ValueError(f"El payload no incluye {key}.")
        try:
            inicial = float(payload["initial_guess"])
            tolerancia = float(payload["tolerance_percent"])
            limite = int(payload.get("max_iterations") or payload.get("fixed_iterations") or 100)
            fijas = payload.get("fixed_iterations")
            fijas = None if fijas in (None, "") else int(fijas)
        except (TypeError, ValueError, OverflowError):
            raise ValueError("Newton-Raphson requiere valor inicial, tolerancia e iteraciones válidas.") from None
        if tolerancia <= 0 or limite < 1 or (fijas is not None and not 1 <= fijas <= limite):
            raise ValueError("Newton-Raphson requiere tolerancia e iteraciones positivas.")
        if not str(payload["function"]).strip():
            raise ValueError("La función de Newton-Raphson no puede estar vacía.")

    if solver in ("jacobi", "gauss_seidel"):
        A = payload.get("A")
        _validar_matriz(A, "Matriz A")
        if len(A) != len(A[0]):
            raise ValueError("Jacobi y Gauss-Seidel requieren una matriz cuadrada.")
        _validar_vector(payload.get("b"), "Vector b", esperado=len(A))
        _validar_vector(payload.get("initial", [0] * len(A)), "Aproximación inicial", esperado=len(A))
        try:
            if float(payload["tolerance_percent"]) <= 0:
                raise ValueError
            int(payload.get("max_iterations") or 100)
        except (KeyError, TypeError, ValueError, OverflowError):
            raise ValueError("Los métodos iterativos requieren tolerancia positiva y máximo válido.") from None

    module = SOLVER_TO_MODULE[solver]
    if plan_sistema is not None:
        _preparar_sistema(app, *plan_sistema)
    elif solver in ("newton_raphson",):
        _preparar_newton(app, payload, registro)
    elif solver == "bisection":
        _preparar_biseccion(app, payload, registro)
    elif solver in ("jacobi", "gauss_seidel"):
        _preparar_iterativos(app, payload, solver, registro)
    elif solver == "lu_solve":
        _preparar_lu(app, payload)
    elif solver == "positional_notation":
        apartado = registro.get("_selected_part")
        if apartado:
            payload = {apartado: payload[apartado]}
        _preparar_posicional(app, payload)
    elif solver in ("true_error", "differential_error", "maclaurin_exp"):
        if solver == "true_error" and registro.get("_selected_part") is not None:
            medidas = payload.get("measurements", [])
            nombre = registro["_selected_part"]
            coincidencia = next((m for m in medidas if m.get("name") == nombre), None)
            if coincidencia is not None:
                payload = {"measurements": [coincidencia]}
        _preparar_errores(app, solver, payload)
    elif solver in ("matrix_vector", "matrix_distributive"):
        vector_v = payload.get("v")
        vector_u = payload.get("u")
        dimension = len(payload["A"][0])
        if vector_v is None:
            vector_v = [0] * dimension
        if vector_u is None:
            vector_u = [0] * dimension
        _preparar_matriz_vector(app, payload["A"], vector_u, vector_v)
    elif solver == "linear_combination":
        A = payload["A"]
        m, n = _validar_matriz(A, "Matriz de vectores generadores")
        b = _validar_vector(payload["b"], "Vector objetivo", esperado=m)
        vectors = [[A[i][j] for i in range(m)] for j in range(n)]
        _preparar_vectores(app, vectors, vector_a=b)
    elif solver == "vector_operations":
        casos = payload.get("cases", [])
        if not casos:
            raise ValueError("El ejercicio vectorial no tiene apartados.")
        apartado = registro.get("_selected_part", "a")
        indice = ord(str(apartado).lower()[0]) - ord("a") if str(apartado).lower()[:1].isalpha() else int(apartado)
        indice = max(0, min(indice, len(casos) - 1))
        caso = casos[indice]
        _preparar_vectores(
            app, [[0] * len(caso["u"]), [0] * len(caso["v"])],
            vector_a=caso["u"], vector_b=caso["v"], escalar=2
        )
        app.ejercicio_casos_restantes = deepcopy(casos)
        app.ejercicio_apartado_actual = indice
    elif solver in ("vector_independence", "polynomial_independence"):
        vectors = payload.get("vectors")
        if solver == "polynomial_independence":
            polynomials = payload["polynomials"]
            vectors = [[p.get("x", 0), p.get("x2", 0)] for p in polynomials]
        elif isinstance(vectors, dict):
            pares = payload.get("pairs") or []
            elegido = registro.get("_selected_part")
            indice = (list(pares).index(elegido) if elegido in pares else 0) if pares else 0
            nombres = pares[indice].split(",") if pares else list(vectors)[:2]
            vectors = [vectors[n.strip()] for n in nombres]
            app.ejercicio_pares_restantes = deepcopy(pares)
            app.ejercicio_apartado_actual = indice
        _preparar_vectores(app, vectors)
    elif solver == "vector_equation":
        A = _columnas_a_matriz(payload["vectors"])
        _preparar_sistema(app, A, payload["rhs"], payload.get("variables"))
    elif solver in (
        "determinant", "determinant_independence", "det_product", "inverse",
        "invertibility", "inverse_adjugate", "inverse_gauss_jordan",
        "cramer", "rref", "rref_classification", "matrix_expression",
        "matrix_property",
    ):
        if solver == "determinant_independence":
            A = _columnas_a_matriz(payload["vectors"])
            operation = "Determinante por cofactores (det A)"
            B = None
        else:
            A = payload.get("A")
            if solver == "rref_classification":
                matrices = payload["matrices"]
                sub = registro.get("_selected_part")
                if sub not in matrices:
                    sub = next(iter(matrices))
                A = matrices[sub]
                app.ejercicio_matrices_apartados = deepcopy(matrices)
                app.ejercicio_apartado_actual = sub
            B = payload.get("B")
            if solver == "cramer":
                _validar_vector(payload.get("b"), "Vector b", esperado=len(A))
                B = [[valor] for valor in payload["b"]]
            operation = {
                "determinant": "Determinante por cofactores (det A)",
                "inverse": "Inversa por adjunta (A⁻¹)" if payload.get("method") == "determinant" else "Inversa por Gauss-Jordan (A⁻¹)",
                "invertibility": "Determinante por cofactores (det A)",
                "inverse_adjugate": "Inversa por adjunta (A⁻¹)",
                "inverse_gauss_jordan": "Inversa por Gauss-Jordan (A⁻¹)",
                "cramer": "Regla de Cramer (Ax = b)",
                "rref": "Forma escalonada reducida (RREF)",
                "rref_classification": "Clasificar forma escalonada",
                "matrix_expression": None,
                "matrix_property": "Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ)",
                "det_product": "Verificar det(AB)=det(A)det(B)",
            }.get(solver)
            if solver == "matrix_expression":
                exprs = payload.get("expressions", [])
                expression = payload.get("expression", "")
                seleccionado = registro.get("_selected_part")
                if seleccionado in exprs:
                    expression = seleccionado
                if record_id := registro.get("id"):
                    if record_id == 64:
                        operation = "(A − 5/3 B) · C"
                    elif record_id == 65:
                        operation = "A · (B − 1/2 C)"
                    elif record_id == 68:
                        operation = "Aᵀ − A·B"
                app.ejercicio_operaciones_alternativas = deepcopy(exprs or [expression])
            if solver == "matrix_property":
                app.escalar_matriz.set(_txt(payload.get("r", 1)))
            if solver == "det_product":
                app.ejercicio_comparar_determinantes = True

        if A is None:
            raise ValueError("El payload no contiene la matriz A.")
        C = payload.get("C")
        if solver == "matrix_expression":
            if registro.get("id") == 68:
                selected_expression = registro.get("_selected_part")
                if selected_expression in (payload.get("expressions") or []):
                    operation = "Aᵀ − A·B" if "A^T" in selected_expression or "Aᵀ" in selected_expression else "A·B − Bᵀ"
                else:
                    operation = "Aᵀ − A·B"
            if registro.get("id") == 64:
                C = payload.get("C")
                operation = "(A − 5/3 B) · C"
            elif registro.get("id") == 65:
                C = payload.get("C")
                operation = "A · (B − 1/2 C)"
            elif registro.get("id") == 68:
                operation = "Aᵀ − A·B"
        _preparar_matrices(
            app, A, B, C=C, operacion=operation,
            escalar=payload.get("r") if solver == "matrix_property" else None
        )
    else:
        # Todos los solver declarados tienen un módulo de destino. Un solver que
        # aún carezca de formulario dedicado se muestra en su módulo y mantiene
        # íntegro el payload para su adaptador complementario.
        app.ejercicio_adaptador_pendiente = solver
        app.mostrar_vista(module)

    app.ejercicio_cargado = deepcopy(registro)
    app.ejercicio_cargado_payload = deepcopy(payload)
    app.ejercicio_vector_escalar_resta = solver == "vector_operations"
    app.ejercicio_apartado_seleccionado = registro.get("_selected_part")
    return {
        "exercise_id": registro["id"],
        "solver": solver,
        "module": module,
        "payload_fields": len(payload),
        "loaded": True,
    }
