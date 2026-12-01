"""
Incluye:
1. Cálculo de errores.
2. Propagación del error.
3. Truncamiento y redondeo iterativo.
4. Inestabilidad numérica.
5. Representación en punto flotante y tipos de errores.

Las funciones realizan cálculos y devuelven resultados.
No dependen de input(), print() ni de Tkinter.
"""

import math
from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_DOWN,
    ROUND_HALF_UP
)

import numpy as np
import sympy as sp


def validar_real(valor, nombre="Valor"):
    """Convierte un valor a float y verifica que sea finito.
    Genera un error si el dato no es numérico o válido.
    """
    try:
        numero = float(valor)
    except (ValueError, TypeError, OverflowError):
        raise ValueError(
            f"{nombre} debe ser un número válido."
        ) from None

    if not math.isfinite(numero):
        raise ValueError(
            f"{nombre} debe ser un número finito."
        )

    return numero


# ------------------------------------------------------
# 1. CÁLCULO DIRECTO DE ERRORES
# ------------------------------------------------------

def calcular_errores(valor_verdadero, valor_aproximado):
    """Calcula los errores absoluto, relativo y porcentual.
    Valida los valores y explica los resultados obtenidos.
    """

    xv = validar_real(valor_verdadero, "Valor verdadero")
    xa = validar_real(valor_aproximado, "Valor aproximado")

    error_absoluto = abs(xv - xa)

    if not math.isfinite(error_absoluto):
        raise ValueError("El error calculado no es finito.")

    # El error relativo no se define cuando el valor verdadero es cero.
    if xv == 0:
        error_relativo = None
        error_porcentual = None
        explicacion = (
            "El valor verdadero es cero. "
            "El error relativo y el porcentual no están "
            "definidos porque no se puede dividir entre cero."
        )
    else:
        error_relativo = error_absoluto / abs(xv)
        error_porcentual = error_relativo * 100

        explicacion = (
            "El error absoluto mide la diferencia entre "
            "el valor verdadero y el aproximado. "
            "El error relativo compara esa diferencia "
            "con la magnitud del valor verdadero."
        )

    return {
        "valor_verdadero": xv,
        "valor_aproximado": xa,
        "error_absoluto": error_absoluto,
        "error_relativo": error_relativo,
        "error_porcentual": error_porcentual,
        "explicacion": explicacion
    }


# ------------------------------------------------------
# 2. PROPAGACIÓN DEL ERROR
# ------------------------------------------------------

def funcion_propagacion(x):
    """Evalúa la función f(x) = sin(x) + x².
    Se utiliza para estudiar la propagación del error.
    """
    return math.sin(x) + x ** 2


def derivada_propagacion(x):
    """Evalúa la derivada f'(x) = cos(x) + 2x.
    Permite estimar el cambio de la función ante una perturbación.
    """
    return math.cos(x) + 2 * x


def calcular_propagacion(x, delta_x):
    """Estima el cambio en f(x) producido por una perturbación.
    Compara la derivada analítica, la numérica y el cambio real.
    Devuelve los cálculos y las diferencias obtenidas.
    """

    x = validar_real(x, "Valor de x")
    delta_x = validar_real(delta_x, "Perturbación Δx")

    if abs(x) > 1e100:
        raise ValueError(
            "El valor de x es demasiado grande para "
            "esta simulación."
        )

    x_perturbado = x + delta_x

    if not math.isfinite(x_perturbado):
        raise ValueError(
            "La perturbación produce un valor no finito."
        )

    fx = funcion_propagacion(x)
    fx_perturbada = funcion_propagacion(x_perturbado)

    # Derivada analítica de la función propuesta.
    derivada_exacta = derivada_propagacion(x)

    # Derivada numérica mediante diferencia central.
    h = 1e-5 * max(1.0, abs(x))

    derivada_numerica = (
        funcion_propagacion(x + h)
        - funcion_propagacion(x - h)
    ) / (2 * h)

    # Aproximación de primer orden: Δy ≈ f'(x) · Δx.
    delta_y_aproximado = derivada_exacta * delta_x
    delta_y_numerico = derivada_numerica * delta_x

    delta_y_real = fx_perturbada - fx

    diferencia = abs(
        delta_y_aproximado - delta_y_real
    )

    diferencia_numerica = abs(
        delta_y_numerico - delta_y_real
    )

    valores = (
        fx, fx_perturbada,
        derivada_exacta, derivada_numerica,
        delta_y_aproximado, delta_y_numerico,
        delta_y_real, diferencia, diferencia_numerica
    )

    if not all(math.isfinite(v) for v in valores):
        raise ValueError(
            "La operación produjo resultados no finitos."
        )

    return {
        "funcion": "sin(x) + x**2",
        "derivada": "cos(x) + 2*x",
        "x": x,
        "delta_x": delta_x,
        "fx": fx,
        "fx_perturbada": fx_perturbada,
        "derivada_exacta": derivada_exacta,
        "derivada_numerica": derivada_numerica,
        "delta_y_aproximado": delta_y_aproximado,
        "delta_y_numerico": delta_y_numerico,
        "delta_y_real": delta_y_real,
        "diferencia": diferencia,
        "diferencia_numerica": diferencia_numerica,
        "explicacion": (
            "La derivada permite estimar cómo cambia "
            "la función ante una pequeña perturbación. "
            "Es una aproximación de primer orden que "
            "generalmente mejora cuando Δx es pequeño."
        )
    }


