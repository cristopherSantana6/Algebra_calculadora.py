"""Ejemplos de la guía de ejercicios, numerados del 1 al 131, para cargarlos en la calculadora.

Cada ejercicio tiene un título, una nota opcional y una lista de partes. Cada parte es
(etiqueta, tipo, datos): el tipo indica qué pantalla usar y los datos, qué escribir en ella.
Solo contiene datos; los cálculos los hacen los mismos módulos que usa la calculadora.
"""

from modulos.modulo_matrices import (
    multiplicar_matrices,
    multiplicar_matriz_escalar,
    restar_matrices,
    sumar_matrices,
    trasponer_matriz,
)
from utilidades.fracciones import formatear_fraccion, leer_fraccion

EJERCICIOS = {}


def _m(texto):
    """Convierte "1 2; 3 4" en una matriz de textos."""
    return [fila.split() for fila in texto.split(";")]


def _v(texto):
    """Convierte "1 2 3" en un vector de textos."""
    return texto.split()


def _numeros(matriz):
    return [[leer_fraccion(valor) for valor in fila] for fila in matriz]


def _textos(matriz):
    return [[formatear_fraccion(valor) for valor in fila] for fila in matriz]


def _agregar(numero, titulo, partes, nota=""):
    EJERCICIOS[numero] = {"titulo": titulo, "partes": partes, "nota": nota}


def _sistema(numero, titulo, aumentada, nota=""):
    _agregar(numero, titulo, [("Resolver con Gauss-Jordan", "sistema", {"aumentada": _m(aumentada)})], nota)


def _matriz(etiqueta, operacion, a, b=None, escalar=None):
    return (etiqueta, "matriz", {"operacion": operacion, "a": a, "b": b, "escalar": escalar})


# ---------------- Unidad I: sistemas (1 al 11 y 14 al 27) ----------------
for _n, _aumentada in {
    1: "1 2 1 -6; 4 -2 -1 -4; 2 -1 3 19",
    2: "1 2 -3 16; 3 1 -1 1; 2 -3 -4 3",
    3: "2 3 1 1; 5 3 4 2; 1 1 -1 1",
    4: "3 1 -1 1; 1 -1 2 3; 2 1 1 2",
    5: "2 1 1 2; 1 -1 2 4; 3 1 -1 1",
    6: "2 -1 1 3; 1 1 1 6; 1 2 -1 2",
    7: "1 2 -1 3; 2 4 -2 5; 1 -1 1 2",
    8: "1 5 7; -2 -7 -5",
    9: "3 6 -3; 5 7 10",
    10: "1 2 -13; 3 -2 1",
    11: "1 2 4; 1 -1 1",
}.items():
    _sistema(_n, "Sistema de ecuaciones", _aumentada)

# 12 y 13: se reduce cada matriz completa (con una columna de ceros como término independiente).
for _n, _incisos in {
    12: {"a": "1 0 0 0; 0 1 0 0; 0 0 1 1", "b": "1 0 1 0; 0 1 1 0; 0 0 0 1",
         "c": "1 0 0 0; 0 1 1 0; 0 0 0 0; 0 0 0 1", "d": "1 1 0 1 1; 0 2 0 2 2; 0 0 0 3 3; 0 0 0 0 4",
         "e": "0 1 1 1 1; 0 0 1 1 1; 0 0 0 0 1; 0 0 0 0 0"},
    13: {"a": "1 0 1 1; 0 1 1 1; 0 0 0 0", "b": "1 0 0 0; 0 2 0 0; 0 0 1 1",
         "c": "0 0 0 0; 1 2 0 0; 0 0 1 0; 0 0 0 1"},
}.items():
    _agregar(_n, "¿Escalonada o escalonada reducida?",
             [(f"Inciso {letra}", "sistema", {"aumentada": [fila + ["0"] for fila in _m(texto)]})
              for letra, texto in _incisos.items()],
             "La última columna de ceros es de apoyo. Si la matriz no cambia al reducirla, "
             "ya estaba en forma escalonada reducida.")

