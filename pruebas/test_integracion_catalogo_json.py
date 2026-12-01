"""Pruebas de integración del catálogo oficial con los algoritmos reales.

No abre Tkinter ni pulsa botones: verifica catálogo, adaptadores declarados y
ejecuta los algoritmos matemáticos con los payloads originales del JSON.
"""
from __future__ import annotations

import json
import unittest
from fractions import Fraction
from pathlib import Path

from catalogo_ejercicios import obtener_ejercicio, validar_catalogo
from integracion.adaptadores_cargador import SOLVER_TO_MODULE
from algoritmos.eliminacion_gaussiana import gauss_jordan
from algoritmos.matrices import (
    determinante, inversa_gauss_jordan, multiplicar_matrices,
    resolver_cramer, restar_matrices, trasponer_matriz,
)
from algoritmos.vectores import sumar_vectores, restar_vectores, multiplicar_escalar
from algoritmos.biseccion import metodo_biseccion
from algoritmos.newton_raphson import resolver_newton_raphson
from algoritmos.metodos_iterativos import resolver_iterativos
from integracion.parametricos import resolver_parametro_generado
from modulos.modulo_lu import resolver_con_lu_dada


ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "datos" / "catalogo_131_ejercicios_algebra_lineal.json").open(
    "r", encoding="utf-8"
) as _archivo:
    CATALOGO = json.load(_archivo)
EJERCICIOS = {item["id"]: item for item in CATALOGO["exercises"]}


