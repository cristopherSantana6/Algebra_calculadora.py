"""Catálogo de ejercicios del Examen Final III Corte.

La numeración y clasificación proceden de la guía oficial de 26 páginas.
Los registros sin parámetros estructurados se conservan como pendientes de
transcripción matemática; el cargador no debe inventar datos para ellos.
"""
from copy import deepcopy

_RANGOS = [
    (1, 11, "I", "Sistemas de ecuaciones y operaciones elementales por filas", "sistemas", "gauss_jordan"),
    (12, 27, "I", "Forma escalonada reducida, pivotes y soluciones paramétricas", "reduccion_filas", "gauss_jordan"),
    (28, 30, "I", "Forma matricial Ax=b", "forma_matricial", "matriz_vector"),
    (31, 33, "I", "Producto matriz-vector y combinaciones lineales", "matriz_vector", "matriz_vector"),
    (34, 34, "I", "Operaciones con vectores", "vectores", "vectores"),
    (35, 38, "I", "Ecuaciones vectoriales y sistemas equivalentes", "ecuaciones_vectoriales", "gauss_jordan"),
    (39, 43, "I", "Combinación lineal y espacio generado", "combinacion_lineal", "vectores"),
    (44, 49, "I", "Independencia lineal e intersección de planos", "independencia", "dependencia_lineal"),
    (50, 60, "I", "Problemas de aplicación", "aplicacion", "gauss_jordan"),
    (61, 68, "II", "Operaciones y propiedades matriciales", "operaciones_matrices", "matrices"),
    (69, 76, "II", "Determinantes", "determinantes", "determinantes"),
    (77, 89, "II", "Matriz inversa", "inversa", "inversa"),
    (90, 95, "II", "Regla de Cramer", "cramer", "cramer"),
    (96, 100, "II", "Factorización LU", "factorizacion_lu", "lu"),
    (101, 105, "IV", "Notación posicional y conversiones binarias/decimales", "notacion_posicional", "posicional"),
    (106, 106, "IV", "Aproximación diferencial", "diferenciales", "errores"),
    (107, 107, "IV", "Error verdadero y error relativo porcentual verdadero", "errores", "errores"),
    (108, 108, "IV", "Serie de Maclaurin", "serie_maclaurin", "errores"),
    (109, 116, "IV", "Método de Bisección", "raices", "biseccion"),
    (117, 125, "IV", "Método de Newton-Raphson", "raices", "newton"),
    (126, 131, "IV", "Métodos iterativos: Jacobi y Gauss-Seidel", "sistemas_iterativos", "iterativos"),
]