for _n, _aumentada in {
    14: "1 2 4 8; 2 4 6 8; 3 6 9 12",
    15: "1 2 4 5; 2 4 5 4; 4 5 4 2",
    16: "1 -3 -5 0; 0 1 1 3",
    17: "0 0 0 1 1 2; 1 2 3 4 5 10; 0 1 1 1 1 3; 0 0 1 2 3 4",
    18: "1 1 1 1 1 5; 1 1 1 1 1 5; 0 0 1 2 1 3; 0 0 0 1 1 2",
    19: "1 1 1 1 1 5; 0 1 2 1 0 4; 0 0 1 2 1 3; 0 0 0 1 1 2",
    20: "1 1 1 1 6; 2 2 2 2 12; 1 -1 1 -1 0; 3 1 2 1 10",
    21: "1 2 1 0 1 3; 2 4 0 1 2 6; 1 2 1 1 1 4; 3 6 2 1 4 9",
    22: "1 0 2 1 3 4; 0 1 1 2 1 3; 2 0 4 2 6 8; 1 1 3 3 4 7",
    23: "1 2 3 0 1 4; 2 4 6 0 2 8; 1 2 3 0 1 5",
    24: "1 2 0 1 1 4; 0 1 1 0 0 2; 0 0 1 1 -1 3; 0 0 0 1 2 5; 0 0 0 0 1 1",
    25: "1 2 1 0 3 6; 2 4 2 0 6 12; 1 0 -1 1 0 0; 0 1 1 1 0 3; 2 2 1 1 3 5",
    26: "1 2 1 -1 5; 2 4 3 1 14; 1 2 2 2 9",
    27: "1 -2 -1 3 0; -2 4 5 -5 3; 3 -6 -6 8 2",
}.items():
    _sistema(_n, "Forma escalonada reducida", _aumentada)

# ---------------- Forma matricial, producto A·v y combinaciones (28 al 43) ----------------
for _n, _aumentada in {
    28: "3 2 -1 5; -1 0 4 2; 0 2 3 -1",
    29: "1 -1 0 1; 2 1 1 2; 0 1 -1 0",
    30: "1 1 0 3; 2 -1 1 4; 0 1 2 3",
}.items():
    _agregar(_n, "Forma matricial Ax = b",
             [("Ver Ax = b", "forma_matricial", {"aumentada": _m(_aumentada)})])

for _n, _a, _vector in [
    (31, "1 2 0; -1 3 2; 2 0 -1", "2 -1 3"),
    (32, "1/2 0 1/3; 0 1/2 1/3; 1/3 1/3 0", "1 1 1"),
    (33, "2 1 -1; 1 1 0; 0 1 1", "1 2 1"),
]:
    _agregar(_n, "Producto A·v como combinación lineal",
             [("Calcular A·v", "matriz_vector",
               {"a": _m(_a), "u": _v(_vector), "v": _v(_vector), "accion": "producto"})])


def _vectores(etiqueta, operacion, a, b):
    return (etiqueta, "vectores", {"operacion": operacion, "a": _v(a), "b": _v(b)})


_agregar(34, "Operaciones con vectores", [
    _vectores("a) u + v", "suma", "-1 2", "-3 -1"),
    _vectores("a) u − 2v (B ya es 2v)", "resta", "-1 2", "-6 -2"),
    _vectores("b) u + v", "suma", "3 2", "2 -1"),
    _vectores("b) u − 2v (B ya es 2v)", "resta", "3 2", "4 -2"),
])

for _n, _aumentada in {
    35: "3 5 2; -2 0 -3; 8 -9 8",
    36: "3 7 -2 0; -2 3 1 0",
    37: "0 1 5 0; 4 6 -1 0; -1 3 -8 0",
    38: "3 -2 4 3; -2 -7 5 1; 5 4 -3 2",
}.items():
    _sistema(_n, "Ecuación vectorial y sistema equivalente", _aumentada)

