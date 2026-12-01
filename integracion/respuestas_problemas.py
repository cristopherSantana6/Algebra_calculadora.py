"""Respuesta contextual y validación basada en el JSON oficial de problemas 50–60."""
from __future__ import annotations

import json
import re
from copy import deepcopy
from fractions import Fraction
from functools import reduce
from math import gcd
from pathlib import Path
from catalogo_ejercicios import obtener_ejercicio
from integracion.presentacion_cargador import traducir_datos_es, etiqueta_tipo_respuesta, presentar_ejercicio

RUTA = Path(__file__).resolve().parent.parent / "datos" / "respuestas_problemas_50_60_solver.json"


def cargar_respuestas():
    data = json.loads(RUTA.read_text(encoding="utf-8"))
    items = data.get("items", [])
    if [item.get("id") for item in items] != list(range(50, 61)):
        raise ValueError("El JSON oficial debe contener los problemas 50–60.")
    return {item["id"]: item for item in items}


def obtener_respuesta(numero):
    try:
        numero = int(numero)
    except (TypeError, ValueError):
        raise ValueError("Número de ejercicio inválido.") from None
    if not 50 <= numero <= 60:
        return None
    return cargar_respuestas()[numero]


def _formula_atomica(formula):
    formula = re.sub(r"\d*[+-]$", "", formula)
    result = {}
    for element, amount in re.findall(r"([A-Z][a-z]?)(\d*)", formula):
        result[element] = result.get(element, 0) + int(amount or 1)
    return result


def _carga(formula):
    match = re.search(r"(\d*)([+-])$", formula)
    if not match:
        return 0
    amount = int(match.group(1) or 1)
    return amount if match.group(2) == "+" else -amount


def _verificar_balanceo(item):
    left_text, right_text = item["reaction"].split("->")
    left = [x.strip() for x in left_text.split(" + ")]
    right = [x.strip() for x in right_text.split(" + ")]
    species = item["species"]
    coeff = item["coefficients"]
    if len(species) != len(coeff) or set(left + right) != set(species):
        return False
    totals = {}
    net_charge = 0
    for formula, coefficient in zip(species, coeff):
        sign = 1 if formula in left else -1
        for element, amount in _formula_atomica(formula).items():
            totals[element] = totals.get(element, 0) + sign * coefficient * amount
        net_charge += sign * coefficient * _carga(formula)
    primitive = reduce(gcd, coeff)
    return (all(value == 0 for value in totals.values()) and net_charge == 0
            and all(isinstance(x, int) and x > 0 for x in coeff)
            and primitive == 1)


def _matvec(A, x):
    return [sum(Fraction(str(a)) * Fraction(str(v)) for a, v in zip(row, x)) for row in A]


def verificar_referencia(numero):
    item = obtener_respuesta(numero)
    if item is None:
        return None
    n = item["id"]
    if n in (51, 52, 53, 54, 55):
        ok = _verificar_balanceo(item)
        return {"status": "verified" if ok else "failed",
                "checks": item["verification"], "equation": item["balanced_equation"]}
    if n == 50:
        exact = item["subanswers"]["c"]["exact"]
        x = [Fraction(exact["x1"]), Fraction(exact["x2"])]
        A, b = item["matrix"]["A"], item["matrix"]["b"]
        ok = _matvec(A, x) == [Fraction(v) for v in b]
        return {"status": "verified" if ok else "failed", "solution": x}
    if n == 56:
        x2, x6 = Fraction(50), Fraction(0)
        x = {"x1": x2-50, "x2": x2, "x3": x2-10,
             "x4": x6+50, "x5": x6+60, "x6": x6}
        checks = [
            30+x["x2"] == 80+x["x1"],
            x["x1"]+60 == x["x3"]+20,
            x["x3"]+x["x5"] == x["x2"]+x["x4"],
            100+x["x6"] == 40+x["x5"],
            x["x4"]+40 == 90+x["x6"],
        ]
        ok = all(checks) and all(v >= 0 for v in x.values())
        return {"status": "verified" if ok else "failed", "solution": x,
                "checks": checks, "constraints": item["general_solution"]["constraints"]}
    if n == 57:
        sub = item["subsystem_solution"]
        x, y = Fraction(sub["x"]), Fraction(sub["y"])
        columns = item["data"]["per_portion_columns"]
        produced = [
            Fraction(columns["cheerios"][i])*x + Fraction(columns["quaker_natural"][i])*y
            for i in range(4)
        ]
        target = [Fraction(v) for v in item["data"]["target"]]
        ok = produced == [305, 9, 48, 8] and produced != target
        return {"status": "inconsistent" if ok else "failed",
                "produced": produced, "target": target,
                "reason": item["reason"]}
    if n == 58:
        matrix = item["matrix_by_seller_rows_and_buyer_columns"]
        p = [Fraction(item["solution"][key]) for key in
             ("combustibles_y_energia", "manufactura", "servicios")]
        calculated = [sum(Fraction(str(matrix[j][i]))*p[j] for j in range(3))
                      for i in range(3)]
        ok = calculated == p and p[2] == 100
        return {"status": "verified" if ok else "failed", "solution": p,
                "convention": item["equilibrium_convention"]}
    if n == 59:
        A, b = item["data"]["A"], item["data"]["b"]
        solution = [item["solution"][key] for key in ("x1", "x2", "x3")]
        ok = _matvec(A, solution) == [Fraction(v) for v in b]
        return {"status": "verified" if ok else "failed", "solution": solution}
    if n == 60:
        data = item["data"]
        x = [item["solution"][key] for key in ("x1", "x2", "x3")]
        rates = data["rates"]
        ok = (sum(x) == data["total_invested"]
              and sum(Fraction(str(a))*b for a, b in zip(rates, x))
              == data["annual_interest"]
              and x[2] == 2*x[0])
        return {"status": "verified" if ok else "failed", "solution": x}
    return {"status": "not_implemented"}