# ------------------------------------------------------
# 3. TRUNCAMIENTO VS. REDONDEO
# ------------------------------------------------------

def simular_truncamiento_redondeo(
        incremento="0.1666666667",
        repeticiones=12,
        decimales=2):
    """Simula sumas repetidas con truncamiento y redondeo.
    Aproxima cada incremento antes de acumularlo.
    Registra los errores en cada repetición.
    """

    try:
        incremento = Decimal(str(incremento))
        repeticiones = int(repeticiones)
        decimales = int(decimales)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(
            "Revise el incremento, las repeticiones "
            "y la cantidad de decimales."
        ) from None

    if not incremento.is_finite():
        raise ValueError("El incremento debe ser finito.")

    if not 1 <= repeticiones <= 1000:
        raise ValueError(
            "Las repeticiones deben estar entre 1 y 1000."
        )

    if not 0 <= decimales <= 10:
        raise ValueError(
            "Los decimales deben estar entre 0 y 10."
        )

    # Decimal permite controlar las cifras sin añadir errores binarios de float.
    unidad = Decimal(1).scaleb(-decimales)

    truncado = incremento.quantize(
        unidad, rounding=ROUND_DOWN
    )

    redondeado = incremento.quantize(
        unidad, rounding=ROUND_HALF_UP
    )

    acumulado_truncado = Decimal(0)
    acumulado_redondeado = Decimal(0)

    pasos = []

    # Guardar la evolución del error para mostrarla en la gráfica.
    for k in range(1, repeticiones + 1):
        acumulado_truncado += truncado
        acumulado_redondeado += redondeado

        valor_referencia = incremento * k

        pasos.append({
            "iteracion": k,
            "referencia": float(valor_referencia),
            "truncamiento": float(acumulado_truncado),
            "redondeo": float(acumulado_redondeado),
            "error_truncamiento": float(abs(
                valor_referencia - acumulado_truncado
            )),
            "error_redondeo": float(abs(
                valor_referencia - acumulado_redondeado
            ))
        })

    referencia_final = incremento * repeticiones

    return {
        "incremento": str(incremento),
        "repeticiones": repeticiones,
        "decimales": decimales,
        "incremento_truncado": str(truncado),
        "incremento_redondeado": str(redondeado),
        "referencia_final": float(referencia_final),
        "resultado_truncado": float(acumulado_truncado),
        "resultado_redondeado": float(acumulado_redondeado),
        "error_truncamiento": float(abs(
            referencia_final - acumulado_truncado
        )),
        "error_redondeo": float(abs(
            referencia_final - acumulado_redondeado
        )),
        "pasos": pasos,
        "explicacion": (
            "El truncamiento elimina las cifras sobrantes "
            "sin ajustar el último dígito conservado. "
            "El redondeo ajusta ese dígito según la cifra "
            "siguiente. Repetir operaciones puede acumular "
            "los errores de aproximación."
        )
    }


# ------------------------------------------------------
# 4. INESTABILIDAD NUMÉRICA
# ------------------------------------------------------

