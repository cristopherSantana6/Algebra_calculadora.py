
"""Módulo para realizar eliminación Gaussiana y Gauss-Jordan en matrices.
Implementa contenidos de Álgebra Lineal relacionados con sistemas de ecuaciones.
Utiliza Fraction para conservar los resultados racionales de forma exacta.
Unidad: sistemas de ecuaciones lineales de Álgebra Lineal (MTM0120), Universidad Americana.
Elaborado por: Patricia del Carmen Oquist Talavera y Rafael Antonio Arauz Navarro
"""


import re
from fractions import Fraction

from utilidades.fracciones import formatear_fraccion, leer_fraccion
from utilidades.formato import formatear_operacion_eliminacion


ZERO = Fraction(0, 1)


def es_cero(valor):
    """Determina si un valor es exactamente cero y devuelve True o False."""
    return valor == ZERO


def copiar_matriz(matriz):
    """Recibe una matriz y devuelve una copia independiente de sus filas."""
    return [fila[:] for fila in matriz]


def intercambiar_filas(matriz, fila_a, fila_b):
    """Recibe una matriz y dos índices de fila; intercambia ambas filas."""
    matriz[fila_a], matriz[fila_b] = matriz[fila_b], matriz[fila_a]


def limpiar_ceros(matriz, numero_variables):
    """Normaliza los valores cero de una matriz aumentada."""
    for i in range(len(matriz)):
        for j in range(numero_variables + 1):
            if es_cero(matriz[i][j]):
                matriz[i][j] = ZERO


def eliminacion_gaussiana(matriz, numero_variables):
    """Reduce la matriz aumentada a forma escalonada y guarda cada paso."""
    matriz_trabajo = [[Fraction(valor) for valor in fila] for fila in matriz]
    filas = len(matriz_trabajo)
    fila_pivote = 0
    pivotes = []
    pasos = [
        {
            "titulo": "Matriz inicial",
            "operacion": "Inicio del proceso de eliminación por filas.",
            "matriz": copiar_matriz(matriz_trabajo),
        }
    ]

    for columna in range(numero_variables):
        if fila_pivote >= filas:
            break

        # Se busca el mayor pivote disponible para evitar divisiones innecesarias
        # y reducir problemas numéricos durante la eliminación.
        fila_mejor = fila_pivote
        for fila in range(fila_pivote + 1, filas):
            if abs(matriz_trabajo[fila][columna]) > abs(matriz_trabajo[fila_mejor][columna]):
                fila_mejor = fila

        if es_cero(matriz_trabajo[fila_mejor][columna]):
            pasos.append({
                "titulo": f"Columna {columna + 1} sin pivote",
                "operacion": (
                    f"No se encontró pivote distinto de cero en la columna {columna + 1}; "
                    "se continúa."
                ),
                "matriz": copiar_matriz(matriz_trabajo),
            })
            continue

        if fila_mejor != fila_pivote:
            intercambiar_filas(matriz_trabajo, fila_mejor, fila_pivote)
            pasos.append({
                "titulo": "Intercambio de filas",
                "operacion": f"R{fila_pivote + 1} ↔ R{fila_mejor + 1}",
                "matriz": copiar_matriz(matriz_trabajo),
            })

        pivote = matriz_trabajo[fila_pivote][columna]
        # Si el pivote ya vale 1, dividir entre 1 sería un paso innecesario.
        if pivote != 1:
            for j in range(columna, numero_variables + 1):
                matriz_trabajo[fila_pivote][j] /= pivote

            limpiar_ceros(matriz_trabajo, numero_variables)
            pasos.append({
                "titulo": "Normalización del pivote",
                "operacion": f"R{fila_pivote + 1} ← R{fila_pivote + 1} / ({formatear_fraccion(pivote)})",
                "matriz": copiar_matriz(matriz_trabajo),
            })

        for fila in range(fila_pivote + 1, filas):
            factor = matriz_trabajo[fila][columna]
            if es_cero(factor):
                continue

            for j in range(columna, numero_variables + 1):
                matriz_trabajo[fila][j] -= factor * matriz_trabajo[fila_pivote][j]

            limpiar_ceros(matriz_trabajo, numero_variables)
            pasos.append({
                "titulo": "Eliminación debajo del pivote",
                "operacion": formatear_operacion_eliminacion(
                    fila + 1,
                    fila_pivote + 1,
                    factor,
                ),
                "matriz": copiar_matriz(matriz_trabajo),
            })

        pivotes.append((fila_pivote, columna))
        fila_pivote += 1

    limpiar_ceros(matriz_trabajo, numero_variables)

    return (
        matriz_trabajo,
        pivotes,
        detectar_inconsistencia(matriz_trabajo, numero_variables),
        pasos,
    )


