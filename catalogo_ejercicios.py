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
    item["modulo_destino"] = item.get("solver")
    item["pagina_pdf"] = item.get("source_page")
    item["enunciado"] = item.get("statement")
    item["parametros"] = item.get("payload")
    item["estado_datos"] = item.get("transcription_status")
    item["configuracion"] = item.get("payload", {}).get("configuration", {})
    item["subejercicios"] = item.get("payload", {}).get("cases", [])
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
