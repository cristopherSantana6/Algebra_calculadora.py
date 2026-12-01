"""Vista Testeo: carga un ejercicio de la guía por su número y lo resuelve en su pantalla.

No calcula nada: escribe los datos en las casillas de cada módulo y pulsa su botón.
Si el ejercicio tiene varias partes, recoge el resultado de cada una y los muestra juntos.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from interfaces.componentes.tarjeta import Tarjeta
from interfaces.ventana_matriz import crear_matriz_visual, crear_vector_visual
from modulos.modulo_testeo import EJERCICIOS


def _escribir(entrada, valor):
    entrada.delete(0, "end")
    entrada.insert(0, valor)


def _rellenar(entradas, matriz):
    """Escribe una matriz de textos en una rejilla de casillas."""
    for fila_entradas, fila in zip(entradas, matriz):
        for entrada, valor in zip(fila_entradas, fila):
            _escribir(entrada, valor)


class VistaTesteo:
    """Pantalla con el número de ejercicio y un solo botón que lo resuelve completo."""

    def __init__(self, app):
        self.app = app
        self.numero = tk.StringVar(master=app.root, value="1")
        self.marco = app.nueva_vista()
        self._construir()

    def _construir(self):
        self.marco.columnconfigure(0, weight=1)
        self.marco.columnconfigure(1, weight=2)
        self.marco.rowconfigure(0, weight=1)

        izquierda = Tarjeta(self.marco, "Testeo",
                            "Ejemplos de la guía de ejercicios. Escriba un número del 1 al 131.")
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        derecha = Tarjeta(self.marco, "Ejercicio", "Un solo botón resuelve el ejercicio completo.")
        derecha.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ttk.Label(izquierda, text="Número de ejercicio", style="CardSubtitle.TLabel").pack(
            anchor="w", pady=(16, 4))
        entrada = ttk.Entry(izquierda, textvariable=self.numero, width=10, justify="center")
        entrada.pack(anchor="w")
        entrada.bind("<Return>", lambda _e: self.mostrar())
        ttk.Button(izquierda, text="Ver ejercicio", style="Accent.TButton", command=self.mostrar).pack(
            fill="x", pady=(14, 6))
        paso = ttk.Frame(izquierda, style="Card.TFrame")
        paso.pack(fill="x")
        ttk.Button(paso, text="◀ Anterior", style="Op.TButton", command=lambda: self.mover(-1)).pack(
            side="left", fill="x", expand=True, padx=(0, 3))
        ttk.Button(paso, text="Siguiente ▶", style="Op.TButton", command=lambda: self.mover(1)).pack(
            side="left", fill="x", expand=True, padx=(3, 0))

        self.panel = ttk.Frame(derecha, style="Card.TFrame")
        self.panel.pack(fill="both", expand=True, pady=(14, 0))
        self.mostrar()

    def _numero_valido(self):
        try:
            numero = int(self.numero.get())
        except ValueError:
            return None
        return numero if numero in EJERCICIOS else None

    def mover(self, salto):
        numero = (self._numero_valido() or 1) + salto
        self.numero.set(str(min(max(numero, 1), max(EJERCICIOS))))
        self.mostrar()

    def mostrar(self):
        """Muestra el título, la nota y los botones del ejercicio elegido."""
        for widget in self.panel.winfo_children():
            widget.destroy()
        numero = self._numero_valido()
        if numero is None:
            ttk.Label(self.panel, text="Escriba un número entre 1 y 131.",
                      style="StatusBad.TLabel", padding=10).pack(anchor="w")
            return
        ejercicio = EJERCICIOS[numero]
        ttk.Label(self.panel, text=f"{numero}. {ejercicio['titulo']}", style="SectionTitle.TLabel",
                  wraplength=560).pack(anchor="w", pady=(0, 8))
        if ejercicio["nota"]:
            ttk.Label(self.panel, text=ejercicio["nota"], style="AnalysisBody.TLabel",
                      wraplength=560, justify="left").pack(anchor="w", pady=(0, 8))
        ttk.Button(self.panel, text="Resolver ejercicio", style="Accent.TButton",
                   command=self.resolver).pack(fill="x", pady=3)
        self.resultados = ttk.Frame(self.panel, style="Card.TFrame")
        self.resultados.pack(fill="both", expand=True, pady=(8, 0))

    def resolver(self):
        """Una sola parte: abre su pantalla resuelta. Varias: las calcula todas y las resume aquí."""
        numero = self._numero_valido()
        if numero is None:
            return
        partes = EJERCICIOS[numero]["partes"]
        if len(partes) == 1:
            self.cargar(partes[0][1], partes[0][2])
            return
        # Se pregunta una sola vez por la sesión nueva, antes de empezar.
        if any(tipo == "matriz" for _, tipo, _d in partes) and self.app.base_matrices.definidas:
            self.app.nueva_sesion()
            if self.app.base_matrices.definidas:
                return
        resumen = [(etiqueta, tipo, datos, self._capturar(tipo, datos)) for etiqueta, tipo, datos in partes]
        self.app.mostrar_vista("testeo")
        self._mostrar_resumen(resumen)

    def _capturar(self, tipo, datos):
        """Resuelve una parte en su pantalla y devuelve lo que esta iba a mostrar (None si falló)."""
        capturado = []
        # Cada pantalla entrega su resultado a un método «mostrar»: se intercepta mientras se calcula.
        espias = [(self.app, "mostrar_analisis_completo",
                   lambda d, ir_a_resultados=True: capturado.append(d))]
        if tipo == "posicional":
            espias.append((self.app.metodos_numericos, "mostrar_resultado_posicional",
                           lambda d, _procedimiento: capturado.append({"metricas": [
                               ("Número decimal", d["numero_decimal"]),
                               ("Número binario", d["numero_binario"])]})))
        elif tipo == "errores":
            espias.append((self.app.metodos_numericos.errores_numericos, "_mostrar",
                           lambda _titulo, lineas, _explicacion, figura=None:
                           capturado.append({"veredicto": "\n".join(lineas)})))
        for objeto, nombre, espia in espias:
            setattr(objeto, nombre, espia)
        try:
            self.cargar(tipo, datos)
        finally:
            # Al borrar el atributo de la instancia vuelve a usarse el método original.
            for objeto, nombre, _espia in espias:
                delattr(objeto, nombre)
        return capturado[-1] if capturado else None

    def _mostrar_resumen(self, resumen):
        """Dibuja en una sola lista desplazable el resultado de todas las partes."""
        for widget in self.resultados.winfo_children():
            widget.destroy()
        interior = self.app._crear_area_desplazable(self.resultados)
        for etiqueta, tipo, datos, resultado in resumen:
            tarjeta = self.app._agregar_seccion_analisis(interior, etiqueta)
            if resultado is None:
                ttk.Label(tarjeta, text="Sin resultado: el motivo se indicó en el aviso (p. ej., la matriz no tiene inversa).",
                          style="StatusBad.TLabel", padding=6).pack(anchor="w")
            else:
                self._dibujar_resultado(tarjeta, resultado)
            ttk.Button(tarjeta, text="Ver procedimiento", style="Op.TButton",
                       command=lambda t=tipo, d=datos: self.cargar(t, d)).pack(anchor="e", pady=(4, 0))

    def _dibujar_resultado(self, tarjeta, resultado):
        """Escribe la conclusión y la matriz o el vector final de una parte."""
        lineas = [resultado.get("veredicto", "")]
        lineas += [f"{nombre}: {valor}" for nombre, valor in resultado.get("metricas", [])
                   if nombre in ("Solución", "Libres", "Número decimal", "Número binario")]
        lineas.append(resultado.get("solucion_general", ""))
        ttk.Label(tarjeta, text="\n".join(x for x in lineas if x), style="AnalysisBody.TLabel",
                  wraplength=520, justify="left").pack(anchor="w", pady=(4, 4))
        # El último paso con matriz o vector es el resultado final.
        for paso in reversed(resultado.get("pasos_visuales", [])):
            if paso.get("matriz") is not None:
                crear_matriz_visual(tarjeta, paso["matriz"], paso.get("numero_variables")).pack(pady=4)
                return
            if paso.get("vector") is not None:
                crear_vector_visual(tarjeta, paso["vector"], paso.get("vector_titulo")).pack(pady=4)
                return

    def cargar(self, tipo, datos):
        """Abre la pantalla que corresponde, escribe los datos y calcula."""
        getattr(self, f"_cargar_{tipo}")(**datos)

    # ---------------- Sistemas y vectores ----------------
    def _preparar_sistema(self, aumentada):
        self.app.numero_ecuaciones.set(len(aumentada))
        self.app.numero_variables.set(len(aumentada[0]) - 1)
        self.app.generar_matriz()
        _rellenar(self.app.matriz_entries, aumentada)

    def _cargar_sistema(self, aumentada):
        self._preparar_sistema(aumentada)
        self.app.resolver_jordan()

    def _cargar_forma_matricial(self, aumentada):
        self._preparar_sistema(aumentada)
        self.app.mostrar_forma_matricial()

    def _preparar_vectores(self, dimension, cantidad):
        self.app.mostrar_vista("vectores")
        self.app.dimension_vector.set(dimension)
        self.app.cantidad_vectores.set(cantidad)
        self.app.generar_vectores()

    def _cargar_combinacion(self, vectores, b):
        self._preparar_vectores(len(b), len(vectores))
        _rellenar(self.app.generador_entries, vectores)
        _rellenar([self.app.vector_entries], [b])
        self.app.evaluar_combinacion()

    def _cargar_dependencia(self, vectores):
        self._preparar_vectores(len(vectores[0]), len(vectores))
        _rellenar(self.app.generador_entries, vectores)
        self.app.evaluar_dependencia_lineal()

    def _cargar_vectores(self, operacion, a, b):
        self._preparar_vectores(len(a), 1)
        _rellenar([self.app.vector_entries, self.app.vector_b_entries], [a, b])
        self.app.operar_vector(operacion)

    # ---------------- Matrices ----------------
    def _cargar_matriz(self, operacion, a, b, escalar):
        app = self.app
        app.mostrar_vista("matrices")
        # Con A y B fijas las casillas no se pueden escribir: se pide iniciar una sesión nueva.
        if app.base_matrices.definidas:
            app.nueva_sesion()
            if app.base_matrices.definidas:
                return
        # Si la operación no usa B, se deja del tamaño de A.
        b_visible = b if b is not None else [["0"] * len(a[0]) for _ in a]
        app.filas_a.set(len(a))
        app.columnas_a.set(len(a[0]))
        app.filas_b.set(len(b_visible))
        app.columnas_b.set(len(b_visible[0]))
        app.generar_matrices()
        _rellenar(app.matriz_a_entries, a)
        _rellenar(app.matriz_b_entries, b_visible)
        if escalar is not None:
            app.escalar_matriz.set(escalar)
        app.operar_matriz(operacion)

    def _cargar_matriz_vector(self, a, u, v, accion):
        app = self.app
        app.mostrar_vista("matriz_vector")
        app.filas_mv.set(len(a))
        app.columnas_mv.set(len(a[0]))
        app.generar_matriz_vector()
        _rellenar(app.matriz_mv_entries, a)
        _rellenar([app.vector_u_mv_entries, app.vector_v_mv_entries], [u, v])
        if accion == "producto":
            app.calcular_matriz_vector()
        else:
            app.verificar_distributividad_mv()

    def _cargar_lu(self, a, b):
        self.app.mostrar_vista("lu")
        lu = self.app.lu
        lu.filas.set(len(a))
        lu.columnas.set(len(a[0]))
        lu.generar()
        _rellenar(lu.entradas, [fila + [termino] for fila, termino in zip(a, b)])
        lu.resolver()

    # ---------------- Métodos numéricos ----------------
    def _abrir_metodo(self, nombre):
        self.app.mostrar_vista("metodos_numericos")
        metodos = self.app.metodos_numericos
        metodos.cambiar_modulo(nombre)
        return metodos

    def _cargar_biseccion(self, funcion, a, b, tolerancia, maximo):
        metodos = self._abrir_metodo("biseccion")
        for variable, valor in ((metodos.funcion, funcion), (metodos.limite_a, a), (metodos.limite_b, b),
                                (metodos.tolerancia, tolerancia), (metodos.iteraciones, maximo)):
            variable.set(valor)
        metodos.calcular()

    def _cargar_newton(self, funcion, x0, tolerancia, maximo):
        vista = self._abrir_metodo("newton").newton_raphson
        for variable, valor in ((vista.funcion, funcion), (vista.x0, x0),
                                (vista.tolerancia, tolerancia), (vista.max_iteraciones, maximo)):
            variable.set(valor)
        vista.calcular()

    def _cargar_iterativo(self, metodo, a, b, tolerancia):
        vista = self._abrir_metodo("iterativos").iterativos
        vista.dimension.set(len(b))
        vista._cambiar_dimension()
        for fila_variables, fila in zip(vista.matriz_vars, a):
            for variable, valor in zip(fila_variables, fila):
                variable.set(valor)
        for variable, valor in zip(vista.vector_vars, b):
            variable.set(valor)
        for variable in vista.inicial_vars:
            variable.set("0")
        vista.metodo.set(metodo)
        vista._actualizar_descripcion()
        vista.tolerancia.set(tolerancia)
        vista.max_iteraciones.set("100")
        vista.resolver()

    def _cargar_posicional(self, numero, base):
        metodos = self._abrir_metodo("posicional")
        metodos.numero_posicional.set(numero)
        metodos.base_posicional.set(str(base))
        metodos.convertir_posicional()

    def _cargar_errores(self, actividad, campos):
        vista = self._abrir_metodo("errores").errores_numericos
        vista.modo.set(vista.OPCIONES[actividad])
        vista._cambiar_actividad()
        for clave, valor in campos.items():
            vista.campos[clave].set(valor)
        vista.calcular()
