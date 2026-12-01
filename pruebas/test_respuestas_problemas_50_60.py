import unittest

from integracion.respuestas_problemas import (
    cargar_respuestas, obtener_respuesta, texto_respuesta, verificar_referencia,
)


class TestRespuestasAplicadas(unittest.TestCase):
    def test_catalogo_contiene_once_problemas_50_a_60(self):
        items = cargar_respuestas()
        self.assertEqual(list(items), list(range(50, 61)))

    def test_cada_problema_tiene_razonamiento_y_referencia(self):
        for numero in range(50, 61):
            item = obtener_respuesta(numero)
            self.assertTrue(item["topic"])
            self.assertTrue(item["type"])
            self.assertIn("Respuesta de referencia", texto_respuesta(item))
            self.assertIn("Método:", texto_respuesta(item))
            self.assertIn("Verificación independiente", texto_respuesta(item))

    def test_verificaciones_independientes(self):
        for numero in (50, 51, 52, 53, 54, 55, 56, 58, 59, 60):
            with self.subTest(ejercicio=numero):
                self.assertEqual(verificar_referencia(numero)["status"], "verified")
        self.assertEqual(verificar_referencia(57)["status"], "inconsistent")

    def test_balanceos_quimicos_conservan_atomos_y_carga(self):
        for numero in (51, 52, 53, 54, 55):
            with self.subTest(ejercicio=numero):
                self.assertEqual(verificar_referencia(numero)["status"], "verified")
        self.assertIn("charge", obtener_respuesta(53)["verification"])

    def test_casos_56_57_58_preservan_particularidades(self):
        self.assertIn("x2 >= 50", verificar_referencia(56)["constraints"])
        self.assertEqual(verificar_referencia(57)["status"], "inconsistent")
        self.assertIn("P^T p = p", obtener_respuesta(58)["equilibrium_convention"])
        self.assertIn("confirmar", obtener_respuesta(58)["interpretation"].lower())

    def test_fuera_de_rango(self):
        self.assertIsNone(obtener_respuesta(49))
        self.assertIsNone(obtener_respuesta(61))


if __name__ == "__main__":
    unittest.main()