_CARGAS = {
    1: {"tipo":"sistema", "metodo":"gauss_jordan", "modulo_destino":"entrada", "parametros":{"A":[[1,2,1],[4,-2,-1],[2,-1,3]],"b":[-6,-4,19],"variables":["x1","x2","x3"]}},
    34: {"tipo":"operaciones_vectores", "metodo":"operaciones_vectoriales", "modulo_destino":"vectores", "parametros":{"apartados":{"a":{"u":[-1,2],"v":[-3,-1]},"b":{"u":[3,2],"v":[2,-1]}},"operaciones":["u+v","u-2v"]}},
    68: {"tipo":"operaciones_matriciales", "metodo":"traspuesta_y_producto", "modulo_destino":"matrices", "parametros":{"A":[[-1,0,2],[1,3,-2],[0,2,-3]],"B":[[-2,0,-3],[2,-2,-1],[3,1,0]],"operaciones":["A^T-AB","AB-B^T"]}},
    79: {"tipo":"inversa", "metodo":"gauss_jordan", "modulo_destino":"inversa", "parametros":{"A":[[2,1,1],[1,3,2],[1,0,0]],"metodo":"gauss_jordan"}},
    95: {"tipo":"sistema", "metodo":"cramer", "modulo_destino":"cramer", "parametros":{"A":[[-5,8,10],[1,-7,0],[10,10,6]],"b":[-8,-2,9],"variables":["x1","x2","x3"]}},
    100: {"tipo":"factorizacion_lu", "metodo":"sustitucion_lu", "modulo_destino":"lu", "parametros":{"A":[[2,1,1],[4,3,3],[8,7,9]],"L":[[1,0,0],[2,1,0],[4,3,1]],"U":[[2,1,1],[0,1,1],[0,0,2]],"b":[4,10,24]}},
    109: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**3 - 2*x - 5","a":2,"b":3,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    110: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**3 + x - 1","a":0,"b":1,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    111: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"exp(x) - 3*x","a":0,"b":1,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    112: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**4 - x - 10","a":1,"b":2,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    113: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**3 - 4*x - 1","a":2,"b":3,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":5}},
    114: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**3 - x - 2","a":1,"b":2,"tolerancia":1.5,"tolerancia_unidad":"porcentaje","max_iteraciones":6}},
    115: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**4 - 5*x**2 + 4","a":0.6,"b":1.2,"tolerancia":1.5,"tolerancia_unidad":"porcentaje","max_iteraciones":6}},
    116: {"tipo":"raices", "metodo":"biseccion", "modulo_destino":"biseccion", "parametros":{"funcion":"x**3 + 4*x**2 - 10","a":1,"b":2,"tolerancia":1.5,"tolerancia_unidad":"porcentaje","max_iteraciones":6}},
    117: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"x**3 - x - 2","x0":1.5,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    118: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"x**3 - 2*x - 5","x0":2.0,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    119: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"exp(-x) - x","x0":0,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    120: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"x**10 - 1","x0":1.1,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    121: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"x**5 - 4*x**4 + 5*x**3 - 6*x + 4","x0":-1.25,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    122: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"x**3 - 2*x - 5","x0":2,"tolerancia":0.01,"tolerancia_unidad":"porcentaje","max_iteraciones":3}},
    123: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"cos(x) - x","x0":0.5,"tolerancia":0.001,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    124: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"cos(x) - x","x0":1,"tolerancia":0.0001,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    125: {"tipo":"raices", "metodo":"newton_raphson", "modulo_destino":"newton", "parametros":{"funcion":"x**2 - 5","x0":2,"tolerancia":0.0001,"tolerancia_unidad":"porcentaje","max_iteraciones":100}},
    126: {"tipo":"sistema_iterativo", "metodo":"gauss_seidel", "modulo_destino":"iterativos", "parametros":{"A":[[10,2,-1],[-3,-6,2],[1,1,5]],"b":[27,-61.5,-21.5],"x0":[0,0,0],"tolerancia":5,"tolerancia_unidad":"porcentaje","metodo":"Gauss-Seidel","max_iteraciones":100}},
    127: {"tipo":"sistema_iterativo", "metodo":"jacobi", "modulo_destino":"iterativos", "parametros":{"A":[[10,2,-1],[-3,-6,2],[1,1,5]],"b":[27,-61.5,-21.5],"x0":[0,0,0],"tolerancia":5,"tolerancia_unidad":"porcentaje","metodo":"Jacobi","max_iteraciones":100}},
    128: {"tipo":"sistema_iterativo", "metodo":"gauss_seidel", "modulo_destino":"iterativos", "parametros":{"A":[[15,-3,-1],[-3,18,-6],[-4,-1,12]],"b":[3800,1200,2350],"x0":[0,0,0],"tolerancia":5,"tolerancia_unidad":"porcentaje","metodo":"Gauss-Seidel","max_iteraciones":100}},
    129: {"tipo":"sistema_iterativo", "metodo":"jacobi", "modulo_destino":"iterativos", "parametros":{"A":[[15,-3,-1],[-3,18,-6],[-4,-1,12]],"b":[3800,1200,2350],"x0":[0,0,0],"tolerancia":5,"tolerancia_unidad":"porcentaje","metodo":"Jacobi","max_iteraciones":100}},
    130: {"tipo":"sistema_iterativo", "metodo":"gauss_seidel", "modulo_destino":"iterativos", "parametros":{"A":[[4,-1,1],[4,-8,1],[-2,1,5]],"b":[7,-21,15],"x0":[0,0,0],"tolerancia":1,"tolerancia_unidad":"porcentaje","metodo":"Gauss-Seidel","max_iteraciones":100}},
    131: {"tipo":"sistema_iterativo", "metodo":"jacobi", "modulo_destino":"iterativos", "parametros":{"A":[[4,-1,1],[4,-8,1],[-2,1,5]],"b":[7,-21,15],"x0":[0,0,0],"tolerancia":1,"tolerancia_unidad":"porcentaje","metodo":"Jacobi","max_iteraciones":100}},
}

def obtener_ejercicio(numero):
    """Devuelve una copia del registro para impedir mutaciones del catálogo."""
    try:
        numero = int(numero)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("El número del ejercicio debe ser un entero.") from None
    if not 1 <= numero <= 131:
        raise ValueError("El número debe estar entre 1 y 131.")
    for inicio, fin, unidad, tema, tipo, metodo in _RANGOS:
        if inicio <= numero <= fin:
            registro = {
                "id": numero, "unidad": unidad, "tema": tema,
                "tipo": tipo, "metodo": metodo, "modulo_destino": metodo,
                "pagina_pdf": (3 if numero <= 7 else 4 if numero <= 11 else
                    5 if numero <= 15 else 6 if numero <= 21 else
                    7 if numero <= 27 else 8 if numero <= 33 else
                    9 if numero <= 38 else 10 if numero <= 46 else
                    11 if numero <= 49 else 11 if numero <= 50 else
                    12 if numero <= 55 else 13 if numero <= 58 else
                    14 if numero <= 60 else 15 if numero <= 65 else
                    16 if numero <= 68 else 17 if numero <= 76 else
                    18 if numero <= 80 else 19 if numero <= 89 else
                    20 if numero <= 95 else 21 if numero <= 100 else
                    22 if numero <= 106 else 23 if numero <= 113 else
                    24 if numero <= 119 else 25 if numero <= 127 else 26),
                "enunciado": None, "parametros": None,
                "configuracion": {}, "subejercicios": [],
                "estado_datos": "pendiente_de_transcripcion",
            }
            if numero in _CARGAS:
                registro.update(deepcopy(_CARGAS[numero]))
                registro["estado_datos"] = "parametros_transcritos"
                registro["modulo_destino"] = registro.get("modulo_destino", metodo)
                registro["parametros"] = registro.get("parametros", {})
            return registro
    raise ValueError("Ejercicio no encontrado.")

def validar_catalogo():
    """Valida cobertura numérica, metadatos y estado de transcripción."""
    ids = list(range(1, 132))
    registros = [obtener_ejercicio(i) for i in ids]
    return {
        "total": len(registros),
        "ids_completos": len({r["id"] for r in registros}) == 131,
        "todos_clasificados": all(r["unidad"] and r["tema"] and r["metodo"] for r in registros),
        "datos_transcritos": sum(r["estado_datos"] == "parametros_transcritos" for r in registros),
        "pendientes": [r["id"] for r in registros if r["estado_datos"] != "parametros_transcritos"],
    }