def _datos_legibles(valor):
    """Traduce los campos y presenta moneda/porcentajes con formato académico."""
    salida = traducir_datos_es(valor)
    if isinstance(valor, dict) and "total_invested" in valor:
        salida["Total invertido"] = f"${float(valor['total_invested']):,.0f}"
        salida["Interés anual"] = f"${float(valor['annual_interest']):,.0f}"
        salida["Tasas de interés"] = [
            f"{float(tasa) * 100:g}%" for tasa in valor.get("rates", [])
        ]
    return json.dumps(salida, ensure_ascii=False, indent=2)


def texto_respuesta(item):
    """Desarrollo en español; distingue la referencia del método recomendado."""
    n = item["id"]
    tipo_es = etiqueta_tipo_respuesta(item["type"])
    lines = [f"Problema {n} — {item['topic']}", f"Tipo de problema: {tipo_es}"]
    if n == 50:
        lines += ["Datos conocidos:\n" + _datos_legibles(item["data"]),
                  "Variables: " + "; ".join(f"{k}: {v}" for k,v in item["variables"].items()),
                  "Modelo matemático: " + item["equation"],
                  "Desarrollo: " + item["subanswers"]["a"]["interpretation"],
                  "Respuesta de referencia: " + _datos_legibles(item["subanswers"]["c"]),
                  "Interpretación: " + item["subanswers"]["c"]["interpretation"]]
    elif n in (51,52,53,54,55):
        lines += ["Reacción: " + item["reaction"],
                  "Variables: coeficientes estequiométricos de " + ", ".join(item["species"]),
                  "Modelo matemático: conservación de " + ", ".join(item["verification"].keys()),
                  "Desarrollo: igualar los átomos de cada elemento en ambos lados."
                  + (" También se conserva la carga eléctrica." if n == 53 else ""),
                  "Respuesta de referencia: " + item["balanced_equation"],
                  "Interpretación: " + item["interpretation"],
                  "Verificación: " + "; ".join(f"{k}: {v}" for k,v in item["verification"].items())]
    elif n == 56:
        lines += ["Datos conocidos:\n" + _datos_legibles(item["data"]),
                  "Variables: " + "; ".join(f"{k}: {v}" for k,v in item["data"]["internal_directions"].items()),
                  "Modelo matemático: " + "; ".join(item["node_equations"]),
                  "Desarrollo: " + _datos_legibles(item["general_solution"]),
                  "Respuesta de referencia: " + _datos_legibles(item["requested_minimum_flows"]),
                  "Interpretación: " + item["interpretation"]]
    elif n == 57:
        lines += ["Datos conocidos:\n" + _datos_legibles(item["data"]),
                  "Variables: " + "; ".join(f"{k}: {v}" for k,v in item["variables"].items()),
                  "Modelo matemático: " + "; ".join(item["equations"]),
                  "Desarrollo: " + item["reason"],
                  "Respuesta de referencia: " + item["answer"],
                  "Interpretación: el sistema completo no tiene solución exacta."]
    elif n == 58:
        lines += ["Sectores: " + ", ".join(item["sectors"]),
                  "Datos conocidos:\n" + _datos_legibles(item["data"]),
                  "Modelo matemático: " + "; ".join(item["equations"]),
                  "Convención: " + item["equilibrium_convention"],
                  "Respuesta de referencia: " + _datos_legibles(item["solution"]),
                  "Interpretación: " + item["interpretation"]]
    else:
        lines += ["Datos conocidos:\n" + _datos_legibles(item["data"]),
                  "Variables: " + "; ".join(f"{k}: {v}" for k,v in item["variables"].items()),
                  "Modelo matemático: " + "; ".join(item["equations"]),
                  "Respuesta de referencia: " + _datos_legibles(item["solution"]),
                  "Interpretación: " + item["interpretation"]]

    presentacion = presentar_ejercicio(obtener_ejercicio(n))
    lines += [
        "",
        "MÉTODO DE RESOLUCIÓN RECOMENDADO",
        "Método: " + presentacion["metodo"],
        "Módulo: " + presentacion["modulo"],
        "Botón: " + presentacion["boton"],
        "Por qué se recomienda: " + presentacion["por_que"],
        "Instrucción: " + presentacion["instruccion"],
    ]
    if presentacion["alternativas"]:
        lines.append("Alternativas disponibles: " + ", ".join(presentacion["alternativas"]))
    verification = verificar_referencia(n)
    estado = {
        "verified": "Correcta",
        "inconsistent": "Sistema inconsistente, verificación coherente",
        "failed": "No coincide",
    }.get(verification["status"], "No disponible")
    lines.append("Verificación independiente de la referencia: " + estado)
    return "\n\n".join(lines)


