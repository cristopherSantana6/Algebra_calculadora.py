"""Módulo para construir y evaluar expresiones matriciales armadas con clics.
Una expresión es una lista de tokens («A», «+», «T», «(» ...) que la interfaz va agregando;
aquí se decide qué token puede venir después, se convierte la lista en un árbol y se evalúa
reutilizando las operaciones de modulos/modulo_matrices.py. No usa NumPy ni funciones de álgebra lineal de math.
"""

from modulos.modulo_matrices import (  # noqa: F401
    comprobar_traspuesta_del_producto,
    inversa_por_adjunta,
    multiplicar_matrices,
    multiplicar_matriz_escalar,
    restar_matrices,
    sumar_matrices,
    trasponer_matriz,
)
from utilidades.fracciones import formatear_fraccion, leer_fraccion

CAPACIDAD_PILA = 7
BASES = ("A", "B")
GUARDADOS = tuple(f"R{i}" for i in range(1, CAPACIDAD_PILA + 1))
OPERANDOS = BASES + GUARDADOS
BINARIOS = ("+", "-", "*")
POSTFIJOS = ("T", "INV")
TODOS_LOS_TOKENS = OPERANDOS + BINARIOS + POSTFIJOS + ("(", ")")

# El producto por escalar es un token que lleva su valor: «c:-2», «c:1/2».
ESCALAR = "c:"

# Cómo se escribe cada token en la tira de la expresión.
_TEXTO = {"+": " + ", "-": " − ", "*": " · ", "T": "ᵀ", "INV": "⁻¹"}


def token_escalar(texto):
    """Crea el token «multiplicar por c»; genera ValueError si c no es un número."""
    return ESCALAR + formatear_fraccion(leer_fraccion(texto))


def es_escalar(token):
    """True si el token es un producto por escalar."""
    return token.startswith(ESCALAR)


def abiertos(tokens):
    """Cuenta los paréntesis «(» que todavía no se han cerrado."""
    return sum(1 for t in tokens if t == "(") - sum(1 for t in tokens if t == ")")


def siguientes_permitidos(tokens):
    """Devuelve el conjunto de tokens que se pueden agregar después de `tokens`.

    Tras un operando, «)» o un postfijo solo caben un operador, un postfijo o «)»;
    al inicio, tras un operador binario o tras «(» solo caben un operando, «(» o un
    escalar («c»). Tras un escalar solo caben un operando o «(».
    """
    if tokens and es_escalar(tokens[-1]):
        return set(OPERANDOS) | {"("}
    if not tokens or tokens[-1] in BINARIOS or tokens[-1] == "(":
        return set(OPERANDOS) | {"(", "c"}
    permitidos = set(BINARIOS) | set(POSTFIJOS)
    if abiertos(tokens) > 0:
        permitidos.add(")")
    return permitidos


def esta_completa(tokens):
    """Una expresión se puede evaluar si termina en operando, postfijo o «)» y está balanceada."""
    if not tokens or tokens[-1] in BINARIOS or tokens[-1] == "(" or es_escalar(tokens[-1]):
        return False
    return abiertos(tokens) == 0


def texto_expresion(tokens):
    """Convierte los tokens en el texto de solo lectura, por ejemplo «(A · Bᵀ) − (A⁻¹ · B)»."""
    partes = []
    for t in tokens:
        if es_escalar(t):
            c = t[len(ESCALAR):]
            # Los negativos y las fracciones van entre paréntesis para que se lean bien.
            partes.append(f"{c} · " if c.isdigit() else f"({c}) · ")
        else:
            partes.append(_TEXTO.get(t, t))
    return "".join(partes)


def nombres_usados(tokens):
    """Devuelve los operandos distintos que aparecen en la expresión, en orden."""
    vistos = []
    for t in tokens:
        if t in OPERANDOS and t not in vistos:
            vistos.append(t)
    return vistos


def parsear(tokens):
    """Convierte los tokens en un árbol de tuplas por descenso recursivo.

    Precedencia: postfijos (ᵀ, ⁻¹) > escalar > producto > suma y resta. Nodos:
    ("op", nombre), ("post", token, hijo), ("esc", c, hijo) y ("bin", token, izquierda, derecha).
    """
    if not esta_completa(tokens):
        raise ValueError("La expresión está incompleta.")
    posicion = 0

    def actual():
        return tokens[posicion] if posicion < len(tokens) else None

    def sumas():
        nonlocal posicion
        nodo = productos()
        while actual() in ("+", "-"):
            operador = tokens[posicion]
            posicion += 1
            nodo = ("bin", operador, nodo, productos())
        return nodo

    def productos():
        nonlocal posicion
        nodo = escalados()
        while actual() == "*":
            posicion += 1
            nodo = ("bin", "*", nodo, escalados())
        return nodo

    def escalados():
        nonlocal posicion
        token = actual()
        if token is not None and es_escalar(token):
            posicion += 1
            return ("esc", token[len(ESCALAR):], postfijos())
        return postfijos()

    def postfijos():
        nonlocal posicion
        nodo = base()
        while actual() in POSTFIJOS:
            nodo = ("post", tokens[posicion], nodo)
            posicion += 1
        return nodo

    def base():
        nonlocal posicion
        token = actual()
        posicion += 1
        if token == "(":
            nodo = sumas()
            posicion += 1  # consume «)»
            return nodo
        return ("op", token)

    return sumas()


def evaluar(arbol, contexto):
    """Evalúa el árbol con `contexto` (nombre → matriz) y devuelve una matriz nueva.

    Genera ValueError cuando una operación no es posible (dimensiones o matriz singular)
    o cuando un operando no tiene valor, por ejemplo un R3 vacío.
    """
    tipo = arbol[0]
    if tipo == "op":
        if arbol[1] not in contexto:
            raise ValueError(f"{arbol[1]} no tiene ningún resultado guardado.")
        return [fila[:] for fila in contexto[arbol[1]]]
    if tipo == "esc":
        return multiplicar_matriz_escalar(evaluar(arbol[2], contexto), leer_fraccion(arbol[1]))
    if tipo == "post":
        interior = evaluar(arbol[2], contexto)
        if arbol[1] == "T":
            return trasponer_matriz(interior)
        return inversa_por_adjunta(interior)["inversa"]
    izquierda, derecha = evaluar(arbol[2], contexto), evaluar(arbol[3], contexto)
    if arbol[1] == "+":
        return sumar_matrices(izquierda, derecha)
    if arbol[1] == "-":
        return restar_matrices(izquierda, derecha)
    return multiplicar_matrices(izquierda, derecha)


def evaluar_tokens(tokens, contexto):
    """Atajo: parsea y evalúa una lista de tokens. Devuelve la matriz resultante."""
    return evaluar(parsear(tokens), contexto)
