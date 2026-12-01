"""Pruebas de integración real de la ventana oculta y los 131 formularios.

Se ejecuta en Xvfb para crear la aplicación Tkinter sin mostrar una ventana
en el escritorio del usuario. Cada ID se prepara, pero nunca se pulsa Calcular.
"""
from __future__ import annotations

import copy
import tkinter as tk
import copy
import unittest
from pathlib import Path
from PIL import ImageGrab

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
            registro_base = obtener_ejercicio(numero)
            opciones = cargador._obtener_opciones_apartado(registro_base)
            seleccionadas = opciones or [None]
            for apartado in seleccionadas:
                registro = copy.deepcopy(registro_base)
                if apartado is not None:
                    registro["_selected_part"] = apartado
                try:
                    resultado = self.app.preparar_ejercicio_catalogo(registro)
                    self.root.update_idletasks()
                    if not resultado.get("loaded"):
                        raise AssertionError("el adaptador no confirmó la carga")
                    if self.app.ejercicio_cargado["id"] != numero:
                        raise AssertionError("el formulario quedó asociado a otro ID")
                    if not self.app.ejercicio_cargado_payload:
                        raise AssertionError("no se conservó el payload del ejercicio")
                except Exception as error:
                    errores.append(
                        f"{numero} apartado {apartado!r}: {type(error).__name__}: {error}"
                    )
        self.assertFalse(errores, "Errores al preparar formularios reales:\n" + "\n".join(errores))

    def test_ejercicios_de_matrices_lu_y_sistemas_cargan_valores_exactos(self):
        # 79: matriz de entrada para la inversa Gauss-Jordan.
        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(79))
        self.assertEqual(self.app.matriz_a_entries[0][0].get(), "2")
        self.assertEqual(self.app.matriz_a_entries[2][2].get(), "0")

        # 95: Cramer, A y columna b en la vista matricial.
        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(95))
        self.assertEqual(self.app.matriz_a_entries[0][0].get(), "-5")
        self.assertEqual(self.app.matriz_b_entries[2][0].get(), "9")

        # 100: A|b y las matrices L/U auxiliares de la vista LU.
        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(100))
        self.assertEqual(self.app.lu.entradas[0][0].get(), "2")
        self.assertEqual(self.app.lu.entradas[2][-1].get(), "24")
        self.assertEqual(self.app.lu.matriz_L_ejercicio[1][0], 2)
        self.assertEqual(self.app.lu.matriz_U_ejercicio[2][2], 2)

    def test_ejercicios_visuales_56_57_y_expresiones_64_65(self):
        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(56))
        self.assertEqual(self.app.numero_variables.get(), 6)
        self.assertEqual(self.app.matriz_entries[0][0].get(), "-1")
        self.assertEqual(self.app.matriz_entries[0][-1].get(), "50")

        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(57))
        self.assertEqual(self.app.numero_ecuaciones.get(), 4)
        self.assertEqual(self.app.numero_variables.get(), 2)
        self.assertEqual(self.app.matriz_entries[0][0].get(), "110")
        self.assertEqual(self.app.matriz_entries[3][1].get(), "5")

        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(64))
        self.assertEqual(self.app.operacion_matriz.get(), "(A − 5/3 B) · C")
        self.assertEqual(self.app.matriz_c_entries[0][0].get(), "-3")
        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(65))
        self.assertEqual(self.app.operacion_matriz.get(), "A · (B − 1/2 C)")
        self.assertEqual(self.app.matriz_c_entries[2][1].get(), "-6")

    def test_ejercicios_numericos_109_118_126_131_cargan_parametros(self):
        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(109))
        vista_b = self.app.metodos_numericos
        self.assertEqual(vista_b.funcion.get(), "x**3 - 2*x - 5")
        self.assertEqual(vista_b.limite_a.get(), "2")
        self.assertEqual(vista_b.limite_b.get(), "3")
        self.assertEqual(vista_b.tolerancia.get(), "0.01")
        self.assertEqual(vista_b.iteraciones.get(), "100")

        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(118))
        vista_n = self.app.metodos_numericos.newton_raphson
        self.assertEqual(vista_n.funcion.get(), "x**3 - 2*x - 5")
        self.assertEqual(vista_n.x0.get(), "2")
        self.assertEqual(vista_n.tolerancia.get(), "0.01")
        self.assertEqual(vista_n.max_iteraciones.get(), "100")

        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(126))
        vista_i = self.app.metodos_numericos.iterativos
        self.assertEqual(vista_i.metodo.get(), "Gauss-Seidel")
        self.assertEqual(vista_i.matriz_vars[0][0].get(), "10")
        self.assertEqual(vista_i.vector_vars[0].get(), "27")
        self.assertEqual(vista_i.tolerancia.get(), "5")

        self.app.preparar_ejercicio_catalogo(obtener_ejercicio(131))
        self.assertEqual(vista_i.metodo.get(), "Jacobi")
        self.assertEqual(vista_i.matriz_vars[0][0].get(), "4")
        self.assertEqual(vista_i.vector_vars[0].get(), "7")
        self.assertEqual(vista_i.tolerancia.get(), "1")

    def test_carga_invalida_no_modifica_campos_previos(self):
        registro = obtener_ejercicio(118)
        self.app.preparar_ejercicio_catalogo(registro)
        vista = self.app.metodos_numericos.newton_raphson
        antes = (vista.funcion.get(), vista.x0.get(), vista.tolerancia.get(),
                 vista.max_iteraciones.get(), self.app.vista_actual)
        invalido = copy.deepcopy(registro)
        invalido["payload"].pop("initial_guess")
        with self.assertRaises(ValueError):
            self.app.preparar_ejercicio_catalogo(invalido)
        despues = (vista.funcion.get(), vista.x0.get(), vista.tolerancia.get(),
                   vista.max_iteraciones.get(), self.app.vista_actual)
        self.assertEqual(despues, antes)


    def test_dialogo_carga_118_en_el_formulario_newton_real(self):
        dialogo = CargadorEjercicios(self.app)
        dialogo.numero.set("118")
        dialogo.cargar()
        vista = self.app.metodos_numericos.newton_raphson
        self.assertEqual(vista.funcion.get(), "x**3 - 2*x - 5")
        self.assertEqual(vista.x0.get(), "2")
        self.assertEqual(vista.tolerancia.get(), "0.01")
        self.assertEqual(vista.max_iteraciones.get(), "100")
        self.assertIsNone(vista.ultimo_resultado)
        self.assertEqual(self.app.vista_actual, "metodos_numericos")
        dialogo.destroy()
        self.root.update_idletasks()
        self.assertEqual(vista.funcion.get(), "x**3 - 2*x - 5")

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
        if not hasattr(self.app, "_ventana_cargador_ejercicios"):
            self.app.abrir_cargador_ejercicios()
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


    def test_respuesta_razonamiento_automaticos_50_a_60(self):
        dialogo = CargadorEjercicios(self.app)
        for numero in range(50, 61):
            dialogo.numero.set(str(numero))
            self.root.update_idletasks()
            self.assertEqual(self.app.ejercicio_cargado["id"], numero)
            self.assertIn("Respuesta de referencia", dialogo.texto_razonamiento.get("1.0", "end"))
            self.assertTrue(dialogo.boton_razonamiento.winfo_manager())
            if numero == 57:
                payload = self.app.ejercicio_cargado_payload
                self.assertEqual(payload["A"][0], [110, 140])
                self.assertEqual(payload["b"], [295, 9, 48, 8])
                self.assertIn("inconsistente", dialogo.etiqueta_comparacion.cget("text"))
            dialogo._alternar_razonamiento()
            self.assertFalse(dialogo._respuesta_visible)
            dialogo._alternar_razonamiento()
            self.assertTrue(dialogo._respuesta_visible)
        dialogo.destroy()
        self.root.update_idletasks()



    def test_resultado_real_del_solver_se_vincula_al_razonamiento(self):
        dialogo = CargadorEjercicios(self.app)
        self.app._ventana_cargador_ejercicios = dialogo
        dialogo.numero.set("50")
        self.root.update()
        self.app.resolver_jordan()
        texto = dialogo.texto_razonamiento.get("1.0", "end")
        self.assertIn("RESULTADO DE EJECUCIÓN REAL", texto)
        self.assertIn("Clasificación del solver: unica", texto)
        self.assertIn("Comparación con referencia: COINCIDE", texto)

        dialogo.numero.set("57")
        self.root.update()
        self.app.resolver_jordan()
        texto = dialogo.texto_razonamiento.get("1.0", "end")
        self.assertIn("Clasificación del solver: inconsistente", texto)
        self.assertIn("Comparación con referencia: COINCIDE", texto)
        dialogo.destroy()
        self.root.update_idletasks()


    def test_solver_real_y_comparacion_individual_para_50_a_60(self):
        dialogo = CargadorEjercicios(self.app)
        self.app._ventana_cargador_ejercicios = dialogo
        resultados = {}
        for numero in range(50, 61):
            with self.subTest(ejercicio=numero):
                dialogo.numero.set(str(numero))
                self.root.update()
                self.assertEqual(self.app.ejercicio_cargado["id"], numero)
                self.assertTrue(self.app.ejercicio_cargado_payload)
                self.app.resolver_jordan()
                resultado = self.app.ultimo_resultado
                self.assertIsNotNone(resultado)
                from integracion.respuestas_problemas import comparar_resultado_solver
                comparacion = comparar_resultado_solver(numero, resultado)
                self.assertEqual(
                    comparacion["status"], "coincide",
                    msg=f"Ejercicio {numero}: {comparacion}",
                )
                texto = dialogo.texto_razonamiento.get("1.0", "end")
                self.assertIn("RESULTADO DE EJECUCIÓN REAL", texto)
                self.assertIn("COINCIDE", texto)
                resultados[numero] = comparacion["status"]
        self.assertEqual(set(resultados), set(range(50, 61)))
        dialogo.destroy()
        self.root.update_idletasks()
        self.app._ventana_cargador_ejercicios = None


    def test_razonamiento_no_aparece_en_ejercicios_convencionales_y_no_pierde_datos(self):
        dialogo = CargadorEjercicios(self.app)
        dialogo.numero.set("50")
        self.root.update()
        datos_antes = [fila[:] for fila in self.app.ejercicio_cargado_payload["A"]]
        texto_antes = dialogo.texto_razonamiento.get("1.0", "end")
        dialogo._alternar_razonamiento()
        self.assertFalse(dialogo._respuesta_visible)
        self.assertEqual(self.app.ejercicio_cargado_payload["A"], datos_antes)
        dialogo._alternar_razonamiento()
        self.assertTrue(dialogo._respuesta_visible)
        self.assertIn("Producción minera", dialogo.texto_razonamiento.get("1.0", "end"))
        dialogo.numero.set("20")
        dialogo.cargar()
        self.assertFalse(dialogo.boton_razonamiento.winfo_manager())
        self.assertFalse(dialogo.marco_razonamiento.winfo_manager())
        dialogo.destroy()
        self.root.update_idletasks()

    def test_capturas_de_ventana_cargador_50_y_57(self):
        carpeta = Path("artifacts")
        carpeta.mkdir(exist_ok=True)
        self.root.deiconify()
        dialogo = CargadorEjercicios(self.app)
        dialogo.geometry("+40+40")
        dialogo.numero.set("50")
        self.root.update()
        dialogo.update()
        ImageGrab.grab().save(carpeta / "cargador_respuesta_50.png")
        dialogo.numero.set("57")
        self.root.update()
        dialogo.update()
        ImageGrab.grab().save(carpeta / "cargador_respuesta_57.png")
        self.assertGreater((carpeta / "cargador_respuesta_50.png").stat().st_size, 1000)
        self.assertGreater((carpeta / "cargador_respuesta_57.png").stat().st_size, 1000)
        dialogo.destroy()
        self.root.withdraw()


if __name__ == "__main__":
    unittest.main()
