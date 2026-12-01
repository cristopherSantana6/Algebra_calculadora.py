import unittest

from catalogo_ejercicios import obtener_ejercicio, validar_catalogo


class TestCatalogoEjercicios(unittest.TestCase):
    def test_cobertura_numerica_131(self):
        estado = validar_catalogo()
        self.assertEqual(estado["total"], 131)
        self.assertTrue(estado["ids_completos"])
        self.assertTrue(estado["todos_clasificados"])

    def test_ejercicios_representativos_de_la_guia(self):
        esperado = {
            1: ("I", "gauss_jordan"),
            34: ("I", "vectores"),
            68: ("II", "matrices"),
            79: ("II", "inversa"),
            95: ("II", "cramer"),
            100: ("II", "lu"),
            109: ("IV", "biseccion"),
            118: ("IV", "newton"),
            126: ("IV", "iterativos"),
            131: ("IV", "iterativos"),
        }
        for numero, (unidad, modulo) in esperado.items():
            with self.subTest(ejercicio=numero):
                registro = obtener_ejercicio(numero)
                self.assertEqual(registro["unidad"], unidad)
                self.assertEqual(registro["metodo"], modulo)

    def test_parametros_de_newton_118(self):
        datos = obtener_ejercicio(118)["parametros"]
        self.assertEqual(datos["function"], "x**3 - 2*x - 5")
        self.assertEqual(datos["initial_guess"], 2)
        self.assertEqual(datos["tolerance_percent"], 0.01)

    def test_parametros_de_biseccion_109(self):
        datos = obtener_ejercicio(109)["parametros"]
        self.assertEqual(datos["function"], "x**3 - 2*x - 5")
        self.assertEqual(datos["tolerance_percent"], 0.01)
        self.assertEqual((datos["a"], datos["b"]), (2, 3))

    def test_rechaza_numeros_fuera_de_rango(self):
        for numero in (0, 132, "abc", None):
            with self.subTest(numero=numero):
                with self.assertRaises(ValueError):
                    obtener_ejercicio(numero)


if __name__ == "__main__":
    unittest.main()
