"""Pruebas de integración real de la ventana oculta y los 131 formularios.

Se ejecuta en Xvfb para crear la aplicación Tkinter sin mostrar una ventana
en el escritorio del usuario. Cada ID se prepara, pero nunca se pulsa Calcular.
"""
from __future__ import annotations

import copy
import tkinter as tk
import unittest

from catalogo_ejercicios import obtener_ejercicio
from interfaces.cargador_ejercicios import CargadorEjercicios
from interfaces.ventana_principal import CalculadoraAlgebraLineal


class TestCargaEnFormularioReal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tk.Tk()
        cls.root.withdraw()
        cls.app = CalculadoraAlgebraLineal(cls.root)
        cls.root.update_idletasks()

    @classmethod
    def tearDownClass(cls):
        try:
            cls.root.destroy()
        except tk.TclError:
            pass

    def test_131_ids_preparan_su_formulario_real(self):
        errores = []
        cargador = CargadorEjercicios
        for numero in range(1, 132):
            registro = obtener_ejercicio(numero)
            opciones = cargador._obtener_opciones_apartado(registro)
            if opciones:
                registro["_selected_part"] = opciones[0]
            try:
                resultado = self.app.preparar_ejercicio_catalogo(registro)
                self.root.update_idletasks()
                if not resultado.get("loaded"):
                    raise AssertionError("el adaptador no confirmó la carga")
                if self.app.ejercicio_cargado["id"] != numero:
                    raise AssertionError("el formulario quedó asociado a otro ID")
                if not self.app.ejercicio_cargado_payload:
                    raise AssertionError("no se conservó el payload del ejercicio")
            except Exception as error:  # se recopilan los 131 fallos en una sola ejecución
                errores.append(f"{numero}: {type(error).__name__}: {error}")
        self.assertFalse(errores, "Errores al preparar formularios reales:\n" + "\n".join(errores))

    def test_titulo_superior_izquierdo_abre_y_cierra_el_cargador(self):
        etiqueta = self.app.etiqueta_acceso_cargador
        self.assertEqual(etiqueta.cget("text"), "Álgebra Lineal")
        self.assertTrue(etiqueta.bind("<Button-1>"))

        vista_anterior = self.app.vista_actual
        valores_anteriores = [
            [entrada.get() for entrada in fila]
            for fila in self.app.matriz_entries
        ]

        self.root.deiconify()
        self.root.update_idletasks()
        etiqueta.event_generate("<Button-1>")
        self.root.update()
        dialogo = self.app._ventana_cargador_ejercicios
        self.assertIsInstance(dialogo, CargadorEjercicios)
        self.assertTrue(dialogo.winfo_exists())

        dialogo.destroy()
        self.root.update_idletasks()
        self.assertEqual(self.app.vista_actual, vista_anterior)
        valores_despues = [
            [entrada.get() for entrada in fila]
            for fila in self.app.matriz_entries
        ]
        self.assertEqual(valores_despues, valores_anteriores)
        self.root.withdraw()


if __name__ == "__main__":
    unittest.main()
