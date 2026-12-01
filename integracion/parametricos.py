"""Resolución simbólica del parámetro del ejercicio 43.

No sustituye el solucionador general: determina la condición de compatibilidad
de la combinación lineal mediante el espacio nulo izquierdo de la matriz.
"""
import sympy as sp


def resolver_parametro_generado(vectores, objetivo):
    """Obtiene el parámetro que hace que objetivo pertenezca al span de vectores."""
    if not vectores or not objetivo:
        raise ValueError("Se necesitan vectores y un vector objetivo.")
    dimension = len(objetivo)
    if any(len(v) != dimension for v in vectores):
        raise ValueError("Los vectores y el objetivo deben tener igual dimensión.")
    A = sp.Matrix.hstack(*(sp.Matrix(v) for v in vectores))
    h = sp.Symbol("h", real=True)
    b = sp.Matrix([
        h if str(valor).strip().lower() == "h" else sp.Rational(str(valor))
        for valor in objetivo
    ])
    condiciones = []
    for relacion in A.T.nullspace():
        ecuacion = sp.simplify((relacion.T * b)[0])
        if ecuacion != 0:
            condiciones.append(ecuacion)
    if not condiciones:
        raise ValueError("No se obtuvo una condición simbólica para el parámetro.")
    soluciones = sp.solve(condiciones, h)
    if not soluciones:
        raise ValueError("No existe un valor del parámetro que haga compatible la combinación.")
    if len(soluciones) != 1:
        raise ValueError("El ejercicio produce más de un valor posible para el parámetro.")
    # SymPy devuelve un diccionario cuando se resuelve una lista de
    # ecuaciones: {h: valor}. En otras versiones/llamadas puede devolver
    # una lista de soluciones; admitir ambas formas explícitamente.
    if isinstance(soluciones, dict):
        if h not in soluciones:
            raise ValueError("No se pudo determinar el valor del parámetro h.")
        valor_h = sp.simplify(soluciones[h])
    else:
        valor_h = sp.simplify(soluciones[0])
    b_final = b.subs(h, valor_h)
    coeficientes = sp.linsolve((A, b_final))
    if coeficientes is sp.EmptySet or not coeficientes:
        raise ValueError("La combinación no resultó compatible después de sustituir el parámetro.")
    solucion = next(iter(coeficientes))
    return {
        "parametro": "h",
        "valor": valor_h,
        "matriz_columnas": A,
        "objetivo_original": b,
        "objetivo_compatible": b_final,
        "coeficientes": solucion,
        "relaciones": condiciones,
        "pivotes_y_libres": "Los coeficientes se expresan con parámetros libres cuando el sistema no tiene solución única.",
    }