class TestCatalogoCompleto(unittest.TestCase):
    def test_tiene_los_131_ids_unicos(self):
        estado = validar_catalogo()
        self.assertEqual(estado["total"], 131)
        self.assertTrue(estado["ids_completos"])

    def test_todos_los_solvers_tienen_adaptador(self):
        solvers = {item["solver"] for item in CATALOGO["exercises"]}
        self.assertEqual(solvers, set(SOLVER_TO_MODULE))
        self.assertEqual(len(solvers), 40)

    def test_todos_los_registros_tienen_payload_y_unidad(self):
        for item in CATALOGO["exercises"]:
            with self.subTest(ejercicio=item["id"]):
                self.assertIn(item["unit"], ("I", "II", "IV"))
                self.assertTrue(item["topic"])
                self.assertTrue(item["solver"])
                self.assertIsInstance(item["payload"], dict)
                self.assertTrue(item["payload"])

    def test_registros_visuales_completados(self):
        esperados = {12, 13, 56, 57, 64, 65}
        for numero in esperados:
            self.assertEqual(
                EJERCICIOS[numero]["transcription_status"],
                "transcribed_visual_confirmed",
            )

    def test_obtener_ejercicio_rechaza_fuera_de_rango(self):
        for valor in (0, 132, "abc", "1.5", None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    obtener_ejercicio(valor)


class TestDiezEjerciciosRepresentativos(unittest.TestCase):
    def test_01_sistema_por_gauss_jordan(self):
        payload = obtener_ejercicio(1)["payload"]
        aumentada = payload["augmented_matrix"]
        reducida, pivotes, inconsistente, pasos = gauss_jordan(
            aumentada, len(aumentada[0]) - 1
        )
        self.assertFalse(inconsistente)
        self.assertEqual(len(pivotes), 3)
        self.assertTrue(pasos)
        self.assertEqual(len(reducida), 3)

    def test_34_operaciones_vectoriales_en_dos_apartados(self):
        casos = obtener_ejercicio(34)["payload"]["cases"]
        self.assertEqual(len(casos), 2)
        for caso in casos:
            u, v = caso["u"], caso["v"]
            suma = sumar_vectores(u, v)
            diferencia = restar_vectores(u, multiplicar_escalar(v, 2))
            self.assertEqual(suma, [u[i] + v[i] for i in range(len(u))])
            self.assertEqual(diferencia, [u[i] - 2 * v[i] for i in range(len(u))])

    def test_68_operaciones_matriciales_solicitadas(self):
        payload = obtener_ejercicio(68)["payload"]
        A, B = payload["A"], payload["B"]
        primera = restar_matrices(trasponer_matriz(A), multiplicar_matrices(A, B))
        segunda = restar_matrices(multiplicar_matrices(A, B), trasponer_matriz(B))
        self.assertEqual((len(primera), len(primera[0])), (3, 3))
        self.assertEqual((len(segunda), len(segunda[0])), (3, 3))

    def test_79_inversa_por_gauss_jordan_y_verificacion(self):
        A = obtener_ejercicio(79)["payload"]["A"]
        inversa = inversa_gauss_jordan(A)["inversa"]
        identidad = multiplicar_matrices(A, inversa)
        esperada = [[Fraction(int(i == j)) for j in range(3)] for i in range(3)]
        self.assertEqual(identidad, esperada)

    def test_95_regla_de_cramer_y_verificacion(self):
        payload = obtener_ejercicio(95)["payload"]
        resultado = resolver_cramer(payload["A"], payload["b"])
        x = resultado["solucion"]
        for fila, termino in zip(payload["A"], payload["b"]):
            self.assertEqual(sum(Fraction(a) * v for a, v in zip(fila, x)), Fraction(termino))

    def test_100_lu_dadas_y_doble_sustitucion(self):
        payload = obtener_ejercicio(100)["payload"]
        resultado = resolver_con_lu_dada(
            payload["A"], payload["L"], payload["U"], payload["b"]
        )
        self.assertTrue(resultado["verificacion"]["es_correcta"])
        self.assertTrue(resultado["comprobacion_exitosa"])

    def test_109_biseccion_con_tolerancia_porcentual(self):
        payload = obtener_ejercicio(109)["payload"]
        resultado = metodo_biseccion(
            payload["function"], payload["a"], payload["b"],
            payload["tolerance_percent"], payload["max_iterations"],
            tolerancia_porcentual=True,
        )
        self.assertIsNotNone(resultado["raiz"])
        self.assertLess(abs(resultado["valor_funcion"]), 1e-2)
        self.assertTrue(resultado["tabla"])

    def test_118_newton_raphson_con_payload_original(self):
        payload = obtener_ejercicio(118)["payload"]
        resultado = resolver_newton_raphson(
            payload["function"], payload["initial_guess"],
            payload["tolerance_percent"], payload.get("max_iterations") or payload.get("fixed_iterations") or 100,
            payload.get("fixed_iterations"),
        )
        self.assertAlmostEqual(resultado["aproximacion"], 2.0945514815, places=6)
        self.assertLess(resultado["residuo"], payload["tolerance_percent"])
        self.assertTrue(resultado["historial"])

    def test_126_gauss_seidel_con_error_porcentual_por_variable(self):
        payload = obtener_ejercicio(126)["payload"]
        resultado = resolver_iterativos(
            payload["A"], payload["b"], payload["initial"],
            payload["tolerance_percent"], 500,
            metodo="gauss-seidel", tolerancia_porcentual=True,
        )
        self.assertTrue(resultado["convergio"], resultado["estado"])
        self.assertTrue(all(
            error <= payload["tolerance_percent"]
            for error in resultado["historial"][-1]["errores_por_variable"]
        ))

    def test_131_jacobi_con_error_porcentual_por_variable(self):
        payload = obtener_ejercicio(131)["payload"]
        resultado = resolver_iterativos(
            payload["A"], payload["b"], payload["initial"],
            payload["tolerance_percent"], 1000,
            metodo="jacobi", tolerancia_porcentual=True,
        )
        self.assertTrue(resultado["convergio"], resultado["estado"])
        self.assertTrue(all(
            error <= payload["tolerance_percent"]
            for error in resultado["historial"][-1]["errores_por_variable"]
        ))


class TestCasosConDatosEspeciales(unittest.TestCase):
    def test_43_parametro_simbolico(self):
        payload = obtener_ejercicio(43)["payload"]
        resultado = resolver_parametro_generado(
            payload["vectors"], payload["target"]
        )
        self.assertEqual(resultado["valor"], 5)

    def test_56_red_de_flujo_rectangular(self):
        payload = obtener_ejercicio(56)["payload"]
        self.assertTrue(payload["flow_directions_verified"])
        self.assertEqual((len(payload["A"]), len(payload["A"][0])), (5, 6))
        self.assertEqual(len(payload["b"]), 5)

    def test_57_mezcla_con_datos_nutricionales_transcritos(self):
        payload = obtener_ejercicio(57)["payload"]
        A, b = payload["A"], payload["b"]
        cantidades = payload["exact_portions"]
        calculado = [
            sum(Fraction(str(A[i][j])) * Fraction(str(cantidades[j])) for j in range(2))
            for i in range(4)
        ]
        self.assertEqual(calculado, [Fraction(305), Fraction(9), Fraction(48), Fraction(8)])
        self.assertNotEqual(calculado, [Fraction(x) for x in b])
        self.assertEqual(calculado[0] - Fraction(b[0]), 10)

    def test_64_y_65_conservan_fracciones_de_expresion(self):
        p64 = obtener_ejercicio(64)["payload"]
        p65 = obtener_ejercicio(65)["payload"]
        self.assertEqual(p64["expression_tree"]["left"]["right"]["scalar"], "5/3")
        self.assertEqual(p65["expression_tree"]["right"]["right"]["scalar"], "1/2")
        self.assertEqual(
            (len(p64["A"]), len(p64["A"][0]), len(p64["C"]), len(p64["C"][0])),
            (3, 2, 2, 3),
        )
        self.assertEqual(
            (len(p65["A"]), len(p65["A"][0]), len(p65["C"]), len(p65["C"][0])),
            (2, 3, 3, 2),
        )

    def test_113_biseccion_respeta_cinco_iteraciones_fijas(self):
        payload = obtener_ejercicio(113)["payload"]
        resultado = metodo_biseccion(
            payload["function"], payload["a"], payload["b"],
            payload["tolerance_percent"], payload["max_iterations"],
            tolerancia_porcentual=True,
            iteraciones_fijas=payload["fixed_iterations"],
        )
        self.assertEqual(resultado["iteraciones_realizadas"], 5)
        self.assertEqual(len(resultado["tabla"]), 5)

    def test_122_newton_respeta_tres_iteraciones_fijas(self):
        payload = obtener_ejercicio(122)["payload"]
        resultado = resolver_newton_raphson(
            payload["function"], payload["initial_guess"],
            payload["tolerance_percent"], payload["max_iterations"],
            payload["fixed_iterations"],
        )
        self.assertEqual(resultado["iteraciones"], 3)
        self.assertEqual(len(resultado["historial"]), 3)


if __name__ == "__main__":
    unittest.main()