def analizar_inestabilidad(x):
    """Compara dos expresiones matemáticas equivalentes.
    Muestra la pérdida de precisión por cancelación numérica.
    Recibe un valor positivo y devuelve ambos resultados.
    """

    x = validar_real(x, "Valor de x")

    if x <= 0 or x > 1e150:
        raise ValueError(
            "Ingrese un valor positivo de x, "
            "menor o igual que 1e150."
        )

    # Forma directa: puede perder cifras por cancelación.
    resultado_directo = math.sqrt(x ** 2 + 1) - x

    # Forma algebraicamente equivalente y más estable.
    resultado_estable = 1 / (
        math.sqrt(x ** 2 + 1) + x
    )

    diferencia = abs(
        resultado_directo - resultado_estable
    )

    return {
        "x": x,
        "expresion_directa": "sqrt(x**2 + 1) - x",
        "expresion_estable": "1/(sqrt(x**2 + 1) + x)",
        "resultado_directo": resultado_directo,
        "resultado_estable": resultado_estable,
        "diferencia": diferencia,
        "explicacion": (
            "Al restar dos números muy parecidos, "
            "pueden perderse cifras significativas. "
            "La expresión reformulada evita esa resta "
            "y suele producir un resultado más estable."
        )
    }


# ------------------------------------------------------
# 5. PUNTO FLOTANTE
# ------------------------------------------------------

def analizar_punto_flotante():
    """Demuestra las limitaciones del punto flotante float64.
    Calcula el épsilon de máquina y ejemplos de overflow y underflow.
    """

    # Algunos decimales no se representan exactamente en binario.
    suma = 0.1 + 0.2
    comparacion = suma == 0.3

    # Separación entre 1.0 y el siguiente float64 representable.
    epsilon = float(np.finfo(float).eps)

    # Overflow: el resultado excede el rango del float.
    with np.errstate(over="ignore", under="ignore"):
        overflow = np.float64(1e308) * np.float64(10)

        # Menor subnormal positivo representable.
        minimo_positivo = np.nextafter(
            np.float64(0), np.float64(1)
        )

        # Su mitad ya no puede representarse en float64.
        underflow = minimo_positivo / np.float64(2)

    return {
        "suma": suma,
        "comparacion": comparacion,
        "epsilon": epsilon,
        "overflow": float(overflow),
        "underflow": float(underflow),
        "minimo_positivo": float(minimo_positivo),
        "explicacion": (
            "Muchos decimales, como 0.1 y 0.2, "
            "no tienen una representación binaria exacta "
            "en punto flotante. Por eso la suma puede "
            "diferir ligeramente de 0.3.\n\n"
            "El épsilon de máquina es la distancia entre "
            "1.0 y el siguiente número representable mayor "
            "en doble precisión.\n\n"
            "Overflow ocurre cuando un resultado excede "
            "el rango representable. Underflow ocurre "
            "cuando un resultado no nulo es demasiado "
            "pequeño para representarse con la precisión "
            "disponible."
        )
    }


# ------------------------------------------------------
# 6. DEFINICIONES DE TIPOS DE ERROR
# ------------------------------------------------------

def obtener_tipos_errores():
    """Devuelve una lista de tipos de errores numéricos.
    Incluye una definición y un ejemplo para cada tipo.
    """

    return [
        {
            "tipo": "Error inherente",
            "definicion": (
                "Error que ya existe en los datos iniciales."
            ),
            "ejemplo": (
                "Medir una longitud como 2.5 m cuando "
                "su valor real es 2.503 m."
            )
        },
        {
            "tipo": "Error de redondeo",
            "definicion": (
                "Se produce al aproximar un número "
                "a una cantidad limitada de cifras."
            ),
            "ejemplo": "Redondear 3.14159 a 3.14."
        },
        {
            "tipo": "Error de truncamiento",
            "definicion": (
                "Se produce al sustituir un proceso "
                "matemático por una aproximación finita."
            ),
            "ejemplo": (
                "Aproximar e^x mediante los primeros "
                "términos de su serie de Taylor."
            )
        },
        {
            "tipo": "Overflow",
            "definicion": (
                "Un resultado excede el rango máximo "
                "representable por el tipo numérico."
            ),
            "ejemplo": (
                "Multiplicar dos valores float64 muy grandes."
            )
        },
        {
            "tipo": "Underflow",
            "definicion": (
                "Un resultado no nulo es demasiado pequeño "
                "para representarse adecuadamente."
            ),
            "ejemplo": (
                "Dividir entre dos el menor número "
                "subnormal positivo de float64."
            )
        },
        {
            "tipo": "Error del modelo matemático",
            "definicion": (
                "Ocurre cuando el modelo simplifica "
                "o no representa completamente la realidad."
            ),
            "ejemplo": (
                "Predecir el movimiento de un objeto "
                "sin considerar la resistencia del aire."
            )
        }
    ]