# En las combinaciones, cada elemento de la lista es un vector generador.
for _n, _generadores, _b in [
    (39, ["1 0 -2", "-4 3 8", "2 5 -4"], "3 -7 -3"),
    (40, ["1 -2 0", "0 1 2", "5 -6 8"], "2 -1 6"),
    (41, ["1 -2 0", "0 1 2", "5 -6 8"], "2 -1 6"),
    (42, ["1 0 1", "-2 3 -2", "-6 7 5"], "11 -5 9"),
    (43, ["1 -1 -2", "5 -4 -7", "-3 1 0"], "-4 3 h"),
]:
    _agregar(_n, "Combinación lineal",
             [("Evaluar combinación lineal", "combinacion",
               {"vectores": [_v(g) for g in _generadores], "b": _v(_b)})])

# ---------------- Independencia lineal (44 al 49) ----------------
_U, _V, _W, _Z = "3 2 -4", "-6 1 7", "0 -5 2", "3 7 -5"


def _dependencia(etiqueta, *vectores):
    return (etiqueta, "dependencia", {"vectores": [_v(x) for x in vectores]})


_agregar(44, "Independencia lineal", [
    _dependencia("a) {u, v}", _U, _V), _dependencia("b) {u, w}", _U, _W), _dependencia("c) {u, z}", _U, _Z)])
_agregar(45, "Independencia lineal", [
    _dependencia("d) {v, w}", _V, _W), _dependencia("e) {v, z}", _V, _Z), _dependencia("f) {w, z}", _W, _Z)])
_agregar(46, "Polinomios", [_dependencia("Analizar", "0 1 -2", "0 -4 1", "0 -7 8")],
         "Cada vector son los coeficientes (constante, x, x²) de un polinomio.")
_agregar(47, "Independencia lineal", [_dependencia("Analizar", "1 2 0", "0 3 1")])
_agregar(48, "Independencia lineal", [_dependencia("Analizar", "1 -1 0", "1 1 2", "1 0 1")])
_sistema(49, "Intersección de dos planos", "1 4 -5 0; 2 -1 8 9")

# ---------------- Problemas de aplicación (50 al 60) ----------------
for _n, _titulo, _aumentada, _nota in [
    (50, "Minas de cobre y plata", "30 40 240; 600 380 2824",
     "a) 5v₁ es la producción de la mina 1 en 5 días. x1, x2: días que opera cada mina."),
    (51, "Balanceo: Al₂O₃ + C → Al + CO₂", "2 0 -1 0 0; 3 0 0 -2 0; 0 1 0 -1 0",
     "Filas: Al, O, C. Coeficientes enteros mínimos: 2, 3, 4, 3."),
    (52, "Balanceo: Alka-Seltzer", "1 0 -3 0 0 0; 1 8 -5 -2 0 0; 1 6 -6 0 -1 0; 3 7 -7 -1 -2 0",
     "Filas: Na, H, C, O. Coeficientes enteros mínimos: 3, 1, 1, 3, 3."),
    (53, "Balanceo: piedra caliza y lluvia ácida",
     "3 0 -2 0 0 0; 1 3 -1 0 -2 0; 0 1 0 -1 0 0; 0 1 0 0 -1 0; 1 0 0 -2 0 0",
     "Filas: H, O, Ca, C, carga. Coeficientes enteros mínimos: 2, 1, 3, 1, 1."),
    (54, "Balanceo: sulfuro de boro y agua", "2 0 -1 0 0; 3 0 0 -1 0; 0 2 -3 -2 0; 0 1 -3 0 0",
     "Filas: B, S, H, O. Coeficientes enteros mínimos: 1, 6, 2, 3."),
    (55, "Balanceo: fotosíntesis", "1 0 -6 0 0; 2 1 -6 -2 0; 0 2 -12 0 0",
     "Filas: C, O, H. Coeficientes enteros mínimos: 6, 6, 1, 6."),
    (56, "Red de flujo",
     "1 -1 0 0 0 0 -50; 0 1 -1 1 -1 0 0; 0 0 0 0 1 -1 60; 0 0 0 1 0 -1 50; 1 0 -1 0 0 0 -40",
     "Filas: nodos A a E. Mínimos: x2=50, x3=40, x4=50, x5=60."),
    (57, "Mezcla de cereales", "110 130 295; 4 3 9; 20 18 48; 2 5 8",
     "x1: porciones de Cheerios; x2: porciones de Quaker Natural."),
    (58, "Economía de tres sectores",
     "0.9 -0.1 -0.2 0; -0.8 0.9 -0.4 0; -0.1 -0.8 0.6 0; 0 0 1 100",
     "p1: combustibles, p2: manufactura, p3: servicios. La última fila fija p3 = 100."),
    (59, "Fábrica de sillas, mesas y escritorios", "2 3 5 180; 10 8 16 600; 3 4 6 240",
     "x1: sillas, x2: mesas, x3: escritorios. Filas: madera, tornillos, horas."),
    (60, "Inversión en tres fondos", "1 1 1 12000; 0.04 0.06 0.08 780; -2 0 1 0",
     "x1, x2, x3: dinero invertido al 4 %, 6 % y 8 %."),
]:
    _sistema(_n, _titulo, _aumentada, _nota)

