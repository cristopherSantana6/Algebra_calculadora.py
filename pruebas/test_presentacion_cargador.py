"""Pruebas de presentación en español y recomendaciones del cargador (131 IDs)."""
import re
import unittest

from catalogo_ejercicios import obtener_ejercicio
from integracion.presentacion_cargador import (
    BOTONES_REALES,
    presentar_ejercicio,
    traducir_datos_es,
    validar_presentacion,
)
from integracion.respuestas_problemas import obtener_respuesta, texto_respuesta


IDENTIFICADORES_INTERNOS = (
    "investment_allocation",
    "total_invested",
    "annual_interest",
    "rates",
    "constraint",
    "resource_allocation",
    "chemical_balance",
    "investment_linear_system",
    "word_problem_linear_system",
    "gauss_jordan_parametric",
)


class TestPresentacionCargador(unittest.TestCase):
    def test_los_131_tienen_metodo_modulo_boton_y_justificacion(self):
        registros = [obtener_ejercicio(i) for i in range(1, 132)]
        informe = validar_presentacion(registros)
        self.assertEqual(informe["total"], 131)
        self.assertEqual(informe["sin_presentacion"], [])
        self.assertEqual(informe["botones_no_existentes"], [])
        self.assertTrue(informe["todos_presentables"])

    def test_cada_recomendacion_corresponde_a_un_boton_real(self):
        for numero in range(1, 132):
            with self.subTest(ejercicio=numero):
                p = presentar_ejercicio(obtener_ejercicio(numero))
                modulo = obtener_ejercicio(numero)["modulo_destino"]
                self.assertIn(p["boton"], BOTONES_REALES[modulo])
                for alternativa in p["alternativas"]:
                    self.assertIn(alternativa, BOTONES_REALES[modulo])

    def test_ejercicio_60_muestra_gauss_jordan_y_distribucion_de_inversiones(self):
        p = presentar_ejercicio(obtener_ejercicio(60))
        self.assertEqual(p["nombre"], "Distribución de inversiones")
        self.assertEqual(p["tipo"], "Distribución de inversiones")
        self.assertEqual(p["metodo"], "Sistema lineal y Gauss-Jordan")
        self.assertEqual(p["modulo"], "Entrada de Matriz")
        self.assertEqual(p["boton"], "Gauss-Jordan")
        self.assertIn("Gauss-Jordan", p["instruccion"])
        self.assertTrue(p["por_que"])

    def test_razonamiento_60_formatea_moneda_y_porcentajes(self):
        texto = texto_respuesta(obtener_respuesta(60))
        self.assertIn("$12,000", texto)
        self.assertIn("$780", texto)
        self.assertIn("4%", texto)
        self.assertIn("6%", texto)
        self.assertIn("8%", texto)

    def test_traduce_campos_del_json_de_inversiones(self):
        salida = traducir_datos_es({
            "type": "investment_allocation",
            "data": {
                "total_invested": 12000,
                "annual_interest": 780,
                "rates": [0.04, 0.06, 0.08],
                "constraint": "x3 = 2*x1",
            },
        })
        texto = repr(salida).lower()
        for clave in IDENTIFICADORES_INTERNOS:
            self.assertIsNone(re.search(r"\b" + re.escape(clave) + r"\b", texto))
        self.assertIn("Distribución de inversiones", repr(salida))
        self.assertIn("Total invertido", repr(salida))
        self.assertIn("Interés anual", repr(salida))
        self.assertIn("Tasas de interés", repr(salida))
        self.assertIn("Restricción", repr(salida))

    def test_los_razonamientos_50_a_60_no_exponen_identificadores_internos(self):
        for numero in range(50, 61):
            with self.subTest(ejercicio=numero):
                texto = texto_respuesta(obtener_respuesta(numero)).lower()
                for clave in IDENTIFICADORES_INTERNOS:
                    self.assertIsNone(re.search(r"\b" + re.escape(clave) + r"\b", texto))
                self.assertIn("método de resolución recomendado", texto)
                self.assertIn("botón:", texto)
                self.assertIn("módulo:", texto)
                self.assertIn("por qué se recomienda:", texto)

    def test_todos_los_metadatos_principales_estan_en_espanol(self):
        for numero in range(1, 132):
            with self.subTest(ejercicio=numero):
                p = presentar_ejercicio(obtener_ejercicio(numero))
                self.assertTrue(p["nombre"])
                self.assertTrue(p["tipo"])
                self.assertTrue(p["metodo"])
                self.assertTrue(p["modulo"])
                self.assertTrue(p["boton"])
                self.assertTrue(p["instruccion"])
                self.assertTrue(p["por_que"])
                self.assertNotRegex(
                    repr(p),
                    r"\b(?:investment_allocation|resource_allocation|chemical_balance)\b"
                )


if __name__ == "__main__":
    unittest.main()