def formatear_operacion_division(fila, divisor):
    """Formato de división de fila como se escribe en papel."""
    return f"R{fila} ÷ ({formatear_fraccion(divisor)}) → R{fila}"


def gauss_jordan(matriz, numero_variables):
    """Reduce una matriz aumentada a su forma escalonada reducida.
       Recibe la matriz y el número de variables; devuelve la matriz
       reducida, las posiciones pivote, la inconsistencia y los pasos.
       """
    matriz_trabajo = [[Fraction(valor) for valor in fila] for fila in matriz]
    filas = len(matriz_trabajo)
    fila_pivote = 0
    pivotes = []
    pasos = [{
        "titulo": "Matriz inicial",
        "operacion": "Inicio del proceso de Gauss-Jordan.",
        "matriz": copiar_matriz(matriz_trabajo),
    }]

    for columna in range(numero_variables):
        if fila_pivote >= filas:
            break

        fila_mejor = fila_pivote
        for fila in range(fila_pivote + 1, filas):
            if abs(matriz_trabajo[fila][columna]) > abs(matriz_trabajo[fila_mejor][columna]):
                fila_mejor = fila

        if es_cero(matriz_trabajo[fila_mejor][columna]):
            pasos.append({
                "titulo": f"Columna {columna + 1} sin pivote",
                "operacion": f"No hay pivote distinto de cero en la columna {columna + 1}; se continúa.",
                "matriz": copiar_matriz(matriz_trabajo),
            })
            continue

        if fila_mejor != fila_pivote:
            intercambiar_filas(matriz_trabajo, fila_mejor, fila_pivote)
            pasos.append({
                "titulo": "Intercambio de filas",
                "operacion": f"R{fila_pivote + 1} ↔ R{fila_mejor + 1}",
                "matriz": copiar_matriz(matriz_trabajo),
            })

        pivote = matriz_trabajo[fila_pivote][columna]
        if pivote != 1:
            for j in range(columna, numero_variables + 1):
                matriz_trabajo[fila_pivote][j] /= pivote
            limpiar_ceros(matriz_trabajo, numero_variables)
            pasos.append({
                "titulo": "División de la fila pivote",
                "operacion": formatear_operacion_division(fila_pivote + 1, pivote),
                "matriz": copiar_matriz(matriz_trabajo),
            })

        # Gauss-Jordan elimina tanto debajo como encima del pivote.
        for fila in range(filas):
            if fila == fila_pivote:
                continue
            factor = matriz_trabajo[fila][columna]
            if es_cero(factor):
                continue
            for j in range(columna, numero_variables + 1):
                matriz_trabajo[fila][j] -= factor * matriz_trabajo[fila_pivote][j]
            limpiar_ceros(matriz_trabajo, numero_variables)
            pasos.append({
                "titulo": "Eliminación de la columna pivote",
                "operacion": formatear_operacion_eliminacion(fila + 1, fila_pivote + 1, factor),
                "matriz": copiar_matriz(matriz_trabajo),
            })

        pivotes.append((fila_pivote, columna))
        fila_pivote += 1

    limpiar_ceros(matriz_trabajo, numero_variables)
    inconsistente = detectar_inconsistencia(matriz_trabajo, numero_variables)
    return matriz_trabajo, pivotes, inconsistente, pasos


def detectar_inconsistencia(matriz, numero_variables):
    """Detecta si un sistema tiene una fila de coeficientes cero
       con término independiente distinto de cero. Recibe la matriz
       aumentada y el número de variables; devuelve True o False.
       """
    for fila in matriz:
        coeficientes_cero = all(
            es_cero(fila[j]) for j in range(numero_variables)
        )
        if coeficientes_cero and not es_cero(fila[numero_variables]):
            return True
    return False


def es_homogeneo(matriz, numero_variables):
    """Determina si todos los términos independientes del sistema son cero."""
    return all(es_cero(fila[numero_variables]) for fila in matriz)


def obtener_clasificacion(matriz_escalonada, numero_variables, pivotes, inconsistente):
    """Clasifica el sistema según sus pivotes y filas inconsistentes."""
    if inconsistente:
        return "inconsistente", []

    if len(pivotes) == numero_variables:
        return "unica", []

    columnas_pivote = {columna for _, columna in pivotes}
    variables_libres = [
        columna
        for columna in range(numero_variables)
        if columna not in columnas_pivote
    ]
    return "infinita", variables_libres