# ---------------- Unidad II: operaciones y propiedades (61 al 68) ----------------
for _n, _a, _u, _vv in [
    (61, "3 -2; 4 1", "2 -1", "1 3"),
    (62, "1/2 1/3; -1/3 1/2", "1 0", "0 1"),
    (63, "2 -1; 1 3", "1 2", "3 -1"),
]:
    _agregar(_n, "Distributiva A(u + v) = Au + Av",
             [("Verificar A(u+v)", "matriz_vector",
               {"a": _m(_a), "u": _v(_u), "v": _v(_vv), "accion": "distributiva"})])

# 64: (M − 5/3·N)·P, encadenado en tres pasos.
_M64, _N64, _P64 = _m("3 -1; 0 -3; 5 1"), _m("12 -6; -9 0; 0 6"), _m("-3 -1 -5; -2 0 1")
_escalado = multiplicar_matriz_escalar(_numeros(_N64), leer_fraccion("5/3"))
_parentesis = restar_matrices(_numeros(_M64), _escalado)
_agregar(64, "(M − 5/3·N)·P", [
    _matriz("Paso 1: 5/3 · N", "Escalar (cA)", _N64, escalar="5/3"),
    _matriz("Paso 2: M − (5/3 N)", "Resta (A - B)", _M64, _textos(_escalado)),
    _matriz("Paso 3: resultado · P", "Multiplicación (A · B)", _textos(_parentesis), _P64),
])

# 65: P·(M − 1/2·N).
_P65, _M65, _N65 = _m("-1 8 -3; 0 10 -4"), _m("5 -6; -1 0; 0 3"), _m("-2 4; 0 2; -4 -6")
_escalado = multiplicar_matriz_escalar(_numeros(_N65), leer_fraccion("1/2"))
_parentesis = restar_matrices(_numeros(_M65), _escalado)
_agregar(65, "P·(M − 1/2·N)", [
    _matriz("Paso 1: 1/2 · N", "Escalar (cA)", _N65, escalar="1/2"),
    _matriz("Paso 2: M − (1/2 N)", "Resta (A - B)", _M65, _textos(_escalado)),
    _matriz("Paso 3: P · resultado", "Multiplicación (A · B)", _P65, _textos(_parentesis)),
])

# 66 y 67: se calculan por separado los dos lados de (r(A+B))ᵀ = r(Aᵀ+Bᵀ).
for _n, _a, _b, _r in [
    (66, "2 -1; 0 3; -4 5", "-1 4; 2 -2; 1 0", "-2"),
    (67, "1 -2; 3 4; -1 2", "2 1; -3 0; 5 -4", "3"),
]:
    _A, _B, _k = _m(_a), _m(_b), leer_fraccion(_r)
    _suma = sumar_matrices(_numeros(_A), _numeros(_B))
    _AT, _BT = trasponer_matriz(_numeros(_A)), trasponer_matriz(_numeros(_B))
    _agregar(_n, "(r(A+B))ᵀ = r(Aᵀ+Bᵀ)", [
        _matriz("Izq. 1: A + B", "Suma (A + B)", _A, _B),
        _matriz("Izq. 2: r(A+B)", "Escalar (cA)", _textos(_suma), escalar=_r),
        _matriz("Izq. 3: traspuesta", "Traspuesta (Aᵀ)", _textos(multiplicar_matriz_escalar(_suma, _k))),
        _matriz("Der. 1: Aᵀ", "Traspuesta (Aᵀ)", _A),
        _matriz("Der. 2: Bᵀ", "Traspuesta (Bᵀ)", _A, _B),
        _matriz("Der. 3: Aᵀ + Bᵀ", "Suma (A + B)", _textos(_AT), _textos(_BT)),
        _matriz("Der. 4: r(Aᵀ+Bᵀ)", "Escalar (cA)", _textos(sumar_matrices(_AT, _BT)), escalar=_r),
    ])

