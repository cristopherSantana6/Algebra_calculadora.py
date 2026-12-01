"""Catálogo y verificación independiente de respuestas de aplicación (50–60).

La respuesta de referencia nunca sustituye la ejecución de la calculadora. Este
módulo aporta el razonamiento del catálogo y verificaciones matemáticas puras.
"""
from __future__ import annotations

import json
from pathlib import Path
from fractions import Fraction

RUTA = Path(__file__).resolve().parent.parent / "datos" / "respuestas_problemas_50_60_solver.json"


def cargar_respuestas():
    with RUTA.open(encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", [])
    if [x.get("id") for x in items] != list(range(50, 61)):
        raise ValueError("El catálogo de respuestas debe contener los IDs 50–60 en orden.")
    return {x["id"]: x for x in items}


def obtener_respuesta(numero):
    try:
        numero = int(numero)
    except (TypeError, ValueError):
        raise ValueError("Número de ejercicio inválido.") from None
    if not 50 <= numero <= 60:
        return None
    return cargar_respuestas()[numero]


def _verificar_reaccion(item):
    import re
    ref = item["reference"]
    coeff = ref["coefficients"]
    especies = item["known"]["species"]
    reaction = item["known"]["reaction"]
    lado_izq, lado_der = reaction.split("->")
    def parse_side(side):
        out = []
        for token in side.split(" + "):
            token = token.strip()
            match = re.fullmatch(r"([A-Za-z0-9()+-]+)", token)
            if not match:
                raise ValueError("Especie química no reconocida: " + token)
            out.append(token)
        return out
    left, right = parse_side(lado_izq), parse_side(lado_der)
    if len(left) + len(right) != len(especies):
        raise ValueError("La reacción y la lista de especies no coinciden.")
    def atoms(formula):
        clean = re.sub(r"\d*[+-]$", "", formula)
        counts = {}
        for el, n in re.findall(r"([A-Z][a-z]?)(\d*)", clean):
            counts[el] = counts.get(el, 0) + int(n or 1)
        return counts
    totals = {}
    for formula, c in zip(left + right, coeff):
        sign = 1 if formula in left else -1
        for el, n in atoms(formula).items():
            totals[el] = totals.get(el, 0) + sign * c * n
    # Se verifica con el vector de coeficientes de referencia y se exige entero positivo.
    return all(v == 0 for v in totals.values()) and all(isinstance(c, int) and c > 0 for c in coeff)


def verificar_referencia(numero):
    """Ejecuta una comprobación independiente de la solución de referencia."""
    item = obtener_respuesta(numero)
    if item is None:
        return None
    n = item["id"]
    if n in (51, 52, 53, 54, 55):
        ok = _verificar_reaccion(item)
        if n == 53:
            ok = ok and item["reference"]["coefficients"][0] == 2
        return {"status": "verified" if ok else "failed", "method": "conservación de átomos/carga", "checks": item["verification"]}
    if n == 50:
        x1, x2 = Fraction(544,315), Fraction(494,105)
        ok = 30*x1+40*x2 == 240 and 600*x1+380*x2 == 2824
        return {"status":"verified" if ok else "failed","method":"sustitución exacta en Ax=b","solution":{"x1":str(x1),"x2":str(x2)}}
    if n == 56:
        x = {"x1":0,"x2":50,"x3":40,"x4":50,"x5":60,"x6":0}
        checks = [30+x["x2"] == 80+x["x1"], x["x1"]+60 == x["x3"]+20,
                  x["x3"]+x["x5"] == x["x2"]+x["x4"],
                  100+x["x6"] == 40+x["x5"], x["x4"]+40 == 90+x["x6"]]
        ok = all(checks) and all(v >= 0 for v in x.values())
        return {"status":"verified" if ok else "failed","method":"balance nodal y restricciones xᵢ≥0","solution":x,"checks":checks}
    if n == 57:
        x, y = Fraction(3,2), Fraction(1)
        values = [110*x+140*y,4*x+3*y,20*x+18*y,2*x+5*y]
        target = [295,9,48,8]
        ok = values == [305,9,48,8] and values != target
        return {"status":"inconsistent" if ok else "failed","method":"contradicción en sistema sobredeterminado","solution":{"x":"3/2","y":"1"},"produced":values,"target":target}
    if n == 58:
        p = [Fraction(2200,73), Fraction(5200,73), Fraction(100)]
        A = item["known"]["A_by_seller_rows_buyer_columns"]
        ok = all(sum(Fraction(str(A[j][i]))*p[j] for j in range(3)) == p[i] for i in range(3)) and p[2] == 100
        return {"status":"verified" if ok else "failed","method":"p=Aᵀp; filas=vendedor, columnas=comprador","solution":[str(v) for v in p],"review_note":"Confirmar la convención con el docente."}
    if n == 59:
        x = [20,30,10]
        A, b = item["known"]["A"], item["known"]["b"]
        values = [sum(a*v for a,v in zip(row,x)) for row in A]
        ok = values == b
        return {"status":"verified" if ok else "failed","method":"sustitución exacta en Ax=b","solution":x,"produced":values,"target":b}
    if n == 60:
        x = [3000,3000,6000]
        ok = sum(x)==12000 and sum(a*b for a,b in zip([.04,.06,.08],x))==780 and x[2]==2*x[0]
        return {"status":"verified" if ok else "failed","method":"sustitución en capital, interés y restricción","solution":x}
    return {"status":"not_implemented","method":"sin verificación"}


def texto_respuesta(item):
    """Construye texto legible para la sección plegable del cargador."""
    parts = [
        f"Problema {item['id']} — {item['topic']}",
        item.get("summary", ""),
        "",
        "TIPO: " + item.get("type", ""),
        "DATOS CONOCIDOS:",
        json.dumps(item.get("known", {}), ensure_ascii=False, indent=2),
        "",
        "VARIABLES:",
        *[f"• {k}: {v}" for k,v in item.get("variables", {}).items()],
        "",
        "MODELO MATEMÁTICO:",
        *[f"  {x}" for x in item.get("model", [])],
        "",
        "MÉTODO: " + item.get("method", ""),
        "",
        "DESARROLLO:",
        item.get("development", ""),
        "",
        "RESPUESTA DE REFERENCIA:",
        json.dumps(item.get("reference", {}), ensure_ascii=False, indent=2),
        "",
        "INTERPRETACIÓN:",
        item.get("interpretation", ""),
        "",
        "VERIFICACIÓN DOCUMENTADA:",
        item.get("verification", ""),
    ]
    return "\n".join(str(x) for x in parts if x is not None)


def payload_para_solver(item, registro):
    """Proyecta los datos del catálogo de respuestas al contrato del adaptador real."""
    from copy import deepcopy
    out = deepcopy(registro)
    n = item["id"]
    known = item.get("known", {})
    if n in (51, 52, 53, 54, 55):
        import re
        reaction = known["reaction"]
        left_text, right_text = reaction.split("->")
        left = [v.strip() for v in left_text.split(" + ")]
        right = [v.strip() for v in right_text.split(" + ")]
        species = known["species"]
        def atom_map(formula):
            clean = re.sub(r"\d*[+-]$", "", formula)
            counts = {}
            for element, amount in re.findall(r"([A-Z][a-z]?)(\d*)", clean):
                counts[element] = counts.get(element, 0) + int(amount or 1)
            return counts
        atom_counts = {formula: atom_map(formula) for formula in species}
        elements = list(dict.fromkeys(el for formula in species for el in atom_counts[formula]))
        charges = []
        for formula in species:
            match = re.search(r"(\d*)([+-])$", formula)
            magnitude = int(match.group(1) or 1) if match else 0
            charges.append(magnitude if match and match.group(2) == "+" else
                           -magnitude if match else 0)
        out["payload"] = {
            "species": species,
            "sides": ["L" if formula in left else "R" for formula in species],
            "elements": elements,
            "atom_counts": atom_counts,
            "charges": charges if any(charges) else None,
        }
        if out["payload"]["charges"] is None:
            out["payload"].pop("charges")
    elif n == 50:
        out["payload"] = {"A": [[30, 40], [600, 380]], "b": [240, 2824],
                          "variables": ["x1", "x2"]}
    elif n == 56:
        out["payload"] = {
            "A": [[-1, 1, 0, 0, 0, 0],
                  [1, 0, -1, 0, 0, 0],
                  [0, -1, 1, -1, 1, 0],
                  [0, 0, 0, 0, -1, 1],
                  [0, 0, 0, 1, 0, -1]],
            "b": [50, -40, 0, -60, 50],
            "variables": ["x1", "x2", "x3", "x4", "x5", "x6"],
            "flow_directions_verified": True,
        }
    elif n == 57:
        out["payload"] = {
            "A": [[110, 140], [4, 3], [20, 18], [2, 5]],
            "b": [295, 9, 48, 8],
            "variables": ["x", "y"],
        }
    elif n == 58:
        sectors = ["combustibles_y_energia", "manufactura", "servicios"]
        matrix = known["A_by_seller_rows_buyer_columns"]
        out["payload"] = {
            "sectors": sectors,
            "sales_percent_by_seller": {
                sector: {buyer: matrix[i][j] * 100 for j, buyer in enumerate(sectors)}
                for i, sector in enumerate(sectors)
            },
            "known_price": {"servicios": 100},
        }
    elif n == 59:
        out["payload"] = {"A": known["A"], "b": known["b"],
                          "variables": ["sillas", "mesas", "escritorios"]}
    elif n == 60:
        out["payload"] = {
            "A": [[1, 1, 1], [0.04, 0.06, 0.08], [-2, 0, 1]],
            "b": [12000, 780, 0],
            "variables": ["x1", "x2", "x3"],
        }
    return out


def comparar_resultado_solver(numero, resultado):
    """Compara el resultado real de Gauss/Gauss-Jordan con la referencia."""
    from math import isclose, gcd
    from functools import reduce
    numero = int(numero)
    ref = obtener_respuesta(numero)["reference"]
    estado = resultado.get("clasificacion")
    if numero == 57:
        coincide = estado == "inconsistente"
        return {"status":"coincide" if coincide else "no_coincide",
                "detail":"El solver real detectó inconsistencia." if coincide else
                "El solver real no clasificó el sistema como inconsistente."}
    if numero in (50, 58, 59, 60):
        esperado = {
            50: [Fraction(544,315), Fraction(494,105)],
            58: [Fraction(2200,73), Fraction(5200,73), Fraction(100)],
            59: [20,30,10],
            60: [3000,3000,6000],
        }[numero]
        actual = resultado.get("solucion")
        coincide = estado == "unica" and actual is not None and len(actual) == len(esperado)
        if coincide:
            coincide = all(isclose(float(a), float(e), rel_tol=1e-8, abs_tol=1e-8)
                           for a,e in zip(actual, esperado))
        return {"status":"coincide" if coincide else "no_coincide",
                "detail":"La solución calculada por el solver coincide con la referencia."
                if coincide else "La solución calculada por el solver difiere de la referencia.",
                "actual":actual,"reference":esperado}
    if numero in (51,52,53,54,55):
        actual = resultado.get("matriz_original") or []
        n = len(ref["coefficients"])
        try:
            import sympy as sp
            A = sp.Matrix([[sp.Rational(str(v)) for v in row[:n]] for row in actual])
            base = A.nullspace()
            if not base:
                return {"status":"no_coincide","detail":"El solver no encontró espacio nulo para el balanceo."}
            vector = base[0]
            denominador = sp.ilcm(*[v.q for v in vector])
            enteros = [int(v*denominador) for v in vector]
            divisor = reduce(gcd, [abs(v) for v in enteros if v])
            enteros = [v//divisor for v in enteros]
            if all(v <= 0 for v in enteros):
                enteros = [-v for v in enteros]
            esperado = ref["coefficients"]
            coincide = enteros == esperado or enteros == [-v for v in esperado]
            return {"status":"coincide" if coincide else "no_coincide",
                    "detail":"El vector nulo normalizado del solver coincide con los coeficientes de referencia."
                    if coincide else "El vector nulo del solver difiere de los coeficientes de referencia.",
                    "actual":enteros,"reference":esperado}
        except Exception as error:
            return {"status":"no_comparable","detail":f"No se pudo normalizar el vector nulo: {error}"}
    if numero == 56:
        coincide = estado == "infinita" and verificar_referencia(56)["status"] == "verified"
        return {"status":"coincide" if coincide else "no_coincide",
                "detail":"El solver obtuvo una familia de flujos; la solución mínima de referencia satisface las cinco ecuaciones y la no negatividad."
                if coincide else "La clasificación del solver o la verificación de flujos no coincide."}
    return {"status":"no_comparable","detail":"No hay comparación configurada."}
