"""Ventana flotante del cargador de ejercicios de la guía oficial."""
import tkinter as tk
from tkinter import ttk, messagebox

from catalogo_ejercicios import obtener_ejercicio
from integracion.respuestas_problemas import (obtener_respuesta, texto_respuesta, verificar_referencia, payload_para_solver)
from integracion.presentacion_cargador import presentar_ejercicio


class CargadorEjercicios(tk.Toplevel):
    """Ventana modal para preparar los campos del ejercicio sin calcularlo."""

    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title("CARGADOR DE EJERCICIOS")
        self.transient(app.root)
        self.resizable(False, False)
        self.configure(padx=22, pady=18)
        self.numero = tk.StringVar(master=self, value="")
        self.estado = tk.StringVar(master=self, value="Introduzca un número del 1 al 131.")
        self.apartado = tk.StringVar(master=self, value="")
        self.registro_actual = None
        self.opciones_apartado = []
        self._respuesta_visible = False
        self._ultimo_id_respuesta = None
        self._texto_referencia_actual = ""
        self._construir()
        self.numero.trace_add("write", self._numero_cambiado)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.grab_set()
        self.update_idletasks()
        x = app.root.winfo_rootx() + max(20, (app.root.winfo_width() - self.winfo_width()) // 2)
        y = app.root.winfo_rooty() + max(20, (app.root.winfo_height() - self.winfo_height()) // 2)
        self.geometry(f"+{x}+{y}")

    def _construir(self):
        ttk.Label(
            self, text="CARGADOR DE EJERCICIOS",
            font=("Segoe UI", 15, "bold")
        ).pack(anchor="w")
        ttk.Label(
            self, text="Álgebra Lineal – Examen Final III Corte"
        ).pack(anchor="w", pady=(2, 16))
        ttk.Label(self, text="Número del ejercicio").pack(anchor="w")
        validacion = (self.register(self._validar_entrada), "%P")
        self.entrada_numero = ttk.Entry(
            self, textvariable=self.numero, validate="key",
            validatecommand=validacion, width=18, font=("Segoe UI", 14)
        )
        self.entrada_numero.pack(anchor="w", pady=(4, 12))
        self.entrada_numero.bind("<Return>", lambda _e: self.cargar())
        ttk.Button(
            self, text="CARGAR EJERCICIO", command=self.cargar
        ).pack(fill="x")
        self.detalle = ttk.Label(self, text="", justify="left", wraplength=390)
        self.detalle.pack(anchor="w", pady=(14, 5))
        self.detalle_metodo = ttk.Label(
            self, text="", justify="left", wraplength=390,
            font=("Segoe UI", 9, "bold")
        )
        self.detalle_metodo.pack(anchor="w", pady=(0, 8))

        self.marco_apartados = ttk.Frame(self)
        self.marco_apartados.pack(fill="x", pady=(0, 8))
        self.etiqueta_apartado = ttk.Label(
            self.marco_apartados, text="Apartado"
        )
        self.etiqueta_apartado.pack(anchor="w")
        self.selector_apartado = ttk.Combobox(
            self.marco_apartados, textvariable=self.apartado,
            state="readonly", width=36
        )
        self.selector_apartado.pack(fill="x", pady=(3, 5))
        self.boton_apartado = ttk.Button(
            self.marco_apartados, text="CARGAR APARTADO",
            command=self.cargar_apartado
        )
        self.boton_apartado.pack(fill="x")
        self.marco_apartados.pack_forget()

        self.boton_razonamiento = ttk.Button(
            self, text="＋ Respuesta y razonamiento", command=self._alternar_razonamiento
        )
        self.marco_razonamiento = ttk.Frame(self)
        self.marco_texto_razonamiento = ttk.Frame(self.marco_razonamiento)
        self.marco_texto_razonamiento.pack(fill="both", expand=True)
        self.texto_razonamiento = tk.Text(
            self.marco_texto_razonamiento, width=58, height=14, wrap="word",
            font=("Segoe UI", 9), relief="flat", padx=8, pady=7,
            background="#F5F7F8", foreground="#263238"
        )
        barra = ttk.Scrollbar(self.marco_texto_razonamiento, orient="vertical",
                              command=self.texto_razonamiento.yview)
        self.texto_razonamiento.configure(yscrollcommand=barra.set, state="disabled")
        self.texto_razonamiento.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.etiqueta_comparacion = ttk.Label(
            self.marco_razonamiento, text="", wraplength=390
        )
        self.etiqueta_comparacion.pack(fill="x", anchor="w", pady=(5, 0))
        ttk.Label(self, textvariable=self.estado, wraplength=390).pack(anchor="w")

    def _numero_cambiado(self, *_):
        texto = self.numero.get().strip()
        if len(texto) == 2 and texto.isdigit() and 50 <= int(texto) <= 60:
            numero = int(texto)
            if self._ultimo_id_respuesta != numero:
                self._ultimo_id_respuesta = numero
                self._cargar_problema_aplicado(numero)
        elif texto == "":
            self._ultimo_id_respuesta = None

    def _alternar_razonamiento(self):
        self._respuesta_visible = not self._respuesta_visible
        if self._respuesta_visible:
            self.marco_razonamiento.pack(fill="both", expand=True, pady=(5, 8))
            self.boton_razonamiento.configure(text="− Ocultar respuesta y razonamiento")
        else:
            self.marco_razonamiento.pack_forget()
            self.boton_razonamiento.configure(text="＋ Respuesta y razonamiento")

    def _mostrar_razonamiento(self, numero):
        item = obtener_respuesta(numero)
        self.boton_razonamiento.pack(fill="x", pady=(5, 4))
        self.texto_razonamiento.configure(state="normal")
        self.texto_razonamiento.delete("1.0", "end")
        self._texto_referencia_actual = texto_respuesta(item)
        self.texto_razonamiento.insert("1.0", self._texto_referencia_actual)
        self.texto_razonamiento.configure(state="disabled")
        comprobacion = verificar_referencia(numero)
        estado = comprobacion.get("status", "not_implemented")
        etiquetas = {
            "verified": "Verificación independiente de referencia: correcta.",
            "inconsistent": "Verificación independiente: el sistema es inconsistente.",
            "failed": "ADVERTENCIA: la verificación independiente no coincide.",
        }
        nota = etiquetas.get(estado, "Verificación independiente no disponible.")
        if numero == 58:
            nota += " Convención de matriz pendiente de confirmación docente."
        self.etiqueta_comparacion.configure(text=nota)
        if not self._respuesta_visible:
            self._respuesta_visible = True
            self.marco_razonamiento.pack(fill="both", expand=True, pady=(5, 8))
            self.boton_razonamiento.configure(text="− Ocultar respuesta y razonamiento")

    def actualizar_resultado_solver(self, comparacion, resultado):
        """Añade al razonamiento el resultado que devolvió el algoritmo ejecutado."""
        item = obtener_respuesta(self.registro_actual["id"])
        lineas = [
            "",
            "RESULTADO DE EJECUCIÓN REAL",
            "Método ejecutado: " + str(resultado.get("metodo", "Gauss-Jordan")),
            "Clasificación del solver: " + str(resultado.get("clasificacion", "no disponible")),
        ]
        solucion = resultado.get("solucion")
        if solucion is not None:
            variables = self.registro_actual.get("payload", {}).get("variables") or []
            if not variables and item.get("id") in (51,52,53,54,55):
                variables = item.get("species", [])
            if not variables and item.get("id") == 58:
                variables = item.get("sectors", [])
            for i, valor in enumerate(solucion):
                nombre = variables[i] if i < len(variables) else f"x{i+1}"
                lineas.append(f"{nombre} = {valor}")
        elif comparacion.get("actual") is not None:
            lineas.append("Vector calculado: " + str(comparacion["actual"]))
        elif item["id"] == 56:
            lineas.append("Familia paramétrica: " + str(item["general_solution"]))
            lineas.append("Punto mínimo de referencia comprobado: x1=0, x2=50, x3=40, x4=50, x5=60, x6=0")
        lineas += [
            "Comparación con referencia: " + str(comparacion.get("status", "no disponible")).upper(),
            comparacion.get("detail", ""),
        ]
        self.texto_razonamiento.configure(state="normal")
        self.texto_razonamiento.delete("1.0", "end")
        self.texto_razonamiento.insert("1.0", self._texto_referencia_actual + "\n\n" + "\n".join(lineas))
        self.texto_razonamiento.configure(state="disabled")
        self.etiqueta_comparacion.configure(
            text="Resultado del solver: "
            + ("coincide con la referencia." if comparacion.get("status") == "coincide"
               else "no coincide con la referencia; revisar.")
        )

    def _cargar_problema_aplicado(self, numero):
        try:
            registro = obtener_ejercicio(numero)
            if registro.get("transcription_status") not in (
                "transcribed_from_guide", "transcribed_visual_confirmed"
            ):
                self.estado.set("Carga bloqueada: el ejercicio requiere revisión del catálogo.")
                return
            registro = payload_para_solver(obtener_respuesta(numero), registro)
            self.registro_actual = registro
            self._mostrar_registro()
            self.opciones_apartado = []
            self.marco_apartados.pack_forget()
            if self._cargar_registro(registro):
                self._mostrar_razonamiento(numero)
                self.estado.set(
                    f"Ejercicio {numero}: datos cargados automáticamente. "
                    "La respuesta de referencia no sustituye el cálculo real."
                )
        except (ValueError, FileNotFoundError, KeyError, TypeError) as error:
            self.estado.set(f"No se pudo cargar el problema aplicado: {error}")

    @staticmethod
    def _validar_entrada(valor):
        return valor == "" or (valor.isdigit() and len(valor) <= 3)

    @staticmethod
    def _obtener_opciones_apartado(registro):
        payload = registro.get("payload") or {}
        if isinstance(payload.get("cases"), list) and len(payload["cases"]) > 1:
            return [chr(ord("a") + i) for i in range(len(payload["cases"]))]
        if isinstance(payload.get("matrices"), dict) and len(payload["matrices"]) > 1:
            return list(payload["matrices"])
        if isinstance(payload.get("pairs"), list) and len(payload["pairs"]) > 1:
            return list(payload["pairs"])
        if isinstance(payload.get("measurements"), list) and len(payload["measurements"]) > 1:
            return [item.get("name", str(i + 1)) for i, item in enumerate(payload["measurements"])]
        if isinstance(payload.get("expressions"), list) and len(payload["expressions"]) > 1:
            return list(payload["expressions"])
        numeric_fields = [
            key for key in ("binary", "decimal", "decimal_b")
            if key in payload
        ]
        if len(numeric_fields) > 1:
            return numeric_fields
        if isinstance(payload.get("subparts"), dict) and len(payload["subparts"]) > 1:
            return list(payload["subparts"])
        return []

    def _mostrar_registro(self):
        """Muestra metadatos localizados y la acción real que debe ejecutar el estudiante."""
        registro = self.registro_actual
        payload = registro.get("payload") or {}
        cantidad = sum(1 for _ in self._recorrer_campos(payload))
        presentacion = presentar_ejercicio(registro)
        detalle = (
            f"Ejercicio: {presentacion['id']} · {presentacion['unidad']}\n"
            f"Tema: {presentacion['nombre']}\n"
            f"Tipo: {presentacion['tipo']}\n"
            f"Módulo: {presentacion['modulo']}\n"
            f"Datos cargados: {cantidad} · Estado: {presentacion['estado_datos']}"
        )
        self.detalle.configure(text=detalle)
        alternativas = (
            "\nAlternativas disponibles: " + ", ".join(presentacion["alternativas"])
            if presentacion["alternativas"] else ""
        )
        metodo = (
            "MÉTODO DE RESOLUCIÓN RECOMENDADO\n"
            f"{presentacion['metodo']}\n"
            f"Botón: «{presentacion['boton']}»\n"
            f"{presentacion['instruccion']}{alternativas}"
        )
        self.detalle_metodo.configure(text=metodo)

    @staticmethod
    def _recorrer_campos(valor):
        if isinstance(valor, dict):
            for clave, contenido in valor.items():
                yield clave
                yield from CargadorEjercicios._recorrer_campos(contenido)
        elif isinstance(valor, (list, tuple)):
            for contenido in valor:
                yield from CargadorEjercicios._recorrer_campos(contenido)

    def _cargar_registro(self, registro):
        """Ejecuta validación/adaptación; no pulsa el botón de cálculo del módulo."""
        try:
            resultado = self.app.preparar_ejercicio_catalogo(registro)
        except (ValueError, KeyError, AttributeError, IndexError, TypeError, tk.TclError) as error:
            self.estado.set(f"No se completó la carga: {error}")
            return False
        self.estado.set(
            f"Campos preparados correctamente para el ejercicio {registro['id']}. "
            "Revise los datos y pulse el botón habitual para calcular."
        )
        return True

    def cargar(self):
        texto = self.numero.get().strip()
        if not texto:
            messagebox.showerror(
                "Número requerido", "Introduzca un número de ejercicio.", parent=self
            )
            return
        numero = int(texto)
        if not 1 <= numero <= 131:
            messagebox.showerror(
                "Fuera de rango", "El número debe estar entre 1 y 131.", parent=self
            )
            return
        try:
            registro = obtener_ejercicio(numero)
        except (ValueError, FileNotFoundError) as error:
            messagebox.showerror("Catálogo no disponible", str(error), parent=self)
            return

        if registro.get("transcription_status") not in (
            "transcribed_from_guide", "transcribed_visual_confirmed"
        ):
            self.estado.set(
                "Carga bloqueada: este registro necesita revisión visual o completar "
                "datos antes de modificar la calculadora."
            )
            self.registro_actual = registro
            self._mostrar_registro()
            return

        if 50 <= numero <= 60:
            registro = payload_para_solver(obtener_respuesta(numero), registro)
            self._mostrar_razonamiento(numero)
        else:
            self.boton_razonamiento.pack_forget()
            self.marco_razonamiento.pack_forget()
        self.registro_actual = registro
        self._mostrar_registro()
        self.opciones_apartado = self._obtener_opciones_apartado(registro)
        if self.opciones_apartado:
            self.selector_apartado.configure(values=self.opciones_apartado)
            self.apartado.set(self.opciones_apartado[0])
            self.marco_apartados.pack(fill="x", pady=(0, 8))
            elegido = dict(registro)
            elegido["_selected_part"] = self.apartado.get()
            if not self._cargar_registro(elegido):
                return
            self.estado.set(
                f"Ejercicio {numero}, apartado {self.apartado.get()}, preparado. "
                "Puede cambiar de apartado sin volver a introducir el número."
            )
        else:
            self.marco_apartados.pack_forget()
            self._cargar_registro(registro)

    def cargar_apartado(self):
        if self.registro_actual is None:
            return
        registro = dict(self.registro_actual)
        registro["_selected_part"] = self.apartado.get()
        self._cargar_registro(registro)