_A, _B = _m("-1 0 2; 1 3 -2; 0 2 -3"), _m("-2 0 -3; 2 -2 -1; 3 1 0")
_AB = _textos(multiplicar_matrices(_numeros(_A), _numeros(_B)))
_agregar(68, "Aᵀ − AB  y  AB − Bᵀ", [
    _matriz("Paso 1: Aᵀ", "Traspuesta (Aᵀ)", _A),
    _matriz("Paso 2: A · B", "Multiplicación (A · B)", _A, _B),
    _matriz("a) Aᵀ − AB", "Resta (A - B)", _textos(trasponer_matriz(_numeros(_A))), _AB),
    _matriz("Paso 3: Bᵀ", "Traspuesta (Bᵀ)", _A, _B),
    _matriz("b) AB − Bᵀ", "Resta (A - B)", _AB, _textos(trasponer_matriz(_numeros(_B)))),
])

# ---------------- Determinantes (69 al 76) ----------------
_SARRUS = "Determinante por Sarrus (det A)"
_COFACTORES = "Determinante por cofactores (det A)"
_REDUCCION = "Determinante por reducción de filas (det A)"
_GAUSS_JORDAN = "Inversa por Gauss-Jordan (A⁻¹)"
_ADJUNTA = "Inversa por adjunta (A⁻¹)"
_INVERSA = "Inversa (A⁻¹)"

for _n, _a in {
    69: "3 4 1; 1 1 2; 2 2 1",
    70: "1 0 0 3; 0 -1 0 4; 2 3 0 0; 1 5 -2 6",
    71: "1 0 -1 0; 2 1 0 -3; 0 -2 1 1; 1 2 0 -1",
    72: "1 0 1 1; 0 2 0 0; 0 1 -2 0; -1 0 -2 1",
    73: "1 3 5 2; 0 -1 3 4; 2 1 9 6; 3 2 4 8",
}.items():
    _partes = [_matriz("Cofactores", _COFACTORES, _m(_a)), _matriz("Reducción de filas", _REDUCCION, _m(_a))]
    if _n == 69:
        _partes.insert(0, _matriz("Sarrus", _SARRUS, _m(_a)))
    _agregar(_n, "Determinante", _partes)

_agregar(74, "Determinante en pocos pasos",
         [_matriz("Reducción de filas", _REDUCCION, _m("1 -3 1 -2; 2 -5 -1 -2; 0 -4 5 1; -3 10 -6 8"))])
_agregar(75, "Independencia con un determinante", [
    _matriz("Determinante de [v1 v2 v3]", _SARRUS, _m("5 -3 2; -7 3 -7; 9 -5 5")),
    _dependencia("Comprobar dependencia", "5 -7 9", "-3 3 -5", "2 -7 5"),
])
_A, _B = _m("2 1 0; 1 3 1; 0 1 2"), _m("1 0 2; 0 1 1; 1 1 0")
_agregar(76, "det(AB) = det(A)·det(B)", [
    _matriz("det(A)", _SARRUS, _A),
    _matriz("det(B)", _SARRUS, _B),
    _matriz("A · B", "Multiplicación (A · B)", _A, _B),
    _matriz("det(AB)", _SARRUS, _textos(multiplicar_matrices(_numeros(_A), _numeros(_B)))),
])