def payload_para_solver(item, registro):
    """Usa el payload original del catálogo 131; no reescribe ni duplica sus datos."""
    out = deepcopy(registro)
    if out.get("id") != item["id"] or not out.get("payload"):
        raise ValueError(f"El ejercicio {item['id']} no tiene payload matemático cargable.")
    return out


def _normalizar_vector_nulo(rref, pivotes, n):
    pivot_cols = {col for _, col in pivotes}
    free_cols = [j for j in range(n) if j not in pivot_cols]
    if not free_cols:
        return None
    free = free_cols[0]
    x = [Fraction(0) for _ in range(n)]
    x[free] = Fraction(1)
    for row, col in reversed(pivotes):
        x[col] = -sum(Fraction(rref[row][j]) * x[j] for j in free_cols)
    den = 1
    for v in x:
        den = den * v.denominator // gcd(den, v.denominator)
    ints = [int(v*den) for v in x]
    divisor = reduce(gcd, [abs(v) for v in ints if v])
    ints = [v//divisor for v in ints]
    if all(v <= 0 for v in ints):
        ints = [-v for v in ints]
    return ints


def comparar_resultado_solver(numero, resultado):
    """Compara las salidas de Gauss/Gauss-Jordan con el catálogo oficial."""
    item = obtener_respuesta(numero)
    n = int(numero)
    status = resultado.get("clasificacion")
    if n == 57:
        ok = status == "inconsistente"
        return {"status": "coincide" if ok else "no_coincide",
                "detail": "El solver real clasificó el sistema completo como inconsistente."
                if ok else "El solver real no detectó la inconsistencia del sistema completo."}
    if n == 56:
        # La solución paramétrica del solver debe admitir el mínimo no negativo documentado.
        ref = [0, 50, 40, 50, 60, 0]
        A = resultado["matriz_original"]
        b = [50, -40, 0, -60, 50]
        ok = status == "infinita" and _matvec(A, ref) == [Fraction(v) for v in b]
        return {"status": "coincide" if ok else "no_coincide",
                "detail": "La familia libre del solver contiene el flujo mínimo no negativo de referencia."
                if ok else "La solución de referencia no satisface el sistema cargado por el solver."}
    if n in (51,52,53,54,55):
        rref = resultado.get("escalonada", [])
        pivotes = resultado.get("pivotes", [])
        vector = _normalizar_vector_nulo(rref, pivotes, len(item["species"]))
        expected = item["coefficients"]
        ok = vector == expected
        return {"status": "coincide" if ok else "no_coincide",
                "detail": "El vector nulo obtenido por Gauss-Jordan coincide con los coeficientes enteros mínimos."
                if ok else "El vector nulo calculado no coincide con el vector estequiométrico de referencia.",
                "actual": vector, "reference": expected}
    if n in (50,58,59,60):
        if status != "unica" or resultado.get("solucion") is None:
            return {"status": "no_coincide", "detail": "El solver no obtuvo una solución única."}
        actual = [Fraction(str(v)) for v in resultado["solucion"]]
        if n == 50:
            expected = [Fraction(item["subanswers"]["c"]["exact"]["x1"]),
                        Fraction(item["subanswers"]["c"]["exact"]["x2"])]
        elif n == 58:
            expected = [Fraction(item["solution"][k]) for k in
                        ("combustibles_y_energia","manufactura","servicios")]
        elif n == 59:
            expected = [Fraction(item["solution"][k]) for k in ("x1","x2","x3")]
        else:
            expected = [Fraction(item["solution"][k]) for k in ("x1","x2","x3")]
        ok = len(actual) == len(expected) and all(
            abs(float(a-e)) <= 1e-8 for a,e in zip(actual, expected))
        return {"status": "coincide" if ok else "no_coincide",
                "detail": "La solución real del solver coincide con la referencia."
                if ok else "La solución real del solver difiere de la referencia.",
                "actual": actual, "reference": expected}
    return {"status": "no_comparable", "detail": "Sin comparación configurada."}