# ------------------------------------------------------
# 7. APROXIMACIÓN DIFERENCIAL
# ------------------------------------------------------
def calcular_error_diferencial(expresion, x, dx):
    """Calcula df=f'(x)dx y lo compara con Δf=f(x+dx)-f(x)."""
    try:
        valor_x = validar_real(x, "Valor de x")
        incremento = validar_real(dx, "Incremento Δx")
        simbolo = sp.Symbol("x", real=True)
        permitidas = {
            "x": simbolo, "sin": sp.sin, "cos": sp.cos,
            "tan": sp.tan, "exp": sp.exp, "log": sp.log,
            "sqrt": sp.sqrt, "pi": sp.pi, "E": sp.E,
        }
        funcion = sp.sympify(str(expresion).replace("^", "**"), locals=permitidas)
        if funcion.free_symbols - {simbolo}:
            raise ValueError("La función solo puede depender de x.")
        derivada = sp.diff(funcion, simbolo)
        f = sp.lambdify(simbolo, funcion, modules=["math"])
        df = sp.lambdify(simbolo, derivada, modules=["math"])
        fx = float(f(valor_x))
        derivada_x = float(df(valor_x))
        fx_mas_dx = float(f(valor_x + incremento))
        cambio_aproximado = derivada_x * incremento
        cambio_exacto = fx_mas_dx - fx
        diferencia = abs(cambio_exacto - cambio_aproximado)
    except (TypeError, ValueError, OverflowError, ZeroDivisionError) as error:
        raise ValueError(f"No se pudo evaluar el ejercicio diferencial: {error}") from error
    valores = (fx, derivada_x, fx_mas_dx, cambio_aproximado, cambio_exacto, diferencia)
    if not all(math.isfinite(v) for v in valores):
        raise ValueError("El cálculo diferencial produjo un valor no finito.")
    return {
        "funcion": str(funcion),
        "derivada": str(derivada),
        "x": valor_x,
        "dx": incremento,
        "fx": fx,
        "fx_mas_dx": fx_mas_dx,
        "cambio_aproximado": cambio_aproximado,
        "cambio_exacto": cambio_exacto,
        "diferencia_absoluta": diferencia,
    }


# ------------------------------------------------------
# 8. SERIE DE MACLAURIN PARA e^x
# ------------------------------------------------------
def aproximar_exp_maclaurin(x, valor_verdadero, tolerancia_porcentual, max_terminos=1000):
    """Suma e^x término a término y registra errores verdadero y aproximado."""
    x = validar_real(x, "Valor de x")
    verdadero = validar_real(valor_verdadero, "Valor verdadero")
    tolerancia = validar_real(tolerancia_porcentual, "Tolerancia porcentual")
    if verdadero == 0 or tolerancia <= 0 or not 1 <= int(max_terminos) <= 10000:
        raise ValueError("Revise valor verdadero, tolerancia y máximo de términos.")
    suma = 0.0
    anterior = None
    tabla = []
    for n in range(int(max_terminos)):
        termino = x ** n / math.factorial(n)
        suma += termino
        error_verdadero = abs((verdadero - suma) / verdadero) * 100
        error_aproximado = (
            None if anterior is None or suma == 0
            else abs((suma - anterior) / suma) * 100
        )
        tabla.append({
            "n": n,
            "termino": termino,
            "aproximacion": suma,
            "error_verdadero_porcentual": error_verdadero,
            "error_aproximado_porcentual": error_aproximado,
        })
        if error_aproximado is not None and error_aproximado < tolerancia:
            break
        anterior = suma
    return {
        "x": x,
        "valor_verdadero": verdadero,
        "aproximacion": suma,
        "tolerancia_porcentual": tolerancia,
        "iteraciones": len(tabla),
        "tabla": tabla,
        "estado": "Tolerancia de error aproximado alcanzada." if tabla[-1]["error_aproximado_porcentual"] is not None and tabla[-1]["error_aproximado_porcentual"] < tolerancia else "No se alcanzó la tolerancia dentro del máximo de términos.",
    }