# ---------------- Matriz inversa (77 al 89) ----------------
for _n, _a in {77: "1 -2 -1; -1 5 6; 5 -4 5", 78: "2 3 4; 2 3 4; 2 3 4"}.items():
    _agregar(_n, "¿Es invertible?", [
        _matriz("Determinante", _SARRUS, _m(_a)), _matriz("Inversa", _INVERSA, _m(_a))])
_agregar(79, "Inversa por Gauss-Jordan",
         [_matriz("Gauss-Jordan [A | I]", _GAUSS_JORDAN, _m("2 1 1; 1 3 2; 1 0 0"))])
for _n, _a in {
    80: "1/2 1/2 0; 0 1/2 1/2; 1/2 0 1",
    81: "2 1 0; 1 1 1; 0 2 1",
    82: "1 2 0; 0 1 1; 1 0 1",
    83: "1 1 1; 3 0 -4; 1 2 5",
    84: "2 1 -1; 1 2 3; -1 1 2",
    85: "1 2 3; 2 3 4; 3 1 2",
}.items():
    _agregar(_n, "Inversa por adjunta", [
        _matriz("1) Determinante", _SARRUS, _m(_a)), _matriz("2) Adjunta e inversa", _ADJUNTA, _m(_a))])
for _n, _a in {
    86: "1 0 1 2 1; 2 1 0 1 1; 1 2 1 0 1; 0 1 2 1 2; 1 0 1 1 1",
    87: "1 1 2 2 1; 2 0 1 0 1; 1 1 0 0 1; 1 1 0 1 0; 2 0 1 1 1",
    88: "0 1 1 1 0; 1 1 0 1 0; 1 1 1 1 1; 1 0 1 2 1; 1 0 1 0 0",
    89: "1 0 0 0 0; 2 1 0 0 0; 1 1 1 0 0; 0 1 2 1 0; 1 0 1 1 3",
}.items():
    _agregar(_n, "Inversa 5×5 por Gauss-Jordan", [
        _matriz("a) Determinante", _REDUCCION, _m(_a)), _matriz("b) Gauss-Jordan", _GAUSS_JORDAN, _m(_a))])

# ---------------- Cramer (90 al 95) y LU (96 al 100) ----------------
for _n, _a, _b in [
    (90, "3 -4; -2 3", "15 -12"),
    (91, "5 -3; 2 -7", "-19 -25"),
    (92, "2 -4; 4 12", "5 15"),
    (93, "2 1 1; 3 -2 -3; 8 2 5", "6 5 11"),
    (94, "2 2 1; 1 2 1; -1 1 3", "7 0 1"),
    (95, "-5 8 10; 1 -7 0; 10 10 6", "-8 -2 9"),
]:
    _agregar(_n, "Regla de Cramer", [_matriz("Resolver con Cramer", "Regla de Cramer (Ax = b)",
                                            _m(_a), [[x] for x in _v(_b)])])

for _n, _a, _b in [
    (96, "2 -6 4; -4 8 0; 0 -4 6", "2 -4 6"),
    (97, "3 -7 -2; -3 5 1; 6 -4 0", "-7 5 2"),
    (98, "1 -1 2; 1 -3 1; 3 7 5", "0 -5 7"),
    (99, "2 -4 2; -4 5 2; 6 -9 1", "6 0 6"),
    (100, "2 1 1; 4 3 3; 8 7 9", "4 10 24"),
]:
    _agregar(_n, "Factorización LU", [("Resolver Ax = b", "lu", {"a": _m(_a), "b": _v(_b)})],
             "La calculadora obtiene las mismas L y U que da el enunciado.")

# ---------------- Unidad IV: representación y errores (101 al 108) ----------------
for _n, _numeros_guia in {
    101: [("a", "1101011", 2), ("b", "1011100", 2)],
    102: [("c", "1110101", 2), ("d", "1001110", 2)],
    103: [("e", "1111111", 2), ("f", "57203", 10)],
    104: [("g", "34518", 10), ("h", "92406", 10)],
    105: [("i", "61782", 10), ("j", "20145", 10)],
}.items():
    _agregar(_n, "Notación posicional",
             [(f"{letra}) {numero} (base {base})", "posicional", {"numero": numero, "base": base})
              for letra, numero, base in _numeros_guia])

