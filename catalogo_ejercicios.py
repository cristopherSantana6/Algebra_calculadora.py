"""Acceso al catálogo JSON oficial de los 131 ejercicios.

Los payloads originales se devuelven sin convertir sus números: las fracciones
como "1/2" se conservan como cadenas hasta que el adaptador correspondiente
las introduce en las casillas reales de la calculadora.
"""
from __future__ import annotations

import json
from copy import deepcopy
from functools import lru_cache
from pathlib import Path

MODULOS_DESTINO = {
    "gauss_jordan": "Entrada de Matriz / Gauss-Jordan",
    "gauss_jordan_parametric": "Entrada de Matriz / Gauss-Jordan",
    "linear_system": "Entrada de Matriz",
    "matrix_equation": "Entrada de Matriz",
    "word_problem_linear_system": "Entrada de Matriz",
    "chemical_balance": "Entrada de Matriz",
    "network_flow": "Entrada de Matriz",
    "mixture_linear_system": "Entrada de Matriz",
    "economic_input_output": "Entrada de Matriz",
    "resource_allocation": "Entrada de Matriz",
    "investment_linear_system": "Entrada de Matriz",
    "linear_combination": "Entrada de Matriz",
    "parameter_linear_combination": "Entrada de Matriz / combinación lineal",
    "vector_equation": "Entrada de Matriz",
    "rref": "Operaciones Matriciales / RREF",
    "rref_classification": "Operaciones Matriciales / clasificación",
    "determinant": "Operaciones Matriciales / determinantes",
    "determinant_independence": "Operaciones Matriciales / determinantes",
    "det_product": "Operaciones Matriciales / determinantes",
    "inverse": "Operaciones Matriciales / inversa",
    "invertibility": "Operaciones Matriciales / invertibilidad",
    "inverse_adjugate": "Operaciones Matriciales / inversa por adjunta",
    "inverse_gauss_jordan": "Operaciones Matriciales / inversa por Gauss-Jordan",
    "cramer": "Operaciones Matriciales / Cramer",
    "matrix_expression": "Operaciones Matriciales",
    "matrix_property": "Operaciones Matriciales / propiedades",
    "matrix_distributive": "Matriz por Vector",
    "matrix_vector": "Matriz por Vector",
    "vector_operations": "Operaciones de Vectores",
    "vector_independence": "Operaciones de Vectores / independencia",
    "polynomial_independence": "Operaciones de Vectores / independencia",
    "lu_solve": "Factorización LU",
    "positional_notation": "Métodos Numéricos / Notación Posicional",
    "differential_error": "Métodos Numéricos / Errores Numéricos",
    "true_error": "Métodos Numéricos / Errores Numéricos",
    "maclaurin_exp": "Métodos Numéricos / Errores Numéricos",
    "bisection": "Métodos Numéricos / Bisección",
    "newton_raphson": "Métodos Numéricos / Newton-Raphson",
    "jacobi": "Métodos Numéricos / Jacobi",
    "gauss_seidel": "Métodos Numéricos / Gauss-Seidel",
}

RUTA_CATALOGO = (
    Path(__file__).resolve().parent
    / "datos"
    / "catalogo_131_ejercicios_algebra_lineal.json"
)

@lru_cache(maxsize=1)
def cargar_catalogo():
    """Lee el JSON una sola vez por proceso y valida su estructura principal."""
    if not RUTA_CATALOGO.is_file():
        raise FileNotFoundError(
            f"No se encontró el catálogo oficial: {RUTA_CATALOGO}"
        )
    with RUTA_CATALOGO.open("r", encoding="utf-8") as archivo:
        documento = json.load(archivo)
    ejercicios = documento.get("exercises")
    if not isinstance(ejercicios, list) or len(ejercicios) != 131:
        raise ValueError("El catálogo debe contener exactamente 131 ejercicios.")
    ids = [item.get("id") for item in ejercicios]
    if sorted(ids) != list(range(1, 132)):
        raise ValueError("El catálogo debe contener una sola vez cada ID del 1 al 131.")
    return documento

