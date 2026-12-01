"""Ventana flotante del cargador de ejercicios de la guía oficial."""
import tkinter as tk
from tkinter import ttk, messagebox
from catalogo_ejercicios import obtener_ejercicio

class CargadorEjercicios(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title("CARGADOR DE EJERCICIOS")
        self.transient(app.root)
        self.resizable(False, False)
        self.configure(padx=22, pady=18)
        self.numero = tk.StringVar(master=self, value="")
        self.estado = tk.StringVar(master=self, value="Introduzca un número del 1 al 131.")
        self._construir()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.grab_set()
        self.update_idletasks()
        x = app.root.winfo_rootx() + max(20, (app.root.winfo_width()-self.winfo_width())//2)
        y = app.root.winfo_rooty() + max(20, (app.root.winfo_height()-self.winfo_height())//2)
        self.geometry(f"+{x}+{y}")

    def _construir(self):
        ttk.Label(self, text="CARGADOR DE EJERCICIOS", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        ttk.Label(self, text="Álgebra Lineal – Examen Final III Corte").pack(anchor="w", pady=(2,16))
        ttk.Label(self, text="Número del ejercicio").pack(anchor="w")
        validacion = (self.register(self._validar_entrada), "%P")
        ttk.Entry(self, textvariable=self.numero, validate="key",
                  validatecommand=validacion, width=18, font=("Segoe UI", 14)).pack(anchor="w", pady=(4,12))
        ttk.Button(self, text="CARGAR EJERCICIO", command=self.cargar).pack(fill="x")
        self.detalle = ttk.Label(self, text="", justify="left", wraplength=390)
        self.detalle.pack(anchor="w", pady=(14,8))
        ttk.Label(self, textvariable=self.estado, wraplength=390).pack(anchor="w")

    @staticmethod
    def _validar_entrada(valor):
        return valor == "" or (valor.isdigit() and len(valor) <= 3)

    def cargar(self):
        texto = self.numero.get().strip()
        if not texto:
            messagebox.showerror("Número requerido", "Introduzca un número de ejercicio.", parent=self)
            return
        numero = int(texto)
        if not 1 <= numero <= 131:
            messagebox.showerror("Fuera de rango", "El número debe estar entre 1 y 131.", parent=self)
            return
        registro = obtener_ejercicio(numero)
        datos = registro.get("parametros")
        detalle = (
            f"Ejercicio: {numero}\nUnidad: {registro['unidad']}\n"
            f"Tema: {registro['tema']}\nMétodo: {registro['metodo']}\n"
            f"Módulo: {registro['modulo_destino']}\n"
            f"Parámetros: {len(datos) if isinstance(datos, dict) else 0}\n"
            f"Estado: {registro['estado_datos']}"
        )
        self.detalle.configure(text=detalle)
        if registro["estado_datos"] != "parametros_transcritos":
            self.estado.set("No se cargaron campos: los datos de este ejercicio aún no están transcritos y verificados. La calculadora conserva sus valores.")
            return
        try:
            self.app.preparar_ejercicio_catalogo(registro)
        except (ValueError, KeyError, AttributeError, tk.TclError) as error:
            self.estado.set(f"No se modificó el formulario: {error}")
            return
        self.estado.set("Campos preparados. Revise los datos y pulse el botón habitual para calcular.")