# La actividad es la posición en la lista de Errores Numéricos (0 = cálculo directo).
_agregar(106, "Aproximación diferencial de x³", [("Propagación del error", "errores", {
    "actividad": 1, "campos": {"funcion": "x^3", "x": "2.5", "delta": "0.01"}})])
_agregar(107, "Errores de medición", [
    ("Puente", "errores", {"actividad": 0, "campos": {"verdadero": "10000", "aproximado": "9999"}}),
    ("Remache", "errores", {"actividad": 0, "campos": {"verdadero": "10", "aproximado": "9"}}),
])
_agregar(108, "Serie de Maclaurin de e^0.5", [("Calcular la serie", "errores", {
    "actividad": 5, "campos": {"x_serie": "0.5", "es": "0.05"}})])

# ---------------- Bisección (109 al 116) ----------------
for _n, _f, _a, _b, _es, _maximo in [
    (109, "x^3 - 2x - 5", "2", "3", "0.01", "100"),
    (110, "x^3 + x - 1", "0", "1", "0.01", "100"),
    (111, "e^x - 3x", "0", "1", "0.01", "100"),
    (112, "x^4 - x - 10", "1", "2", "0.01", "100"),
    (113, "x^3 - 4x - 1", "2", "3", "0.01", "5"),
    (114, "x^3 - x - 2", "1", "2", "1.5", "6"),
    (115, "x^4 - 5x^2 + 4", "0.6", "1.2", "1.5", "6"),
    (116, "x^3 + 4x^2 - 10", "1", "2", "1.5", "6"),
]:
    _agregar(_n, f"Bisección: {_f}", [("Calcular raíz", "biseccion", {
        "funcion": _f, "a": _a, "b": _b, "tolerancia": _es, "maximo": _maximo})])

# ---------------- Newton-Raphson (117 al 125) ----------------
for _n, _f, _x0, _es, _maximo in [
    (117, "x^3 - x - 2", "1.5", "0.01", "100"),
    (118, "x^3 - 2x - 5", "2", "0.01", "100"),
    (119, "e^(-x) - x", "0", "0.01", "100"),
    (120, "x^10 - 1", "1.1", "0.01", "100"),
    (121, "x^5 - 4x^4 + 5x^3 - 6x + 4", "-1.25", "0.01", "100"),
    (122, "x^3 - 2x - 5", "2", "0.000000000001", "3"),
    (123, "cos(x) - x", "0.5", "0.001", "100"),
    (124, "cos(x) - x", "1", "0.0001", "100"),
    (125, "x^2 - 5", "2", "0.0001", "100"),
]:
    _nota = ("Se piden solo 3 iteraciones: es normal que indique que no alcanzó la tolerancia."
             if _n == 122 else "")
    _agregar(_n, f"Newton-Raphson: {_f}", [("Calcular raíz", "newton", {
        "funcion": _f, "x0": _x0, "tolerancia": _es, "maximo": _maximo})], _nota)

# ---------------- Jacobi y Gauss-Seidel (126 al 131) ----------------
for _n, _metodo, _a, _b, _es in [
    (126, "Gauss-Seidel", "10 2 -1; -3 -6 2; 1 1 5", "27 -61.5 -21.5", "5"),
    (127, "Jacobi", "10 2 -1; -3 -6 2; 1 1 5", "27 -61.5 -21.5", "5"),
    (128, "Gauss-Seidel", "15 -3 -1; -3 18 -6; -4 -1 12", "3800 1200 2350", "5"),
    (129, "Jacobi", "15 -3 -1; -3 18 -6; -4 -1 12", "3800 1200 2350", "5"),
    (130, "Gauss-Seidel", "4 -1 1; 4 -8 1; -2 1 5", "7 -21 15", "1"),
    (131, "Jacobi", "4 -1 1; 4 -8 1; -2 1 5", "7 -21 15", "1"),
]:
    _agregar(_n, _metodo, [("Resolver sistema", "iterativo", {
        "metodo": _metodo, "a": _m(_a), "b": _v(_b), "tolerancia": _es})])