def _adaptar_compatibilidad(registro):
    """Añade alias de lectura usados por la ventana, sin alterar el payload JSON."""
    item = deepcopy(registro)
    item["unidad"] = item.get("unit")
    item["tema"] = item.get("topic")
    item["metodo"] = item.get("solver")
    item["modulo_destino"] = MODULOS_DESTINO.get(item.get("solver"), "Módulo pendiente")
    item["pagina_pdf"] = item.get("source_page")
    item["enunciado"] = item.get("statement")
    item["parametros"] = item.get("payload")
    item["estado_datos"] = item.get("transcription_status")
    item["configuracion"] = item.get("payload", {}).get("configuration", {})
    payload = item.get("payload", {})
    apartados = payload.get("cases")
    if apartados is None and isinstance(payload.get("matrices"), dict):
        apartados = list(payload["matrices"])
    if apartados is None:
        apartados = payload.get("pairs")
    if apartados is None:
        apartados = payload.get("measurements")
    if apartados is None and payload.get("expressions"):
        apartados = payload["expressions"]
    if apartados is None:
        apartados = [key for key in ("binary", "decimal", "decimal_b") if key in payload]
    if apartados is None and isinstance(payload.get("subparts"), dict):
        apartados = list(payload["subparts"])
    item["subejercicios"] = deepcopy(apartados or [])
    return item

@lru_cache(maxsize=131)
def _obtener_cache(numero):
    documento = cargar_catalogo()
    for registro in documento["exercises"]:
        if registro["id"] == numero:
            return _adaptar_compatibilidad(registro)
    raise ValueError(f"El ejercicio {numero} no existe en el catálogo.")

def obtener_ejercicio(numero):
    """Obtiene por ID y devuelve una copia aislada del registro JSON."""
    if isinstance(numero, bool):
        raise ValueError("El número del ejercicio debe ser un entero.")
    try:
        convertido = int(str(numero).strip())
    except (TypeError, ValueError, OverflowError):
        raise ValueError("El número del ejercicio debe ser un entero.") from None
    if str(convertido) != str(numero).strip() or not 1 <= convertido <= 131:
        raise ValueError("El número del ejercicio debe estar entre 1 y 131.")
    return deepcopy(_obtener_cache(convertido))

def validar_catalogo():
    """Devuelve un informe reproducible de integridad y de payloads."""
    documento = cargar_catalogo()
    registros = documento["exercises"]
    faltan = []
    sin_solver = []
    sin_payload = []
    estados_no_finales = []
    for item in registros:
        numero = item["id"]
        if not item.get("solver"):
            sin_solver.append(numero)
        payload = item.get("payload")
        if not isinstance(payload, dict) or not payload:
            sin_payload.append(numero)
        if item.get("transcription_status") not in (
            "transcribed_from_guide", "transcribed_visual_confirmed"
        ):
            estados_no_finales.append(numero)
        if item.get("transcription_status") in (
            "transcribed_from_guide", "transcribed_visual_confirmed"
        ) and not payload:
            faltan.append(numero)
    return {
        "total": len(registros),
        "ids_completos": sorted(item["id"] for item in registros) == list(range(1,132)),
        "todos_clasificados": not sin_solver,
        "todos_con_payload": not sin_payload,
        "estados_no_finales": estados_no_finales,
        "sin_solver": sin_solver,
        "sin_payload": sin_payload,
        "faltantes": faltan,
        "solvers": sorted({item["solver"] for item in registros}),
        "visual_review_completed": documento.get("completion_policy", {}).get(
            "visual_review_completed", []
        ),
    }

def listar_ejercicios():
    """Lista los 131 registros sin modificar el contenido del JSON."""
    return deepcopy(cargar_catalogo()["exercises"])
