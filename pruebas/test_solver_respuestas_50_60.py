"""Ejecuta Gauss-Jordan real sobre los payloads 50–60 y compara sus salidas."""
import unittest

from catalogo_ejercicios import obtener_ejercicio
from integracion.respuestas_problemas import (
    obtener_respuesta, payload_para_solver, verificar_referencia,
    comparar_resultado_solver,
)
from integracion.adaptadores_cargador import _planificar_sistema
from algoritmos.eliminacion_gaussiana import (
    gauss_jordan, obtener_clasificacion, resolver_solucion_unica,
)


class TestSolverRealProblemas50a60(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.salidas = {}

    def calcular_con_gauss_jordan(self, numero):
        registro = obtener_ejercicio(numero)
        item = obtener_respuesta(numero)
        registro = payload_para_solver(item, registro)
        A, b, variables = _planificar_sistema(registro["solver"], registro["payload"])
        aumentada = [list(row) + [b[i]] for i, row in enumerate(A)]
        reducida, pivotes, inconsistente, pasos = gauss_jordan(aumentada, len(A[0]))
        clasificacion, libres = obtener_clasificacion(
            reducida, len(A[0]), pivotes, inconsistente
        )
        solucion = None
        if clasificacion == "unica":
            solucion = resolver_solucion_unica(reducida, len(A[0]), pivotes)
        salida = {
            "matriz_original": aumentada,
            "escalonada": reducida,
            "pivotes": pivotes,
            "inconsistente": inconsistente,
            "clasificacion": clasificacion,
            "variables_libres": libres,
            "solucion": solucion,
            "pasos": pasos,
            "metodo": "Gauss-Jordan",
        }
        self.salidas[numero] = salida
        return item, salida

    def test_11_ejercicios_cargan_payload_y_respuesta_oficial(self):
        for numero in range(50, 61):
            with self.subTest(ejercicio=numero):
                item = obtener_respuesta(numero)
                registro = payload_para_solver(item, obtener_ejercicio(numero))
                self.assertEqual(registro["id"], numero)
                self.assertTrue(registro["payload"])
                self.assertTrue(item["topic"])
                self.assertEqual(verificar_referencia(numero)["status"],
                                 "inconsistent" if numero == 57 else "verified")

    def test_solver_real_y_comparacion_para_los_11(self):
        esperadas = {
            50: ("unica", "coincide"),
            51: ("infinita", "coincide"),
            52: ("infinita", "coincide"),
            53: ("infinita", "coincide"),
            54: ("infinita", "coincide"),
            55: ("infinita", "coincide"),
            56: ("infinita", "coincide"),
            57: ("inconsistente", "coincide"),
            58: ("unica", "coincide"),
            59: ("unica", "coincide"),
            60: ("unica", "coincide"),
        }
        for numero, (clasificacion, comparacion) in esperadas.items():
            with self.subTest(ejercicio=numero):
                item, salida = self.calcular_con_gauss_jordan(numero)
                self.assertEqual(salida["clasificacion"], clasificacion)
                resultado_comparado = comparar_resultado_solver(numero, salida)
                self.assertEqual(resultado_comparado["status"], comparacion,
                                 msg=str(resultado_comparado))
                self.assertTrue(salida["pasos"])

    def test_comprobacion_especial_56_57_58(self):
        for numero in (56, 57, 58):
            with self.subTest(ejercicio=numero):
                item, salida = self.calcular_con_gauss_jordan(numero)
                comparacion = comparar_resultado_solver(numero, salida)
                self.assertEqual(comparacion["status"], "coincide")
                if numero == 56:
                    self.assertEqual(salida["clasificacion"], "infinita")
                    self.assertEqual(verificar_referencia(56)["solution"]["x1"], 0)
                elif numero == 57:
                    self.assertEqual(salida["clasificacion"], "inconsistente")
                    self.assertIn("305", item["reason"])
                else:
                    self.assertIn("P^T p = p", item["equilibrium_convention"])
                    self.assertIn("confirmar", item["interpretation"].lower())


if __name__ == "__main__":
    unittest.main()
