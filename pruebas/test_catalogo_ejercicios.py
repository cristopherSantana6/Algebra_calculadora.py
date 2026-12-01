"""Pruebas del catálogo oficial JSON de 131 ejercicios."""
import unittest

from catalogo_ejercicios import obtener_ejercicio, validar_catalogo
from integracion.adaptadores_cargador import SOLVER_TO_MODULE


class TestCatalogoEjercicios(unittest.TestCase):
    def test_cobertura_y_clasificacion_de_los_131(self):
        estado = validar_catalogo()
        self.assertEqual(estado["total"], 131)
        self.assertTrue(estado["ids_completos"])
        self.assertTrue(estado["todos_clasificados"])
        self.assertTrue(estado["todos_con_payload"])
        self.assertEqual(len(SOLVER_TO_MODULE), 40)

    def test_cada_id_tiene_solver_y_payload(self):
        for numero in range(1, 132):
            with self.subTest(ejercicio=numero):
                registro = obtener_ejercicio(numero)
                self.assertEqual(registro["id"], numero)
                self.assertIn(registro["solver"], SOLVER_TO_MODULE)
                self.assertTrue(registro["payload"])
                self.assertTrue(registro["source_page"])

    def test_ejercicios_representativos_de_la_guia(self):
        esperado = {
            1: ("I", "entrada"),
            34: ("I", "vectores"),
            68: ("II", "matrices"),
            79: ("II", "matrices"),
            95: ("II", "matrices"),
            100: ("II", "lu_solve"),
            109: ("IV", "bisection"),
            118: ("IV", "newton_raphson"),
            126: ("IV", "gauss_seidel"),
            131: ("IV", "jacobi"),
        }
        for numero, (unidad, modulo) in esperado.items():
            with self.subTest(ejercicio=numero):
                registro = obtener_ejercicio(numero)
                self.assertEqual(registro["unit"], unidad)
                self.assertEqual(registro["modulo_destino"], modulo)

    def test_conserva_fracciones_exactas(self):
        registro = obtener_ejercicio(32)
        self.assertEqual(registro["payload"]["A"][0][0], "1/2")
        self.assertEqual(registro["payload"]["A"][0][2], "1/3")

    def test_casos_visuales_tienen_datos_completos(self):
        for numero in (12, 13, 56, 57, 64, 65):
            with self.subTest(ejercicio=numero):
                registro = obtener_ejercicio(numero)
                self.assertEqual(registro["transcription_status"], "transcribed_visual_confirmed")
                self.assertTrue(registro["payload"])

    def test_rechaza_numeros_fuera_de_rango(self):
        for numero in (0, 132, "abc", "1.5", None):
            with self.subTest(numero=numero):
                with self.assertRaises(ValueError):
                    obtener_ejercicio(numero)


if __name__ == "__main__":
    unittest.main()