def resolver_solucion_unica(matriz_escalonada, numero_variables, pivotes):
    """Resuelve por sustitución regresiva usando aritmética racional exacta."""
    solucion = [ZERO] * numero_variables

    for fila_pivote, columna_pivote in reversed(pivotes):
        valor = matriz_escalonada[fila_pivote][numero_variables]

        for columna in range(columna_pivote + 1, numero_variables):
            valor -= matriz_escalonada[fila_pivote][columna] * solucion[columna]

        coeficiente = matriz_escalonada[fila_pivote][columna_pivote]
        solucion[columna_pivote] = valor / coeficiente

    return solucion


def solucion_general(matriz_aumentada, numero_variables, letra="x"):
    """Escribe la solución general de un sistema consistente a partir de su forma escalonada reducida.
    Devuelve una línea por variable: las básicas despejadas en función de las libres.
    Lista vacía si el sistema es inconsistente.
    """
    reducida, pivotes, inconsistente, _ = gauss_jordan(matriz_aumentada, numero_variables)
    if inconsistente:
        return []
    fila_de = {columna: fila for fila, columna in pivotes}
    libres = [j for j in range(numero_variables) if j not in fila_de]
    lineas = []
    for j in range(numero_variables):
        if j not in fila_de:
            lineas.append(f"{letra}{j + 1} es libre")
            continue
        fila = reducida[fila_de[j]]
        constante = fila[numero_variables]
        expresion = formatear_fraccion(constante).replace("-", "−") if constante != 0 else ""
        for libre in libres:
            # Al pasar el término al otro lado de la igualdad cambia de signo.
            coeficiente = -fila[libre]
            if coeficiente == 0:
                continue
            magnitud = abs(coeficiente)
            if magnitud == 1:
                factor = ""
            elif magnitud.denominator == 1:
                factor = formatear_fraccion(magnitud)
            else:
                factor = f"({formatear_fraccion(magnitud)})"
            termino = f"{factor}{letra}{libre + 1}"
            if expresion:
                expresion += f" {'+' if coeficiente > 0 else '−'} {termino}"
            else:
                expresion = termino if coeficiente > 0 else f"−{termino}"
        lineas.append(f"{letra}{j + 1} = {expresion or '0'}")
    return lineas


def separar_h(texto):
    """Separa una entrada como "h", "-2h" o "h+3" en (constante, coeficiente de h)."""
    limpio = str(texto).replace(" ", "").replace("*", "").lower()
    terminos = re.findall(r"[+-]?[^+-]+", limpio)
    if not terminos or "".join(terminos) != limpio:
        raise ValueError(f"'{texto}' no es una entrada válida. Ejemplos: 3, h, -2h, h+1.")
    constante, coeficiente = ZERO, ZERO
    for termino in terminos:
        if termino.endswith("h"):
            factor = termino[:-1]
            factor = factor + "1" if factor in ("", "+", "-") else factor
            coeficiente += leer_fraccion(factor)
        else:
            constante += leer_fraccion(termino)
    return constante, coeficiente


def valores_de_h(matriz_a, vector_b):
    """Halla los h que hacen consistente A·c = b(h), con b dado como pares (constante, coeficiente de h).
    Las operaciones de fila solo dependen de A, así que se reducen [A | constantes] y [A | coeficientes].
    """
    k = len(matriz_a[0])
    constantes = gauss_jordan([f + [b[0]] for f, b in zip(matriz_a, vector_b)], k)[0]
    coeficientes = gauss_jordan([f + [b[1]] for f, b in zip(matriz_a, vector_b)], k)[0]

    condiciones, valores, imposible = [], set(), False
    for fila_c, fila_h in zip(constantes, coeficientes):
        if any(fila_c[:k]):
            continue
        # Fila 0 ... 0 | c + d·h: el sistema solo es consistente si c + d·h = 0.
        c, d = fila_c[k], fila_h[k]
        if c == 0 and d == 0:
            continue
        condiciones.append((c, d))
        if d == 0:
            imposible = True
        else:
            valores.add(-c / d)

    if imposible or len(valores) > 1:
        estado, h = "ninguno", None
    elif valores:
        estado, h = "unico", valores.pop()
    else:
        estado, h = "todos", None
    # Matriz para mostrar: [A reducida | término constante | coeficiente de h].
    reducida = [fila_c + [fila_h[k]] for fila_c, fila_h in zip(constantes, coeficientes)]
    return {"estado": estado, "h": h, "condiciones": condiciones, "reducida": reducida}


def verificar_solucion(matriz_original, solucion):
    """Comprueba la solución sustituyéndola en el sistema original."""
    for fila in matriz_original:
        suma = ZERO
        for i, valor in enumerate(solucion):
            suma += fila[i] * valor
        if suma != fila[-1]:
            return False
    return True