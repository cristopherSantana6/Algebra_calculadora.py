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
            self.assertTrue(item["model"])
            self.assertTrue(item["method"])
            self.assertTrue(item["development"])
            self.assertTrue(item["reference"])
            self.assertTrue(item["interpretation"])
            self.assertTrue(item["verification"])
            self.assertIn("RESPUESTA DE REFERENCIA", texto_respuesta(item))

    def test_verificaciones_independientes_no_quimicas(self):
        for numero in (50, 56, 57, 58, 59, 60):
            resultado = verificar_referencia(numero)
            self.assertIn(resultado["status"], ("verified", "inconsistent"), msg=str(numero))
        self.assertEqual(verificar_referencia(57)["status"], "inconsistent")

    def test_balanceos_quimicos(self):
        for numero in (51, 52, 53, 54, 55):
            resultado = verificar_referencia(numero)
            self.assertEqual(resultado["status"], "verified", msg=f"{numero}: {resultado}")

    def test_fuera_de_rango_no_se_presenta_como_respuesta(self):
        self.assertIsNone(obtener_respuesta(49))
        self.assertIsNone(obtener_respuesta(61))


if __name__ == "__main__":
    unittest.main()
