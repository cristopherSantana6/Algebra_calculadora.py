
"""
Interfaz principal de Linear Algebra Studio.
Gestiona las vistas, la navegación y la interacción con el usuario.
Integra los algoritmos de matrices, vectores y sistemas de ecuaciones.
Utiliza Tkinter y ttk para construir la interfaz gráfica.
"""

import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
import json
from pathlib import Path

from algoritmos.eliminacion_gaussiana import (
    eliminacion_gaussiana,
    es_homogeneo,
    gauss_jordan,
    inversa_gauss_jordan,
    obtener_clasificacion,
    resolver_solucion_unica,
    verificar_solucion,
)
from algoritmos.matrices import (
    multiplicar_matrices,
    multiplicar_matriz_escalar,
    multiplicar_matriz_vector,
    restar_matrices,
    sumar_matrices,
    trasponer_matriz,
    inversa_por_adjunta,
    menor,
    determinante,
    desarrollo_cofactores,
    determinante_cofactores,
    determinante_reduccion,
    determinante_sarrus,
    resolver_cramer,
)
from algoritmos.vectores import (
    analizar_dependencia_lineal,
    es_combinacion_lineal,
    multiplicar_escalar,
    restar_vectores,
    sumar_vectores,
)
from interfaces.componentes.tarjeta import Tarjeta
from interfaces.vista_lu import VistaLU
from interfaces.vista_metodos_numericos import VistaMetodosNumericos
from interfaces.ventana_proceso import VentanaProceso
from interfaces.ventana_matriz import crear_matriz_visual, crear_vector_visual
from algoritmos.expresiones import (
    BASES, CAPACIDAD_PILA, GUARDADOS, OPERANDOS, comprobar_traspuesta_del_producto, evaluar_tokens, nombres_usados,
)
from modelos.memoria_matrices import ConstructorExpresion, MatricesBase, PilaResultados
from modelos.sistema_ecuaciones import SistemaEcuaciones
from utilidades.colores import asegurar_contraste
from utilidades.formato import formatear_numero, formatear_matriz_lineas
from utilidades.fracciones import leer_fraccion
from integracion.respuestas_problemas import comparar_resultado_solver


class CalculadoraAlgebraLineal:
    """Controlador de la aplicación y sus vistas."""

    # Paletas completas: cada tema conserva la misma estructura visual,
    # pero permite personalizar colores de fondo, tarjetas, botones y textos.
    TEMAS = {
        "Océano": {
            "primary": "#2E7778", "primary_dark": "#1F5558", "accent": "#E87B70",
            "background": "#EEF3F1", "surface": "#FFFFFF", "surface_alt": "#F7F9FA",
            "sidebar": "#24383C", "sidebar_active": "#2E7778", "sidebar_text": "#DDE8E6",
            "text": "#22363B", "muted": "#6C7B7E", "success": "#2D8A67",
            "danger": "#B4514B", "success_bg": "#E7F4ED", "danger_bg": "#F9E9E7",
            "header": "#F7F9F7"
        },
        "Esmeralda": {
            "primary": "#147D64", "primary_dark": "#0D5C4A", "accent": "#F08A5D",
            "background": "#EFF7F3", "surface": "#FFFFFF", "surface_alt": "#F4FAF7",
            "sidebar": "#183C36", "sidebar_active": "#147D64", "sidebar_text": "#DDEEE9",
            "text": "#203A35", "muted": "#68817A", "success": "#16805B",
            "danger": "#B94A48", "success_bg": "#E5F5ED", "danger_bg": "#FBEAEA",
            "header": "#F5FAF8"
        },
        "Atardecer": {
            "primary": "#B85C38", "primary_dark": "#8F4227", "accent": "#D9A441",
            "background": "#FBF4EC", "surface": "#FFFFFF", "surface_alt": "#FCF8F3",
            "sidebar": "#49352D", "sidebar_active": "#B85C38", "sidebar_text": "#F4E8DE",
            "text": "#3D302B", "muted": "#88756B", "success": "#4D8B61",
            "danger": "#B84B4B", "success_bg": "#EAF4EC", "danger_bg": "#FBEAEA",
            "header": "#FCF8F2"
        },
        "Violeta": {
            "primary": "#7057B5", "primary_dark": "#51408C", "accent": "#D978A7",
            "background": "#F5F1FA", "surface": "#FFFFFF", "surface_alt": "#F8F6FC",
            "sidebar": "#302842", "sidebar_active": "#7057B5", "sidebar_text": "#EAE3F4",
            "text": "#332C42", "muted": "#776E86", "success": "#4D916F",
            "danger": "#B64F69", "success_bg": "#E9F5EF", "danger_bg": "#FBEAF0",
            "header": "#F9F7FC"
        },
        "Azul profesional": {
            "primary": "#246BCE", "primary_dark": "#174C99", "accent": "#F28C28",
            "background": "#F1F5FB", "surface": "#FFFFFF", "surface_alt": "#F6F8FC",
            "sidebar": "#1D2E49", "sidebar_active": "#246BCE", "sidebar_text": "#DCE7F5",
            "text": "#26364A", "muted": "#6D7C90", "success": "#258A65",
            "danger": "#B54E4E", "success_bg": "#E7F5EE", "danger_bg": "#FBEAEA",
            "header": "#F6F8FC"
        },
        "Rosa moderno": {
            "primary": "#B44C7A", "primary_dark": "#853657", "accent": "#5D7BD5",
            "background": "#FAF1F6", "surface": "#FFFFFF", "surface_alt": "#FCF6F9",
            "sidebar": "#402A38", "sidebar_active": "#B44C7A", "sidebar_text": "#F2E2EB",
            "text": "#3B2D35", "muted": "#81727A", "success": "#3E8A68",
            "danger": "#B14B55", "success_bg": "#E8F5EE", "danger_bg": "#FBEAEC",
            "header": "#FCF7FA"
        },
    }

    # Operaciones del módulo de matrices: nombre → (usa A, usa B, ayuda).
    OPERACIONES_MATRIZ = {
        "Suma (A + B)": (True, True, "Suma entrada por entrada. A y B deben tener las mismas dimensiones."),
        "Resta (A - B)": (True, True, "Resta entrada por entrada. A y B deben tener las mismas dimensiones."),
        "Escalar (cA)": (True, False, "Multiplica A por el escalar c (campo junto al botón). Solo usa A."),
        "Multiplicación (A · B)": (True, True, "Producto fila por columna. Columnas de A = filas de B."),
        "Traspuesta (Aᵀ)": (True, False, "Convierte las filas de A en columnas. Solo usa A."),
        "Traspuesta (Bᵀ)": (False, True, "Convierte las filas de B en columnas. Solo usa B."),
        "Traspuesta del producto (A · B)ᵀ": (True, True, "Calcula A·B y lo traspone; comprueba (A·B)ᵀ = BᵀAᵀ."),
        "Inversa por adjunta (A⁻¹)": (True, False, "A⁻¹ = adj(A)/det(A). A debe ser cuadrada con det ≠ 0."),
        "Inversa por Gauss-Jordan (A⁻¹)": (True, False, "Reduce [A | I] hasta [I | A⁻¹]. A debe ser cuadrada con det ≠ 0."),
        "Determinante por cofactores (det A)": (True, False, "Desarrollo de Laplace por la fila con más ceros. A cuadrada."),
        "Determinante por reducción de filas (det A)": (True, False, "Triangulariza A y multiplica la diagonal. A cuadrada."),
        "Determinante por Sarrus (det A)": (True, False, "Diagonales de una matriz 3×3. A debe ser 3×3."),
        "Regla de Cramer (Ax = b)": (True, True, "Resuelve Ax = b con determinantes; b es la primera columna de B. A n×n, B con n filas."),
        "Aᵀ − A·B": (True, True, "Calcula la traspuesta de A menos el producto A·B."),
        "A·B − Bᵀ": (True, True, "Calcula A·B menos la traspuesta de B."),
        "(A − 5/3 B) · C": (True, True, "Resta A − (5/3)B y multiplica el resultado por C."),
        "A · (B − 1/2 C)": (True, True, "Resta B − (1/2)C y multiplica A por el resultado."),
        "Forma escalonada reducida (RREF)": (True, False, "Reduce la matriz A sin tratar ninguna columna como términos independientes."),
        "Clasificar forma escalonada": (True, False, "Clasifica las matrices del ejercicio como escalonadas o escalonadas reducidas."),
        "Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ)": (True, True, "Comprueba la propiedad de escalar y trasponer suma de matrices."),
        "Verificar det(AB)=det(A)det(B)": (True, True, "Calcula det(A), det(B) y det(AB) y compara ambos lados."),
    }

    # Botones por grupo: (título, [(nombre de la operación, texto del botón), ...]).
    GRUPOS_MATRIZ = [
        ("Básicas", [("Suma (A + B)", "A + B"), ("Resta (A - B)", "A − B"),
                     ("Escalar (cA)", "c · A"), ("Multiplicación (A · B)", "A · B")]),
        ("Traspuesta", [("Traspuesta (Aᵀ)", "Aᵀ"), ("Traspuesta (Bᵀ)", "Bᵀ"),
                        ("Traspuesta del producto (A · B)ᵀ", "(A·B)ᵀ")]),
        ("Inversa A⁻¹", [("Inversa por adjunta (A⁻¹)", "Adjunta"),
                         ("Inversa por Gauss-Jordan (A⁻¹)", "Gauss-Jordan")]),
        ("Determinante", [("Determinante por cofactores (det A)", "Cofactores"),
                          ("Determinante por reducción de filas (det A)", "Reducción"),
                          ("Determinante por Sarrus (det A)", "Sarrus")]),
        ("Sistema Ax = b", [("Regla de Cramer (Ax = b)", "Cramer")]),
        ("Operaciones del examen", [("Aᵀ − A·B", "Aᵀ − AB"), ("A·B − Bᵀ", "AB − Bᵀ"), ("(A − 5/3 B) · C", "(A−5/3B)C"), ("A · (B − 1/2 C)", "A(B−1/2C)"), ("Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ)", "Propiedad r"), ("Verificar det(AB)=det(A)det(B)", "det(AB)")]),
        ("RREF y clasificación", [("Forma escalonada reducida (RREF)", "RREF"), ("Clasificar forma escalonada", "Clasificar")]),
    ]

    # Valores iniciales; se reemplazan por la paleta guardada en disco.
    TEAL = "#2E7778"
    TEAL_DARK = "#1F5558"
    CORAL = "#E87B70"
    BACKGROUND = "#EEF3F1"
    WHITE = "#FFFFFF"
    DARK = "#22363B"
    MUTED = "#6C7B7E"
    GREEN = "#2D8A67"
    RED = "#B4514B"
    LIGHT_GREEN = "#E7F4ED"
    LIGHT_RED = "#F9E9E7"

    def __init__(self, root):
        self.root = root
        self.root.title("Estudio de Álgebra Lineal")
        self.root.geometry("1260x780")
        self.root.minsize(1100, 680)
        self.root.configure(bg=self.BACKGROUND)

        self.numero_ecuaciones = tk.IntVar(value=3)
        self.numero_variables = tk.IntVar(value=3)
        self.dimension_vector = tk.IntVar(value=3)
        self.cantidad_vectores = tk.IntVar(value=2)
        self.filas_a = tk.IntVar(value=2)
        self.columnas_a = tk.IntVar(value=2)
        self.filas_b = tk.IntVar(value=2)
        self.columnas_b = tk.IntVar(value=2)
        self.operacion_matriz = tk.StringVar(value="")  # operación activa (resaltada)
        self.escalar_matriz = tk.StringVar(value="2")
        self.ayuda_matrices = tk.StringVar(value="")
        self.botones_operacion = {}
        self.propiedad_seleccionada = tk.StringVar(value="1. Conmutatividad: A + B = B + A")
        self.filas_propiedad = tk.IntVar(value=2)
        self.columnas_propiedad = tk.IntVar(value=2)
        self.escalar = tk.StringVar(value="2")
        self.escalar_r = tk.StringVar(value="2")
        self.escalar_s = tk.StringVar(value="3")
        self.escalar_c = tk.StringVar(value="2")
        self.vector_entries = []
        self.vector_b_entries = []
        self.generador_entries = []
        self.matriz_a_entries = []
        self.matriz_b_entries = []
        self.matriz_entries = []
        self.matriz_mv_entries = []
        self.vector_u_mv_entries = []
        self.vector_v_mv_entries = []
        self.prop_a_entries = []
        self.prop_b_entries = []
        self.prop_c_entries = []
        self.prop_u_entries = []
        self.prop_v_entries = []
        self.ultimo_resultado = None
        self.ultimo_analisis = None
        # Matrices: A y B quedan de solo lectura al fijarlas; los resultados van a R1–R7.
        self.ultimo_resultado_matriz = None
        self.ultima_expresion = None
        self.expresion_a = "A"
        self.expresion_b = "B"
        self.base_matrices = MatricesBase()
        self.pila_resultados = PilaResultados()
        self.constructor = ConstructorExpresion()
        self.borrador = None  # (matriz, expresión) que «Guardar resultado» enviaría a la pila
        self.botones_token = {}
        self.botones_eliminar = []
        self.spinboxes_dimension = []
        self.texto_expresion = tk.StringVar(value="")
        self.texto_guia = tk.StringVar(value="")
        self.texto_memoria = tk.StringVar(value="")
        self.filas_mv = tk.IntVar(value=3)
        self.columnas_mv = tk.IntVar(value=3)
        self.vista_actual = "entrada"
        self.tema_actual = "Océano"
        self.botones_sidebar = {}
        self.sidebar_expandida = False
        self.ancho_sidebar_colapsada = 235
        self.ancho_sidebar_expandida = 365
        self.entradas_navegables = []
        self.text_widgets = []
        self.cargar_tema_guardado()

        self.configurar_estilos()
        self.construir_interfaz()
        self.generar_matriz()

    def configurar_estilos(self):
        """Configura los estilos visuales de los componentes de la interfaz.
        Utiliza la paleta activa para mantener una apariencia coherente.
        """
        estilo = ttk.Style(self.root)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure("TFrame", background=self.BACKGROUND)
        estilo.configure("Card.TFrame", background=self.WHITE)
        estilo.configure("Matrix.TFrame", background=self.SURFACE_ALT)
        estilo.configure("MatrixCell.TLabel", background=self.WHITE, foreground=self.DARK,
                         font=("Cambria Math", 11, "bold"), relief="solid", borderwidth=1)
        estilo.configure("MatrixSeparator.TLabel", background=self.SURFACE_ALT, foreground=self.DARK)
        estilo.configure("AnalysisStep.TFrame", background=self.WHITE, relief="solid", borderwidth=1)
        estilo.configure("AnalysisStepTitle.TLabel", background=self.WHITE, foreground=self.TEAL_DARK,
                         font=("Segoe UI", 11, "bold"))
        estilo.configure("AnalysisBody.TLabel", background=self.WHITE, foreground=self.DARK,
                         font=("Segoe UI", 10))
        estilo.configure("Sidebar.TFrame", background=self.SIDEBAR)
        estilo.configure("Sidebar.TLabel", background=self.SIDEBAR, foreground=self.SIDEBAR_TEXT)
        estilo.configure("SidebarTitle.TLabel", background=self.SIDEBAR, foreground=self.WHITE, font=("Segoe UI", 15, "bold"))
        estilo.configure("Top.TFrame", background=self.HEADER)
        estilo.configure("PageTitle.TLabel", background=self.BACKGROUND, foreground=self.DARK, font=("Georgia", 25, "bold"))
        estilo.configure("PageSubtitle.TLabel", background=self.BACKGROUND, foreground=self.MUTED, font=("Segoe UI", 10))
        estilo.configure("CardTitle.TLabel", background=self.WHITE, foreground=self.DARK, font=("Segoe UI", 14, "bold"))
        estilo.configure("CardSubtitle.TLabel", background=self.WHITE, foreground=self.MUTED, font=("Segoe UI", 9))
        # Subtítulos de ventanas que NO deben aparecer sobre una franja blanca.
        estilo.configure("ProcessSubtitle.TLabel", background=self.BACKGROUND, foreground=self.MUTED, font=("Segoe UI", 10))
        estilo.configure("SectionTitle.TLabel", background=self.WHITE, foreground=self.DARK, font=("Segoe UI", 12, "bold"))
        estilo.configure("Operation.TLabel", background=self.WHITE, foreground=self.TEAL_DARK, font=("Consolas", 11, "bold"))
        # Tira de la expresión armada (legible, con ᵀ y ⁻¹ bien formados) y su texto de ayuda.
        estilo.configure("Expr.TLabel", background=self.WHITE, foreground=self.DARK, font=("Cambria Math", 13, "bold"))
        estilo.configure("ExprAyuda.TLabel", background=self.WHITE, foreground=self.MUTED, font=("Segoe UI", 10))
        estilo.configure("MetricValue.TLabel", background=self.WHITE, foreground=self.DARK, font=("Segoe UI", 12, "bold"))
        estilo.configure("Status.TLabel", background=self.LIGHT_GREEN, foreground=self.GREEN, font=("Segoe UI", 11, "bold"))
        estilo.configure("StatusBad.TLabel", background=self.LIGHT_RED, foreground=self.RED, font=("Segoe UI", 11, "bold"))
        estilo.configure("SuccessIcon.TLabel", background=self.LIGHT_GREEN, foreground=self.GREEN, font=("Segoe UI", 28, "bold"))
        estilo.configure("InfoIcon.TLabel", background=self.WHITE, foreground=self.TEAL, font=("Segoe UI", 28, "bold"))
        estilo.configure("DangerIcon.TLabel", background=self.LIGHT_RED, foreground=self.RED, font=("Segoe UI", 28, "bold"))
        estilo.configure("Footer.TLabel", background=self.BACKGROUND, foreground=self.MUTED, font=("Segoe UI", 9))
        estilo.configure("Accent.TButton", background=self.TEAL, foreground="white", font=("Segoe UI", 10, "bold"), padding=(15, 9))
        # Deshabilitado = apagado (fondo neutro y texto gris), para no confundirlo con un botón activo.
        estilo.map("Accent.TButton", background=[("disabled", self.BACKGROUND), ("active", self.TEAL_DARK), ("pressed", self.TEAL_DARK)],
                   foreground=[("disabled", self.MUTED)])
        estilo.configure("Coral.TButton", background=self.CORAL, foreground="white", font=("Segoe UI", 10, "bold"), padding=(15, 9))
        estilo.map("Coral.TButton", background=[("disabled", self.BACKGROUND), ("active", self.CORAL_DARK), ("pressed", self.CORAL_DARK)],
                   foreground=[("disabled", self.MUTED)])
        # Botones de operación (módulo de matrices): claros por defecto, rellenos cuando están activos.
        estilo.configure("Op.TButton", background=self.SURFACE_ALT, foreground=self.TEAL_DARK, font=("Segoe UI", 10, "bold"),
                         padding=(8, 6), bordercolor=self.TEAL, lightcolor=self.SURFACE_ALT, darkcolor=self.SURFACE_ALT)
        estilo.map("Op.TButton", background=[("disabled", self.BACKGROUND), ("active", self.LIGHT_GREEN)],
                   foreground=[("disabled", self.MUTED)], bordercolor=[("disabled", self.BACKGROUND)])
        # Variante compacta para las filas de muchos botones (constructor de expresiones).
        estilo.configure("Slot.TButton", background=self.SURFACE_ALT, foreground=self.TEAL_DARK, font=("Segoe UI", 10, "bold"),
                         padding=(2, 5), bordercolor=self.TEAL, lightcolor=self.SURFACE_ALT, darkcolor=self.SURFACE_ALT)
        estilo.map("Slot.TButton", background=[("disabled", self.BACKGROUND), ("active", self.LIGHT_GREEN)],
                   foreground=[("disabled", self.MUTED)], bordercolor=[("disabled", self.BACKGROUND)])
        # Símbolos matemáticos (+ − · ᵀ ⁻¹ ( ) ⌫): más grandes para que se lean, también deshabilitados.
        estilo.configure("Sym.TButton", background=self.SURFACE_ALT, foreground=self.TEAL_DARK, font=("Segoe UI", 18, "bold"),
                         padding=(2, 0), bordercolor=self.TEAL, lightcolor=self.SURFACE_ALT, darkcolor=self.SURFACE_ALT)
        estilo.map("Sym.TButton", background=[("disabled", self.BACKGROUND), ("active", self.LIGHT_GREEN)],
                   foreground=[("disabled", "#9AA6A8")], bordercolor=[("disabled", self.BACKGROUND)])
        # Botón fantasma para acciones secundarias/destructivas pequeñas (✕): sin relleno hasta el hover.
        estilo.configure("Ghost.TButton", background=self.WHITE, foreground=self.MUTED, font=("Segoe UI", 10),
                         padding=(4, 2), borderwidth=0, bordercolor=self.WHITE, lightcolor=self.WHITE, darkcolor=self.WHITE)
        estilo.map("Ghost.TButton", background=[("active", self.LIGHT_RED), ("pressed", self.LIGHT_RED)],
                   foreground=[("disabled", "#C3CBCD"), ("active", self.RED), ("pressed", self.RED)],
                   bordercolor=[("active", self.LIGHT_RED)])
        estilo.configure("OpActive.TButton", background=self.TEAL, foreground="white", font=("Segoe UI", 10, "bold"),
                         padding=(8, 6), bordercolor=self.TEAL_DARK)
        estilo.map("OpActive.TButton", background=[("active", self.TEAL_DARK), ("pressed", self.TEAL_DARK)])
        estilo.configure("Sidebar.TButton", background=self.SIDEBAR, foreground=self.SIDEBAR_TEXT, font=("Segoe UI", 10), padding=(14, 7), anchor="w", borderwidth=0)
        estilo.map("Sidebar.TButton", background=[("active", self.SIDEBAR_ACTIVE), ("pressed", self.SIDEBAR_ACTIVE)], foreground=[("active", self.WHITE), ("pressed", self.WHITE)])
        estilo.configure("SidebarActive.TButton", background=self.SIDEBAR_ACTIVE, foreground=self.WHITE, font=("Segoe UI", 10, "bold"), padding=(14, 7), anchor="w", borderwidth=0)
        estilo.map("SidebarActive.TButton", background=[("active", self.TEAL_DARK), ("pressed", self.TEAL_DARK)], foreground=[("active", self.WHITE)])
        estilo.configure("Header.TLabel", background=self.HEADER, foreground=self.DARK, font=("Georgia", 23, "bold"))
        estilo.configure("HeaderSub.TLabel", background=self.HEADER, foreground=self.MUTED, font=("Segoe UI", 10))
        estilo.configure("TSpinbox", padding=5)
        estilo.configure("TEntry", padding=7, fieldbackground=self.WHITE, foreground=self.DARK)
        self.root.configure(bg=self.BACKGROUND)

    def cargar_tema_guardado(self):
        """Carga el tema guardado; si no existe, usa Océano."""
        archivo = Path(__file__).resolve().parent.parent / "tema_interfaz.json"
        try:
            datos = json.loads(archivo.read_text(encoding="utf-8"))
            nombre = datos.get("tema", "Océano")
            if nombre in self.TEMAS:
                self.tema_actual = nombre
            elif isinstance(datos.get("colores"), dict):
                self.TEMAS["Personalizado"] = datos["colores"]
                self.tema_actual = "Personalizado"
        except (OSError, json.JSONDecodeError, TypeError):
            self.tema_actual = "Océano"
        self.aplicar_paleta(self.TEMAS[self.tema_actual])

    def aplicar_paleta(self, paleta):
        """Actualiza los colores centrales de toda la aplicación sin cambiar su estructura."""
        self.TEAL = paleta["primary"]
        self.TEAL_DARK = paleta["primary_dark"]
        self.CORAL = paleta["accent"]
        self.BACKGROUND = paleta["background"]
        self.WHITE = paleta["surface"]
        self.SURFACE_ALT = paleta["surface_alt"]
        self.SIDEBAR = paleta["sidebar"]
        self.SIDEBAR_ACTIVE = paleta["sidebar_active"]
        self.SIDEBAR_TEXT = paleta["sidebar_text"]
        self.DARK = paleta["text"]
        self.MUTED = paleta["muted"]
        self.GREEN = paleta["success"]
        self.RED = paleta["danger"]
        self.LIGHT_GREEN = paleta["success_bg"]
        self.LIGHT_RED = paleta["danger_bg"]
        self.HEADER = paleta["header"]
        self.CORAL_DARK = paleta.get("accent_dark", self.TEAL_DARK)
        self._asegurar_legibilidad()

    def _asegurar_legibilidad(self):
        """Oscurece lo justo los colores que no llegan a contraste AA (4.5:1) con su fondo.

        Los temas que ya son legibles no cambian; el resto (y los personalizados) se ajustan
        sin perder su tono: texto gris, botones de acento con texto blanco y mensajes de estado.
        """
        self.MUTED = asegurar_contraste(self.MUTED, (self.WHITE, self.BACKGROUND, self.SURFACE_ALT))
        self.CORAL = asegurar_contraste(self.CORAL, "#FFFFFF")
        self.TEAL = asegurar_contraste(self.TEAL, "#FFFFFF")
        self.CORAL_DARK = asegurar_contraste(self.CORAL_DARK, "#FFFFFF")
        self.GREEN = asegurar_contraste(self.GREEN, self.LIGHT_GREEN)
        self.RED = asegurar_contraste(self.RED, self.LIGHT_RED)

    def guardar_tema(self, nombre, paleta=None):
        """Guarda la preferencia para que se conserve al volver a abrir PyCharm."""
        archivo = Path(__file__).resolve().parent.parent / "tema_interfaz.json"
        datos = {"tema": nombre}
        if paleta is not None:
            datos["colores"] = paleta
        try:
            archivo.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass

    def aplicar_tema(self, nombre, paleta=None):
        """Aplica un tema, actualiza estilos y refresca colores de widgets existentes."""
        if paleta is None:
            paleta = self.TEMAS[nombre]
        self.aplicar_paleta(paleta)
        self.tema_actual = nombre
        self.configurar_estilos()
        self.root.configure(bg=self.BACKGROUND)
        for widget in self.text_widgets:
            try:
                widget.configure(bg=self.SURFACE_ALT, fg=self.DARK, insertbackground=self.DARK)
            except tk.TclError:
                pass
        self.marcar_sidebar_activa(self.vista_actual)
        self.guardar_tema(nombre, None if nombre in self.TEMAS and nombre != "Personalizado" else paleta)

    def abrir_personalizacion_colores(self):
        """Ventana completa de personalización con botones coloreados y desplazamiento."""
        ventana = tk.Toplevel(self.root)
        ventana.title("Tema y colores")
        ventana.geometry("780x720")
        ventana.minsize(700, 620)
        ventana.transient(self.root)
        ventana.grab_set()
        ventana.configure(bg=self.BACKGROUND)

        encabezado = ttk.Frame(ventana, padding=(28, 22, 28, 12), style="Top.TFrame")
        encabezado.pack(fill="x")
        ttk.Label(
            encabezado, text="Personaliza tu estudio",
            style="Header.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            encabezado,
            text="Selecciona una combinación prediseñada o modifica los colores principales de la aplicación.",
            style="HeaderSub.TLabel", wraplength=680
        ).pack(anchor="w", pady=(4, 0))

        # Área desplazable para que ningún control quede fuera de la pantalla.
        contenedor = ttk.Frame(ventana)
        contenedor.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        canvas = tk.Canvas(
            contenedor, bg=self.BACKGROUND, highlightthickness=0, bd=0
        )
        barra = ttk.Scrollbar(
            contenedor, orient="vertical", command=canvas.yview
        )
        interior = ttk.Frame(canvas, style="TFrame")
        interior.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        ventana_canvas = canvas.create_window(
            (0, 0), window=interior, anchor="nw"
        )
        canvas.configure(yscrollcommand=barra.set)
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(ventana_canvas, width=e.width)
        )
        canvas.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        def rueda(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", rueda)

        pred = ttk.Frame(interior, style="Card.TFrame", padding=18)
        pred.pack(fill="x", pady=(0, 12))
        ttk.Label(
            pred, text="Combinaciones prediseñadas",
            style="SectionTitle.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            pred,
            text="Cada botón utiliza el color principal real de la combinación.",
            style="CardSubtitle.TLabel"
        ).pack(anchor="w", pady=(3, 12))

        botones = ttk.Frame(pred, style="Card.TFrame")
        botones.pack(fill="x")
        for i, (nombre, paleta) in enumerate(self.TEMAS.items()):
            if nombre == "Personalizado":
                continue
            color = paleta["primary"]
            boton = tk.Button(
                botones,
                text=nombre,
                bg=color,
                fg="white",
                activebackground=paleta["primary_dark"],
                activeforeground="white",
                relief="flat",
                bd=0,
                font=("Segoe UI", 10, "bold"),
                padx=14, pady=10,
                cursor="hand2",
                command=lambda n=nombre: self.aplicar_tema(n) or cerrar()
            )
            boton.grid(
                row=i // 2, column=i % 2, padx=5, pady=5, sticky="ew"
            )
        botones.columnconfigure(0, weight=1)
        botones.columnconfigure(1, weight=1)

        personalizado = ttk.Frame(interior, style="Card.TFrame", padding=18)
        personalizado.pack(fill="x", pady=(0, 12))
        ttk.Label(
            personalizado, text="Combinación personalizada",
            style="SectionTitle.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            personalizado,
            text="Pulsa cada botón para elegir un color. La muestra cambia inmediatamente.",
            style="CardSubtitle.TLabel"
        ).pack(anchor="w", pady=(3, 12))

        base = self.TEMAS.get(
            self.tema_actual, self.TEMAS["Océano"]
        ).copy()
        if self.tema_actual == "Personalizado" and hasattr(
            self, "paleta_personalizada"
        ):
            base = self.paleta_personalizada.copy()

        elecciones = [
            ("Fondo", "background"),
            ("Barra lateral", "sidebar"),
            ("Color principal", "primary"),
            ("Color de acento", "accent"),
        ]
        muestras = {}

        for fila, (texto, clave) in enumerate(elecciones):
            fila_frame = ttk.Frame(personalizado, style="Card.TFrame")
            fila_frame.pack(fill="x", pady=5)

            tk.Button(
                fila_frame,
                text=texto,
                bg=base[clave],
                fg="white" if clave != "background" else "#222222",
                activebackground=base[clave],
                relief="flat",
                bd=0,
                highlightthickness=0,
                font=("Segoe UI", 10, "bold"),
                width=22,
                padx=8, pady=7,
                command=lambda c=clave: elegir_color(c)
            ).pack(side="left")

            muestra = tk.Label(
                fila_frame,
                text=base[clave].upper(),
                bg=base[clave],
                fg="white" if clave != "background" else "#222222",
                relief="flat", bd=0, highlightthickness=0,
                width=16, padx=8, pady=7,
                font=("Consolas", 9, "bold")
            )
            muestra.pack(side="left", padx=12)
            muestras[clave] = (muestra, fila_frame.winfo_children()[0])

        def elegir_color(clave):
            """Permite seleccionar y actualizar un color de la paleta."""
            color = colorchooser.askcolor(
                title=f"Elegir {clave}",
                initialcolor=base[clave],
                parent=ventana
            )[1]
            if color:
                base[clave] = color
                muestra, boton = muestras[clave]
                oscuro = clave != "background"
                muestra.configure(
                    bg=color,
                    fg="white" if oscuro else "#222222",
                    text=color.upper()
                )
                boton.configure(
                    bg=color,
                    activebackground=color,
                    fg="white" if oscuro else "#222222"
                )

        def cerrar():
            """Cierra la ventana y elimina la asociación del desplazamiento."""
            try:
                canvas.unbind_all("<MouseWheel>")
            except tk.TclError:
                pass
            ventana.destroy()

        def guardar_personalizado():
            """Guarda y aplica la combinación de colores personalizada."""
            personalizado = base.copy()
            personalizado["primary_dark"] = base["sidebar"]
            personalizado["sidebar_active"] = base["primary"]
            personalizado["sidebar_text"] = "#F3F7F7"
            personalizado["text"] = "#243238"
            personalizado["muted"] = "#68777A"
            personalizado["success"] = "#2D8A67"
            personalizado["danger"] = "#B4514B"
            personalizado["success_bg"] = "#E7F4ED"
            personalizado["danger_bg"] = "#F9E9E7"
            personalizado["surface"] = "#FFFFFF"
            personalizado["surface_alt"] = "#F6F8F8"
            personalizado["header"] = base["background"]
            self.paleta_personalizada = personalizado.copy()
            self.TEMAS["Personalizado"] = personalizado
            self.aplicar_tema("Personalizado", personalizado)
            cerrar()

        botones_finales = ttk.Frame(interior, style="TFrame")
        botones_finales.pack(fill="x", pady=(0, 20))
        ttk.Button(
            botones_finales,
            text="Guardar combinación personalizada",
            style="Accent.TButton",
            command=guardar_personalizado
        ).pack(side="left")
        ttk.Button(
            botones_finales, text="Cerrar", command=cerrar
        ).pack(side="right")

        # Permite desplazar con la rueda solo mientras la ventana está abierta.
        canvas.focus_set()

    def configurar_entrada(self, entrada, mover_derecha=None, mover_izquierda=None, mover_arriba=None, mover_abajo=None):
        """Hace que un Entry se comporte como una casilla de calculadora.

        Al entrar se limpia el cero de ayuda y, al salir, una casilla vacía
        vuelve a mostrar 0. Las flechas llevan directamente a la casilla
        vecina, evitando depender de una lista global de entradas.
        """
        entrada._valor_inicial = "0"
        entrada.bind("<FocusIn>", lambda e, w=entrada: self._limpiar_cero(w), add="+")
        entrada.bind("<FocusOut>", lambda e, w=entrada: self._restaurar_cero(w), add="+")
        entrada.bind("<Right>", lambda e, w=mover_derecha: self._mover_foco_especifico(w))
        entrada.bind("<Left>", lambda e, w=mover_izquierda: self._mover_foco_especifico(w))
        entrada.bind("<Up>", lambda e, w=mover_arriba: self._mover_foco_especifico(w))
        entrada.bind("<Down>", lambda e, w=mover_abajo: self._mover_foco_especifico(w))
        entrada.bind("<Return>", lambda e, w=mover_derecha: self._mover_foco_especifico(w))

    def _limpiar_cero(self, entrada):
        """Elimina el cero inicial cuando el usuario comienza a escribir.
        Recibe un campo de entrada y lo modifica solo si contiene exactamente 0.
        """
        if entrada.get().strip() == "0":
            entrada.delete(0, "end")

    def _restaurar_cero(self, entrada):
        """Restablece el cero cuando una casilla queda vacía."""
        if not entrada.get().strip():
            entrada.insert(0, "0")

    def _mover_foco_especifico(self, destino):
        """Mueve el foco del teclado a otra casilla de entrada."""
        if destino is not None:
            destino.focus_set()
            destino.icursor("end")
        return "break"

    def preparar_navegacion(self, entradas):
        """Registra una cuadrícula de Entry con navegación por teclado.

        Las flechas izquierda/derecha recorren la fila; arriba/abajo
        conservan la columna cuando existe en la fila vecina. Esto funciona
        de forma independiente para cada matriz o grupo de vectores.
        """
        if not entradas:
            self.entradas_navegables = []
            return

        # Normalizamos una lista simple a una sola fila.
        if not isinstance(entradas[0], list):
            entradas = [list(entradas)]

        self.entradas_navegables = [e for fila in entradas for e in fila]
        for i, fila in enumerate(entradas):
            for j, entrada in enumerate(fila):
                izquierda = fila[j - 1] if j > 0 else None
                derecha = fila[j + 1] if j + 1 < len(fila) else None
                arriba = entradas[i - 1][j] if i > 0 and j < len(entradas[i - 1]) else None
                abajo = entradas[i + 1][j] if i + 1 < len(entradas) and j < len(entradas[i + 1]) else None
                self.configurar_entrada(entrada, derecha, izquierda, arriba, abajo)

    def marcar_sidebar_activa(self, nombre):
        """Resalta claramente la sección activa en la barra lateral."""
        if not self.botones_sidebar:
            return
        for clave, boton in self.botones_sidebar.items():
            boton.configure(style="SidebarActive.TButton" if clave == nombre else "Sidebar.TButton")

    def construir_interfaz(self):
        """Construye la estructura principal de la ventana.
        Organiza la barra lateral, el encabezado y las vistas de la calculadora.
        """
        self.contenedor = ttk.Frame(self.root)
        self.contenedor.pack(fill="both", expand=True)

        self.construir_sidebar()

        self.area = ttk.Frame(self.contenedor)
        self.area.pack(side="left", fill="both", expand=True)

        self.construir_header()

        self.contenido = ttk.Frame(self.area, padding=(24, 10, 24, 10))
        self.contenido.pack(fill="both", expand=True)

        self.construir_vista_entrada()
        self.construir_vista_proceso()
        self.construir_vista_resultados()
        self.construir_vista_vectores()
        self.construir_vista_matrices()
        self.construir_vista_matriz_vector()
        self.construir_vista_propiedades()
        self.lu = VistaLU(self)
        self.vista_lu = self.lu.marco
        self.metodos_numericos = VistaMetodosNumericos(self)
        self.vista_metodos_numericos = self.metodos_numericos.marco
        self.mostrar_vista("entrada")

        ttk.Label(
            self.area,
            text="Programa 7 • Álgebra Lineal (MTM0120) • Grupo 4",
            style="Footer.TLabel",
        ).pack(fill="x", padx=24, pady=(0, 8))

    def ampliar_sidebar(self):
        """Amplía una sola vez la barra lateral para mostrar completos los nombres."""
        if self.sidebar_expandida:
            return
        self.sidebar_expandida = True
        self.sidebar.configure(width=self.ancho_sidebar_expandida)
        self.sidebar.pack_propagate(False)
        # La opción de expansión desaparece después de utilizarse; no se crea
        # un segundo control de contracción para mantener la interfaz sencilla.
        if hasattr(self, "boton_ampliar_sidebar"):
            self.boton_ampliar_sidebar.destroy()

    def construir_sidebar(self):
        """Crea la barra lateral con las opciones de navegación."""
        self.sidebar = ttk.Frame(self.contenedor, width=self.ancho_sidebar_colapsada, style="Sidebar.TFrame", padding=(16, 20))
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ttk.Label(self.sidebar, text="ESTUDIO", style="Sidebar.TLabel", font=("Segoe UI", 9, "bold" )).pack(anchor="w", pady=(0, 2))
        self.etiqueta_acceso_cargador = ttk.Label(
            self.sidebar, text="Álgebra Lineal", style="SidebarTitle.TLabel"
        )
        self.etiqueta_acceso_cargador.pack(anchor="w", pady=(0, 12))
        self.etiqueta_acceso_cargador.bind(
            "<Button-1>", lambda _evento: self.abrir_cargador_ejercicios()
        )

        self.boton_ampliar_sidebar = ttk.Button(
            self.sidebar, text="»  Ampliar menú", style="Sidebar.TButton",
            command=self.ampliar_sidebar
        )
        self.boton_ampliar_sidebar.pack(fill="x", pady=(0, 16))

        self.boton_entrada = ttk.Button(self.sidebar, text="▦   Entrada de Matriz", style="Sidebar.TButton", command=lambda: self.mostrar_vista("entrada"))
        self.boton_entrada.pack(fill="x", pady=3)
        self.botones_sidebar["entrada"] = self.boton_entrada

        self.boton_proceso = ttk.Button(self.sidebar, text="∑   Proceso Gaussiano", style="Sidebar.TButton", command=self.abrir_proceso)
        self.boton_proceso.pack(fill="x", pady=3)
        self.botones_sidebar["proceso"] = self.boton_proceso

        self.boton_jordan = ttk.Button(self.sidebar, text="≡   Proceso Gauss-Jordan", style="Sidebar.TButton", command=self.abrir_proceso_jordan)
        self.boton_jordan.pack(fill="x", pady=3)
        self.botones_sidebar["jordan"] = self.boton_jordan

        self.boton_vectores = ttk.Button(
            self.sidebar, text="→   Operaciones de Vectores", style="Sidebar.TButton",
            command=lambda: self.mostrar_vista("vectores")
        )
        self.boton_vectores.pack(fill="x", pady=3)
        self.botones_sidebar["vectores"] = self.boton_vectores

        self.boton_matrices = ttk.Button(
            self.sidebar, text="▦   Operaciones Matriciales", style="Sidebar.TButton",
            command=lambda: self.mostrar_vista("matrices")
        )
        self.boton_matrices.pack(fill="x", pady=3)
        self.botones_sidebar["matrices"] = self.boton_matrices

        self.boton_matriz_vector = ttk.Button(
            self.sidebar, text="A·v   Matriz por Vector", style="Sidebar.TButton",
            command=lambda: self.mostrar_vista("matriz_vector")
        )
        self.boton_matriz_vector.pack(fill="x", pady=3)
        self.botones_sidebar["matriz_vector"] = self.boton_matriz_vector

        self.boton_propiedades = ttk.Button(
            self.sidebar, text="∷   Propiedades y Dependencias", style="Sidebar.TButton",
            command=lambda: self.mostrar_vista("propiedades")
        )
        self.boton_propiedades.pack(fill="x", pady=3)
        self.botones_sidebar["propiedades"] = self.boton_propiedades

        self.boton_lu = ttk.Button(
            self.sidebar, text="LU   Factorización LU", style="Sidebar.TButton",
            command=lambda: self.mostrar_vista("lu")
        )
        self.boton_lu.pack(fill="x", pady=3)
        self.botones_sidebar["lu"] = self.boton_lu

        self.boton_metodos = ttk.Button(
            self.sidebar,
            text="∑   Métodos Numéricos",
            style="Sidebar.TButton",
            command=lambda: self.mostrar_vista("metodos_numericos")
        )

        self.boton_metodos.pack(fill="x", pady=3)
        self.botones_sidebar["metodos_numericos"] = self.boton_metodos

        self.boton_resultados = ttk.Button(self.sidebar, text="✓   Análisis de Resultados", style="Sidebar.TButton", command=lambda: self.mostrar_vista("resultados"))
        self.boton_resultados.pack(fill="x", pady=3)
        self.botones_sidebar["resultados"] = self.boton_resultados

        ttk.Separator(self.sidebar).pack(fill="x", pady=22)

        ttk.Label(self.sidebar, text="PROGRAMA 7", style="Sidebar.TLabel", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        ttk.Label(self.sidebar, text="Álgebra Vectorial y Matricial", style="Sidebar.TLabel").pack(anchor="w", pady=(4, 14))

        ttk.Button(self.sidebar, text="?   Información del grupo", style="Sidebar.TButton", command=self.mostrar_info).pack(fill="x", pady=3)
        ttk.Button(self.sidebar, text="●   Tema y colores", style="Sidebar.TButton", command=self.abrir_personalizacion_colores).pack(fill="x", pady=3)

        ttk.Label(self.sidebar, text="\nUniversidad Americana\nFacultad de Ingeniería y Arquitectura", style="Sidebar.TLabel", justify="left").pack(side="bottom", anchor="w")

    def construir_header(self):
        """Construye el encabezado de la ventana principal."""
        header = ttk.Frame(self.area, padding=(24, 18), style="Top.TFrame")
        header.pack(fill="x")

        ttk.Label(header, text="Estudio de Álgebra Lineal", style="Header.TLabel").pack(anchor="w")
        ttk.Label(header, text="Operaciones Vectoriales y Matriciales  •  Programa 7  •  Grupo 4", style="HeaderSub.TLabel").pack(anchor="w", pady=(2, 0))

    def nueva_vista(self):
        """Prepara una vista nueva para mostrar su contenido."""
        marco = ttk.Frame(self.contenido)
        marco.place(relx=0, rely=0, relwidth=1, relheight=1)
        return marco

    def construir_vista_entrada(self):
        """Construye la vista para ingresar y resolver sistemas de ecuaciones."""
        self.vista_entrada = self.nueva_vista()
        self.vista_entrada.columnconfigure(0, weight=1)
        self.vista_entrada.columnconfigure(1, weight=1)
        self.vista_entrada.rowconfigure(1, weight=1)

        izquierda = ttk.Frame(self.vista_entrada)
        izquierda.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 10))
        izquierda.rowconfigure(1, weight=1)

        derecha = ttk.Frame(self.vista_entrada)
        derecha.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(10, 0))
        derecha.rowconfigure(1, weight=1)

        tarjeta_config = Tarjeta(izquierda, "Entrada del Sistema [ A | b ]", "Configure las dimensiones y escriba los coeficientes.")
        tarjeta_config.pack(fill="x", pady=(0, 10))

        config = ttk.Frame(tarjeta_config, style="Card.TFrame")
        config.pack(fill="x", pady=(16, 0))

        ttk.Label(config, text="Ecuaciones (m)", style="CardSubtitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(config, text="Variables (n)", style="CardSubtitle.TLabel").grid(row=0, column=2, sticky="w", padx=(25, 0))
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.numero_ecuaciones, width=7).grid(row=1, column=0, sticky="w", pady=(5, 0))
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.numero_variables, width=7).grid(row=1, column=2, sticky="w", padx=(25, 0), pady=(5, 0))
        ttk.Button(config, text="Generar matriz", style="Accent.TButton", command=self.generar_matriz).grid(row=1, column=4, padx=(25, 0), pady=(0, 0))

        self.tarjeta_matriz = Tarjeta(izquierda, "Matriz aumentada", "Los términos independientes se separan visualmente con |.")
        self.tarjeta_matriz.pack(fill="both", expand=True)
        self.marco_entries = ttk.Frame(self.tarjeta_matriz, style="Card.TFrame")
        self.marco_entries.pack(fill="both", expand=True, pady=(15, 0))

        ttk.Label(
            self.tarjeta_matriz,
            text="Puede ingresar enteros, decimales o fracciones (ej.: 3/4, -5/2).",
            style="CardSubtitle.TLabel",
        ).pack(anchor="w", pady=(8, 0))

        botones = ttk.Frame(self.tarjeta_matriz, style="Card.TFrame")
        botones.pack(fill="x", pady=(14, 0))
        ttk.Button(botones, text="Resolver con Gauss", style="Accent.TButton", command=self.resolver).pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(botones, text="Gauss-Jordan", style="Accent.TButton", command=self.resolver_jordan).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(botones, text="Ver Ax = b", style="Accent.TButton", command=self.mostrar_forma_matricial).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(botones, text="Limpiar", style="Coral.TButton", command=self.limpiar).pack(side="right", fill="x", expand=True, padx=(4, 0))

        self.tarjeta_resumen = Tarjeta(derecha, "Análisis y Proceso", "El resultado se organiza para que sea fácil de interpretar.")
        self.tarjeta_resumen.pack(fill="both", expand=True)

        self.resumen_contenido = ttk.Frame(self.tarjeta_resumen, style="Card.TFrame")
        self.resumen_contenido.pack(fill="both", expand=True, pady=(16, 0))

        self.construir_resumen_placeholder()

    def construir_resumen_placeholder(self):
        """Muestra el mensaje inicial cuando todavía no hay resultados."""
        for widget in self.resumen_contenido.winfo_children():
            widget.destroy()
        ttk.Label(self.resumen_contenido, text="Todavía no hay un resultado", style="SectionTitle.TLabel").pack(anchor="w", pady=(30, 5))
        ttk.Label(self.resumen_contenido, text="Ingrese una matriz y presione «Resolver Sistema».", style="CardSubtitle.TLabel").pack(anchor="w")

    def construir_vista_proceso(self):
        """Construye la vista destinada al procedimiento de eliminación."""
        self.vista_proceso = self.nueva_vista()
        tarjeta = Tarjeta(self.vista_proceso, "Proceso Gaussiano", "Vista general del proceso y acceso al recorrido paso a paso.")
        tarjeta.pack(fill="both", expand=True)

        marco = ttk.Frame(tarjeta, style="Card.TFrame")
        marco.pack(fill="both", expand=True, pady=(18, 0))
        marco.columnconfigure(0, weight=1)
        marco.columnconfigure(1, weight=1)
        marco.rowconfigure(1, weight=1)

        self.proceso_titulo = ttk.Label(marco, text="Primero resuelva un sistema", style="SectionTitle.TLabel")
        self.proceso_titulo.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        self.proceso_operacion = ttk.Label(marco, text="Aquí se mostrará la operación elemental aplicada.", style="Operation.TLabel", wraplength=900)
        self.proceso_operacion.grid(row=0, column=1, sticky="e", pady=(0, 12))

        matriz_box = ttk.Frame(marco, style="Matrix.TFrame", padding=20)
        matriz_box.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.proceso_texto = tk.Text(matriz_box, font=("Consolas", 12), bg=self.SURFACE_ALT, fg=self.DARK, relief="flat", state="disabled", insertbackground=self.DARK)
        self.proceso_texto.pack(fill="both", expand=True)
        self.text_widgets.append(self.proceso_texto)

        ttk.Button(marco, text="Ver proceso paso a paso", style="Accent.TButton", command=self.abrir_proceso).grid(row=2, column=0, columnspan=2, pady=(14, 0))

    def construir_vista_resultados(self):
        """Vista global de análisis, procedimiento y resultado final."""
        self.vista_resultados = self.nueva_vista()
        self.vista_resultados.columnconfigure(0, weight=1)
        self.vista_resultados.columnconfigure(1, weight=2)
        self.vista_resultados.rowconfigure(0, weight=1)

        izquierda = Tarjeta(
            self.vista_resultados,
            "Análisis de Resultados",
            "Aquí se explica qué se resolvió, qué tipo de ejercicio es y por qué se obtiene ese resultado."
        )
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        derecha = Tarjeta(
            self.vista_resultados,
            "Procedimiento",
            "Cada operación se muestra paso a paso con matrices y vectores visuales."
        )
        derecha.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        self.resultado_resumen = ttk.Frame(
            izquierda, style="Card.TFrame"
        )
        self.resultado_resumen.pack(fill="both", expand=True, pady=(14, 0))

        self.analisis_resumen = ttk.Frame(
            derecha, style="Card.TFrame"
        )
        self.analisis_resumen.pack(fill="both", expand=True, pady=(14, 0))

        self.mostrar_resultado_placeholder()

    def mostrar_resultado_placeholder(self):
        """Muestra los mensajes iniciales cuando no hay resultados ni procedimientos."""
        for widget in self.resultado_resumen.winfo_children():
            widget.destroy()
        ttk.Label(
            self.resultado_resumen,
            text="Sin datos",
            style="SectionTitle.TLabel"
        ).pack(anchor="w", pady=(30, 5))
        ttk.Label(
            self.resultado_resumen,
            text="Realice un ejercicio desde cualquiera de los módulos para ver aquí su análisis completo.",
            style="CardSubtitle.TLabel",
            wraplength=330,
        ).pack(anchor="w")

        for widget in self.analisis_resumen.winfo_children():
            widget.destroy()
        ttk.Label(
            self.analisis_resumen,
            text="Todavía no hay procedimiento.",
            style="CardSubtitle.TLabel"
        ).pack(anchor="w", pady=30)

    def _crear_area_desplazable(self, parent):
        """Crea un área vertical desplazable para procedimientos largos."""
        contenedor = ttk.Frame(parent, style="Card.TFrame")
        contenedor.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            contenedor, bg=self.WHITE, highlightthickness=0, bd=0
        )
        barra = ttk.Scrollbar(
            contenedor, orient="vertical", command=canvas.yview
        )
        interior = ttk.Frame(canvas, style="Card.TFrame")
        interior.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        ventana = canvas.create_window((0, 0), window=interior, anchor="nw")
        canvas.configure(yscrollcommand=barra.set)
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(ventana, width=e.width)
        )
        canvas.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        def rueda(event):
            """Desplaza verticalmente el contenido de la ventana de personalización."""
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        # El desplazamiento queda ligado al área que contiene el cursor,
        # evitando mover otras ventanas de la aplicación.
        def entrar(_event):
            """Activa el desplazamiento cuando el cursor entra al área."""
            canvas.bind_all("<MouseWheel>", rueda)

        def salir(_event):
            """Desactiva el desplazamiento al salir del área."""
            try:
                canvas.unbind_all("<MouseWheel>")
            except tk.TclError:
                pass

        canvas.bind("<Enter>", entrar)
        canvas.bind("<Leave>", salir)
        return interior

    def _agregar_seccion_analisis(self, parent, titulo, descripcion=None):
        """Crea una sección visual con título y descripción opcional."""
        tarjeta = ttk.Frame(
            parent, style="AnalysisStep.TFrame", padding=14
        )
        tarjeta.pack(fill="x", padx=4, pady=6)
        ttk.Label(
            tarjeta, text=titulo, style="AnalysisStepTitle.TLabel"
        ).pack(anchor="w")
        if descripcion:
            ttk.Label(
                tarjeta, text=descripcion, style="AnalysisBody.TLabel",
                wraplength=650
            ).pack(anchor="w", pady=(4, 8))
        return tarjeta

    def mostrar_analisis_completo(self, datos, ir_a_resultados=True):
        """Renderiza un procedimiento estructurado sin depender de texto monoespaciado."""
        self.ultimo_analisis = datos

        for widget in self.resultado_resumen.winfo_children():
            widget.destroy()
        for widget in self.analisis_resumen.winfo_children():
            widget.destroy()

        resumen = self.resultado_resumen
        ttk.Label(
            resumen, text=datos.get("tipo", "Ejercicio"),
            style="SectionTitle.TLabel"
        ).pack(anchor="w", pady=(8, 5))
        ttk.Label(
            resumen, text=datos.get("veredicto", ""),
            style="Status.TLabel" if datos.get("positivo", True) else "StatusBad.TLabel",
            padding=10, wraplength=330
        ).pack(anchor="w", pady=(4, 12))

        for etiqueta, valor in datos.get("metricas", []):
            fila = ttk.Frame(resumen, style="Card.TFrame")
            fila.pack(fill="x", pady=3)
            ttk.Label(
                fila, text=etiqueta, style="CardSubtitle.TLabel"
            ).pack(side="left")
            ttk.Label(
                fila, text=str(valor), style="MetricValue.TLabel"
            ).pack(side="right")

        if datos.get("explicacion"):
            marco = self._agregar_seccion_analisis(
                resumen, "¿Por qué?", datos["explicacion"]
            )
            marco.pack(fill="x", padx=0, pady=(18, 0))

        interior = self._crear_area_desplazable(self.analisis_resumen)
        for paso in datos.get("pasos_visuales", []):
            tarjeta = self._agregar_seccion_analisis(
                interior,
                paso.get("titulo", "Paso"),
                paso.get("descripcion")
            )

            if paso.get("matriz") is not None:
                matriz = crear_matriz_visual(
                    tarjeta,
                    paso["matriz"],
                    paso.get("numero_variables")
                )
                matriz.pack(anchor="center", pady=(6, 8))

            if paso.get("vector") is not None:
                vec = crear_vector_visual(
                    tarjeta, paso["vector"], paso.get("vector_titulo")
                )
                vec.pack(anchor="center", pady=(6, 8))

            if paso.get("ecuacion"):
                ttk.Label(
                    tarjeta,
                    text=paso["ecuacion"],
                    style="Operation.TLabel",
                    wraplength=650,
                ).pack(anchor="w", pady=(4, 4))

            if paso.get("nota"):
                ttk.Label(
                    tarjeta,
                    text=paso["nota"],
                    style="AnalysisBody.TLabel",
                    wraplength=650,
                ).pack(anchor="w", pady=(4, 2))

        # Los módulos que ya muestran su procedimiento en su propio panel
        # pasan ir_a_resultados=False para que el usuario no pierda la vista.
        if ir_a_resultados:
            self.mostrar_vista("resultados")

    def construir_vista_vectores(self):
        """Construye la vista de operaciones en R^n reutilizando el estilo visual existente."""
        self.vista_vectores = self.nueva_vista()
        self.vista_vectores.columnconfigure(0, weight=1)
        self.vista_vectores.columnconfigure(1, weight=1)
        self.vista_vectores.rowconfigure(1, weight=1)

        izquierda = Tarjeta(
            self.vista_vectores,
            "Operaciones con Vectores en Rⁿ",
            "Suma, resta, producto por escalar y combinación lineal."
        )
        izquierda.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 10))

        derecha = Tarjeta(
            self.vista_vectores,
            "Resultado Vectorial",
            "Los cálculos se muestran con fracciones exactas."
        )
        derecha.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(10, 0))

        config = ttk.Frame(izquierda, style="Card.TFrame")
        config.pack(fill="x", pady=(16, 5))
        ttk.Label(config, text="Dimensión n", style="CardSubtitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(config, text="Vectores generadores", style="CardSubtitle.TLabel").grid(row=0, column=2, sticky="w", padx=(20, 0))
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.dimension_vector, width=7).grid(row=1, column=0, pady=5, sticky="w")
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.cantidad_vectores, width=7).grid(row=1, column=2, padx=(20, 0), pady=5, sticky="w")
        ttk.Button(config, text="Generar", style="Accent.TButton", command=self.generar_vectores).grid(row=1, column=4, padx=(20, 0))

        self.marco_vectores = ttk.Frame(izquierda, style="Card.TFrame")
        self.marco_vectores.pack(fill="both", expand=True, pady=(10, 0))

        botones = ttk.Frame(izquierda, style="Card.TFrame")
        botones.pack(fill="x", pady=(14, 0))
        ttk.Button(botones, text="Suma A + B", style="Accent.TButton", command=lambda: self.operar_vector("suma")).pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(botones, text="Resta A - B", style="Accent.TButton", command=lambda: self.operar_vector("resta")).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(botones, text="Escalar A", style="Accent.TButton", command=lambda: self.operar_vector("escalar")).pack(side="left", fill="x", expand=True, padx=(4, 0))

        self.marco_resultado_vector = ttk.Frame(derecha, style="Card.TFrame")
        self.marco_resultado_vector.pack(fill="both", expand=True, pady=(16, 0))
        ttk.Button(
            derecha, text="Evaluar combinación lineal", style="Accent.TButton",
            command=self.evaluar_combinacion
        ).pack(anchor="w", pady=(14, 0))
        ttk.Button(
            derecha, text="Analizar dependencia lineal", style="Coral.TButton",
            command=self.evaluar_dependencia_lineal
        ).pack(anchor="w", pady=(8, 0))
        self.generar_vectores()

    def generar_vectores(self):
        """Genera las casillas para vectores según n; equivale a definir los elementos de R^n."""
        try:
            n = int(self.dimension_vector.get())
            k = int(self.cantidad_vectores.get())
            if not 1 <= n <= 8 or not 1 <= k <= 8:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Datos inválidos", "Use dimensiones entre 1 y 8.")
            return

        for widget in self.marco_vectores.winfo_children():
            widget.destroy()
        self.generador_entries = []
        self.vector_entries = []
        self.vector_b_entries = []

        ttk.Label(self.marco_vectores, text="Vectores generadores", style="SectionTitle.TLabel").grid(row=0, column=0, columnspan=n+1, sticky="w", pady=(0, 8))
        for j in range(n):
            ttk.Label(self.marco_vectores, text=self.subindice("v", j+1) if j < k else "", style="CardSubtitle.TLabel").grid(row=1, column=j+1, padx=4)

        # Cada columna representa un vector v_j y cada fila una componente.
        for j in range(k):
            ttk.Label(self.marco_vectores, text=self.subindice("v", j+1), style="CardSubtitle.TLabel").grid(row=j+2, column=0, sticky="w")
            fila = []
            for i in range(n):
                e = ttk.Entry(self.marco_vectores, width=7, justify="center")
                e.insert(0, "0")
                e.grid(row=j+2, column=i+1, padx=3, pady=3)
                fila.append(e)
            self.generador_entries.append(fila)

        ttk.Label(self.marco_vectores, text="Vector A", style="SectionTitle.TLabel").grid(row=k+3, column=0, sticky="w", pady=(14, 5))
        for i in range(n):
            e = ttk.Entry(self.marco_vectores, width=7, justify="center")
            e.insert(0, "0")
            e.grid(row=k+3, column=i+1, padx=3, pady=(14, 5))
            self.vector_entries.append(e)

        ttk.Label(self.marco_vectores, text="Vector B (para A+B/A-B)", style="SectionTitle.TLabel").grid(row=k+4, column=0, sticky="w")
        for i in range(n):
            e = ttk.Entry(self.marco_vectores, width=7, justify="center")
            e.insert(0, "0")
            e.grid(row=k+4, column=i+1, padx=3, pady=3)
            self.vector_b_entries.append(e)

        ttk.Label(self.marco_vectores, text="Escalar", style="CardSubtitle.TLabel").grid(row=k+5, column=0, sticky="w", pady=(8, 0))
        self.entrada_escalar = ttk.Entry(self.marco_vectores, textvariable=self.escalar, width=7, justify="center")
        self.entrada_escalar.grid(row=k+5, column=1, pady=(8, 0), sticky="w")
        self.preparar_navegacion(self.generador_entries + [self.vector_entries, self.vector_b_entries])

        self.mostrar_resultado_vector("Ingrese datos y seleccione una operación.")

    def leer_vector_entries(self, entries):
        """Lee las componentes de un vector; cada entrada representa una coordenada real."""
        try:
            return [leer_fraccion(e.get()) for e in entries]
        except ValueError as error:
            messagebox.showerror("Entrada inválida", str(error))
            return None

    def mostrar_resultado_vector(self, texto):
        """Actualiza el panel de resultado sin modificar la apariencia de la interfaz."""
        for widget in self.marco_resultado_vector.winfo_children():
            widget.destroy()
        ttk.Label(self.marco_resultado_vector, text=texto, style="SectionTitle.TLabel", wraplength=420).pack(anchor="w", pady=20)

    def formatear_vector(self, vector):
        """Convierte un vector a una representación legible de sus componentes."""
        return "( " + ",  ".join(formatear_numero(x) for x in vector) + " )"

    @staticmethod
    def subindice(letra, numero):
        """Devuelve etiquetas matemáticas como v₁, v₂, v₃ en lugar de v1, v2, v3."""
        mapa = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
        return f"{letra}{str(numero).translate(mapa)}"

    def nombrar_variables(self, indices, letra):
        """Convierte índices de columna (0, 2) en nombres como «c₁, c₃»."""
        if not indices:
            return "ninguna"
        return ", ".join(self.subindice(letra, j + 1) for j in indices)

    def formatear_relacion(self, coeficientes, letra="v"):
        """Escribe c₁v₁ + ... + cₖvₖ = 0 como en papel, por ejemplo v₁ − 2v₂ + v₃ = 0."""
        texto = ""
        for i, coef in enumerate(coeficientes):
            if coef == 0:
                continue
            magnitud = abs(coef)
            if magnitud == 1:
                factor = ""
            elif magnitud.denominator == 1:
                factor = formatear_numero(magnitud)
            else:
                factor = f"({formatear_numero(magnitud)})"
            termino = f"{factor}{self.subindice(letra, i + 1)}"
            if not texto:
                texto = f"−{termino}" if coef < 0 else termino
            else:
                texto += f" − {termino}" if coef < 0 else f" + {termino}"
        return f"{texto} = 0"

    def formatear_vector_columna(self, vector):
        """Presenta un vector como columna para acercarlo a la notación matemática."""
        return "[\n" + "\n".join(f"  {formatear_numero(x):>6}" for x in vector) + "\n]"

    def evaluar_dependencia_lineal(self):
        """Resuelve el sistema homogéneo Vc=0 y determina L.I. o L.D."""
        try:
            vectores = []
            for entradas in self.generador_entries:
                vector = self.leer_vector_entries(entradas)
                if vector is None:
                    return
                vectores.append(vector)
            resultado = analizar_dependencia_lineal(vectores)
        except ValueError as error:
            messagebox.showerror("Datos inválidos", str(error))
            return

        cantidad = resultado["cantidad"]
        dimension = resultado["dimension"]
        rango = resultado["rango"]
        libres = resultado["variables_libres"]
        basicas = resultado["columnas_pivote"]
        matriz_homogenea = resultado["matriz"]
        matriz_columnas = resultado["matriz_columnas"]
        reducida = resultado["reducida"]
        tipo_sistema = "homogéneo" if resultado["homogeneo"] else "heterogéneo"
        texto_basicas = self.nombrar_variables(basicas, "c")
        texto_libres = self.nombrar_variables(libres, "c")

        if resultado["independiente"]:
            veredicto = (
                "✓ L.I. — Los vectores son linealmente independientes.\n"
                f"Sistema {tipo_sistema} V·c = 0: solo tiene la solución trivial c = 0."
            )
            positivo = True
            explicacion = (
                f"El sistema es {tipo_sistema} porque todos sus términos "
                "independientes son 0; por eso siempre es consistente "
                "(c = 0 siempre es solución). "
                f"La forma reducida tiene {rango} pivote(s) para "
                f"{cantidad} vector(es). Como rango = cantidad de vectores, "
                "cada variable tiene pivote, no hay variables libres y "
                "V·c = 0 solo admite la solución trivial."
            )
        else:
            veredicto = (
                "⚠ L.D. — Los vectores son linealmente dependientes.\n"
                f"Sistema {tipo_sistema} V·c = 0: tiene infinitas soluciones (no triviales)."
            )
            positivo = False
            explicacion = (
                f"El sistema es {tipo_sistema} porque todos sus términos "
                "independientes son 0; por eso siempre es consistente. "
                f"La forma reducida tiene {rango} pivote(s) para "
                f"{cantidad} vector(es). Como rango < cantidad de vectores, "
                f"existen {len(libres)} variable(s) libre(s) ({texto_libres}). "
                "Eso permite construir una solución no trivial de V·c = 0."
            )

        pasos = [{
            "titulo": "Paso 1 — Matriz de columnas",
            "descripcion": "Cada vector se coloca como una columna de V.",
            "matriz": matriz_columnas,
            "numero_variables": cantidad,
        }, {
            "titulo": "Paso 2 — Sistema homogéneo",
            "descripcion": "Se estudia V·c = 0 agregando la columna de ceros.",
            "matriz": matriz_homogenea,
            "numero_variables": cantidad,
        }]

        # El primer paso de Gauss-Jordan es la matriz inicial, que ya se
        # mostró como «Sistema homogéneo»; se omite para no repetirla.
        for i, paso in enumerate(resultado["pasos"][1:], start=3):
            pasos.append({
                "titulo": f"Paso {i} — {paso['titulo']}",
                "descripcion": paso["operacion"],
                "matriz": paso["matriz"],
                "numero_variables": cantidad,
            })

        pasos.append({
            "titulo": "Paso final — Matriz escalonada reducida",
            "descripcion": (
                f"Pivotes: {rango} (variables básicas: {texto_basicas}). "
                f"Variables libres: {len(libres)} ({texto_libres})."
            ),
            "matriz": reducida,
            "numero_variables": cantidad,
        })

        if not resultado["independiente"] and resultado.get("relacion") is not None:
            pasos.append({
                "titulo": "Relación no trivial",
                "ecuacion": self.formatear_relacion(resultado["relacion"]),
                "nota": "Como al menos un coeficiente es distinto de cero, esta relación demuestra la dependencia lineal.",
            })

        datos_analisis = {
            "tipo": "Dependencia e independencia lineal",
            "veredicto": veredicto,
            "positivo": positivo,
            "metricas": [
                ("Veredicto", "L.I." if resultado["independiente"] else "L.D."),
                ("Tipo de sistema", tipo_sistema.capitalize()),
                ("Vectores", cantidad),
                ("Dimensión", f"R^{dimension}"),
                ("Pivotes", rango),
                ("Variables básicas", texto_basicas),
                ("Variables libres", f"{len(libres)} ({texto_libres})"),
                ("Criterio", "rango = vectores" if resultado["independiente"] else "rango < vectores"),
            ],
            "explicacion": explicacion,
            "pasos_visuales": pasos,
        }
        self.mostrar_analisis_completo(datos_analisis)

        # El panel local de vectores también muestra el procedimiento visual.
        for widget in self.marco_resultado_vector.winfo_children():
            widget.destroy()
        interior = self._crear_area_desplazable(self.marco_resultado_vector)
        for paso in pasos:
            tarjeta = self._agregar_seccion_analisis(
                interior, paso["titulo"], paso.get("descripcion")
            )
            if "matriz" in paso:
                crear_matriz_visual(
                    tarjeta, paso["matriz"], paso["numero_variables"]
                ).pack(anchor="center", pady=7)
            if paso.get("ecuacion"):
                ttk.Label(
                    tarjeta, text=paso["ecuacion"],
                    style="Operation.TLabel", wraplength=500
                ).pack(anchor="center", pady=5)
            if paso.get("nota"):
                ttk.Label(
                    tarjeta, text=paso["nota"],
                    style="AnalysisBody.TLabel", wraplength=500
                ).pack(anchor="w")

    def operar_vector(self, operacion):
        """Ejecuta una operación vectorial y muestra su procedimiento."""
        a = self.leer_vector_entries(self.vector_entries)
        b = self.leer_vector_entries(self.vector_b_entries)
        if a is None or b is None:
            return

        try:
            if operacion == "suma":
                resultado = sumar_vectores(a, b)
                titulo = "Suma de vectores"
                ecuacion = "A + B"
                componentes = [
                    f"Componente {i+1}: {formatear_numero(a[i])} + "
                    f"{formatear_numero(b[i])} = {formatear_numero(resultado[i])}"
                    for i in range(len(a))
                ]
                explicacion = "Se suman las componentes correspondientes porque ambos vectores pertenecen al mismo Rⁿ."
            elif operacion == "resta":
                if getattr(self, "ejercicio_vector_escalar_resta", False):
                    escalar_resta = leer_fraccion(self.escalar.get())
                    vector_escalado = multiplicar_escalar(b, escalar_resta)
                    resultado = restar_vectores(a, vector_escalado)
                    titulo = "Resta de un vector y un múltiplo escalar"
                    ecuacion = f"A − ({formatear_numero(escalar_resta)})B"
                    componentes = [
                        f"Componente {i+1}: {formatear_numero(a[i])} − "
                        f"({formatear_numero(escalar_resta)})({formatear_numero(b[i])}) "
                        f"= {formatear_numero(resultado[i])}"
                        for i in range(len(a))
                    ]
                    explicacion = "Se multiplica B por el escalar indicado y después se resta el vector resultante de A."
                else:
                    resultado = restar_vectores(a, b)
                    titulo = "Resta de vectores"
                    ecuacion = "A − B"
                    componentes = [
                        f"Componente {i+1}: {formatear_numero(a[i])} − "
                        f"{formatear_numero(b[i])} = {formatear_numero(resultado[i])}"
                        for i in range(len(a))
                    ]
                    explicacion = "Se restan las componentes correspondientes porque ambos vectores tienen la misma dimensión."
            else:
                escalar = leer_fraccion(self.escalar.get())
                resultado = multiplicar_escalar(a, escalar)
                titulo = "Multiplicación de un vector por un escalar"
                ecuacion = f"({formatear_numero(escalar)})A"
                componentes = [
                    f"Componente {i+1}: ({formatear_numero(escalar)})"
                    f"({formatear_numero(a[i])}) = {formatear_numero(resultado[i])}"
                    for i in range(len(a))
                ]
                explicacion = "El escalar multiplica cada componente del vector y la dimensión permanece igual."
        except ValueError as error:
            messagebox.showerror("Operación inválida", str(error))
            return

        for widget in self.marco_resultado_vector.winfo_children():
            widget.destroy()
        interior = self._crear_area_desplazable(self.marco_resultado_vector)

        datos = self._agregar_seccion_analisis(
            interior, titulo, "Procedimiento componente a componente."
        )
        fila = ttk.Frame(datos, style="Card.TFrame")
        fila.pack(fill="x", pady=6)
        crear_vector_visual(fila, a, "A").pack(side="left", padx=(0, 18))
        if operacion != "escalar":
            crear_vector_visual(fila, b, "B").pack(side="left")

        paso = self._agregar_seccion_analisis(
            interior, "Paso 1 — Aplicar la operación",
            ecuacion
        )
        for componente in componentes:
            ttk.Label(
                paso, text=componente, style="AnalysisBody.TLabel"
            ).pack(anchor="w", pady=2)

        final = self._agregar_seccion_analisis(
            interior, "Paso 2 — Resultado",
            "Resultado obtenido:"
        )
        crear_vector_visual(final, resultado, ecuacion).pack(anchor="center")

        self.mostrar_analisis_completo({
            "tipo": titulo,
            "veredicto": f"Resultado: {self.formatear_vector(resultado)}",
            "positivo": True,
            "metricas": [
                ("Dimensión", f"R^{len(resultado)}"),
                ("Componentes", len(resultado)),
            ],
            "explicacion": explicacion,
            "pasos_visuales": [
                {"titulo": "Datos de entrada", "vector": a, "vector_titulo": "A"},
                {"titulo": "Resultado", "vector": resultado, "vector_titulo": ecuacion},
            ],
        }, ir_a_resultados=False)

    def evaluar_combinacion(self):
        """Determina si el vector objetivo pertenece al espacio generado."""
        try:
            vectores = []
            for fila in self.generador_entries:
                vector = self.leer_vector_entries(fila)
                if vector is None:
                    return
                vectores.append(vector)
            b = self.leer_vector_entries(self.vector_entries)
            if b is None:
                return
            resultado = es_combinacion_lineal(vectores, b)
        except ValueError as error:
            messagebox.showerror("Datos inválidos", str(error))
            return

        k = len(vectores)
        n = len(b)
        pasos = [
            {
                "titulo": "Paso 1 — Construir la matriz de columnas",
                "descripcion": "Los vectores generadores se colocan como columnas de V y el vector objetivo forma la columna independiente.",
                "matriz": resultado["matriz"],
                "numero_variables": k,
            }
        ]
        for i, paso in enumerate(resultado["pasos"], start=2):
            pasos.append({
                "titulo": f"Paso {i} — {paso['titulo']}",
                "descripcion": paso["operacion"],
                "matriz": paso["matriz"],
                "numero_variables": k,
            })

        if resultado["es_combinacion"]:
            if resultado["clasificacion"] == "unica":
                coef = resultado["coeficientes"]
                coef_texto = ", ".join(
                    f"c{i+1} = {formatear_numero(v)}"
                    for i, v in enumerate(coef)
                )
                veredicto = "✓ Sí es combinación lineal y la representación es única."
                explicacion = (
                    "El sistema Vc = b es consistente y tiene un pivote para cada "
                    "variable de coeficiente, por lo que existe una única combinación."
                )
                pasos.append({
                    "titulo": "Paso final — Coeficientes",
                    "ecuacion": coef_texto,
                    "nota": "Estos coeficientes satisfacen c₁v₁ + ... + cₖvₖ = b."
                })
            else:
                libres = resultado["variables_libres"]
                libres_texto = ", ".join(
                    f"c{i+1}" for i in libres
                )
                veredicto = "✓ Sí es combinación lineal, con infinitas representaciones."
                explicacion = (
                    "El sistema es consistente, pero tiene variables libres. "
                    f"Por ello existen infinitas elecciones de coeficientes ({libres_texto})."
                )
                pasos.append({
                    "titulo": "Paso final — Variables libres",
                    "ecuacion": f"Variables libres: {libres_texto}",
                    "nota": "Las variables libres generan diferentes combinaciones que producen el mismo vector objetivo."
                })
        else:
            veredicto = "✗ No es combinación lineal."
            explicacion = (
                "El sistema Vc = b es inconsistente. Por lo tanto, no existe "
                "ninguna combinación de los vectores generadores que produzca b."
            )
            pasos.append({
                "titulo": "Paso final — Inconsistencia",
                "nota": "Se detectó una fila de la forma 0 ... 0 | c, con c ≠ 0."
            })

        for widget in self.marco_resultado_vector.winfo_children():
            widget.destroy()
        interior = self._crear_area_desplazable(self.marco_resultado_vector)
        for paso in pasos:
            tarjeta = self._agregar_seccion_analisis(
                interior, paso["titulo"], paso.get("descripcion")
            )
            if "matriz" in paso:
                crear_matriz_visual(
                    tarjeta, paso["matriz"], paso["numero_variables"]
                ).pack(anchor="center", pady=7)
            if paso.get("ecuacion"):
                ttk.Label(
                    tarjeta, text=paso["ecuacion"],
                    style="Operation.TLabel", wraplength=500
                ).pack(anchor="center", pady=5)
            if paso.get("nota"):
                ttk.Label(
                    tarjeta, text=paso["nota"],
                    style="AnalysisBody.TLabel", wraplength=500
                ).pack(anchor="w")

        if resultado["homogeneo"]:
            tipo_sistema = "Homogéneo"
            veredicto += "\nSistema homogéneo V·c = 0 (b es el vector cero)."
        else:
            tipo_sistema = "Heterogéneo"
            veredicto += "\nSistema heterogéneo V·c = b (b ≠ 0)."

        self.mostrar_analisis_completo({
            "tipo": "Combinación lineal",
            "veredicto": veredicto,
            "positivo": resultado["es_combinacion"],
            "metricas": [
                ("Tipo de sistema", tipo_sistema),
                ("Vectores generadores", k),
                ("Dimensión", f"R^{n}"),
                ("Clasificación", resultado["clasificacion"]),
                ("Variables libres", len(resultado["variables_libres"])),
            ],
            "explicacion": explicacion,
            "pasos_visuales": pasos,
        }, ir_a_resultados=False)

    def construir_vista_matrices(self):
        """Construye el módulo de operaciones matriciales manteniendo tarjetas y estilos existentes.

        Cada operación es un botón agrupado por categoría: un clic calcula y muestra
        el procedimiento. Los botones se deshabilitan si las dimensiones no sirven.
        """
        self.vista_matrices = self.nueva_vista()
        self.vista_matrices.columnconfigure(0, weight=1, uniform="matrices")
        self.vista_matrices.columnconfigure(1, weight=1, uniform="matrices")
        self.vista_matrices.rowconfigure(1, weight=1, uniform="matrices")

        izquierda = Tarjeta(
            self.vista_matrices, "Operaciones Matriciales",
            "Escriba A y B y pulse una operación: se calcula al instante."
        )
        izquierda.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 10))
        derecha = Tarjeta(
            self.vista_matrices, "Resultado Matricial",
            "Los botones inactivos indican que las dimensiones no sirven para esa operación."
        )
        derecha.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(10, 0))

        # Dimensiones: al cambiarlas se regeneran las casillas conservando lo escrito.
        config = ttk.Frame(izquierda, style="Card.TFrame")
        config.pack(fill="x", pady=(12, 4))
        for col, texto, var in [
            (0, "Filas A", self.filas_a), (1, "Columnas A", self.columnas_a),
            (2, "Filas B", self.filas_b), (3, "Columnas B", self.columnas_b)
        ]:
            ttk.Label(config, text=texto, style="CardSubtitle.TLabel").grid(row=0, column=col, padx=3)
            spin = ttk.Spinbox(config, from_=1, to=8, textvariable=var, width=5, command=self.cambiar_dimensiones_matrices)
            spin.grid(row=1, column=col, padx=3, pady=2)
            spin.bind("<Return>", lambda _e: self.cambiar_dimensiones_matrices())
            spin.bind("<FocusOut>", lambda _e: self.cambiar_dimensiones_matrices())
            self.spinboxes_dimension.append(spin)

        # Botones de operación agrupados. Cada fila es un marco propio (Básicas sola, luego
        # de dos en dos) para que el ancho de una fila no ensanche las demás.
        operaciones = ttk.Frame(izquierda, style="Card.TFrame")
        operaciones.pack(fill="x", pady=(6, 0))
        self.botones_operacion = {}
        filas_de_grupos = [[0], [1, 2], [3, 4], [5], [6]]
        for indices in filas_de_grupos:
            marco_fila = ttk.Frame(operaciones, style="Card.TFrame")
            marco_fila.pack(fill="x", anchor="w")
            for indice in indices:
                self._crear_grupo_operaciones(marco_fila, *self.GRUPOS_MATRIZ[indice])

        ttk.Label(
            izquierda, textvariable=self.ayuda_matrices, style="CardSubtitle.TLabel",
            wraplength=340, justify="left"
        ).pack(anchor="w", pady=(6, 0))

        self.marco_matrices = ttk.Frame(izquierda, style="Card.TFrame")
        self.marco_matrices.pack(fill="both", expand=True, pady=(6, 0))

        self._construir_panel_expresiones(derecha)
        self.marco_resultado_matriz = ttk.Frame(derecha, style="Card.TFrame")
        self.marco_resultado_matriz.pack(fill="both", expand=True, pady=(10, 0))
        self.generar_matrices()

    def _crear_grupo_operaciones(self, marco_fila, titulo, botones):
        """Crea un grupo titulado de botones de operación dentro de una fila."""
        grupo = ttk.Frame(marco_fila, style="Card.TFrame")
        grupo.pack(side="left", anchor="n", padx=(0, 8), pady=(4, 2))
        ttk.Label(grupo, text=titulo, style="CardSubtitle.TLabel").pack(anchor="w")
        fila_botones = ttk.Frame(grupo, style="Card.TFrame")
        fila_botones.pack(anchor="w")
        for nombre, texto in botones:
            boton = ttk.Button(
                fila_botones, text=texto, style="Op.TButton", width=0,
                # n=nombre fija el valor de este botón (sin él, todos usarían el último).
                command=lambda n=nombre: self.operar_matriz(n)
            )
            boton.pack(side="left", padx=(0, 3))
            boton.bind("<Enter>", lambda _e, n=nombre: self._ayuda_operacion(n))
            boton.bind("<Leave>", lambda _e: self._ayuda_operacion(self.operacion_matriz.get() or None))
            self.botones_operacion[nombre] = boton
            if nombre == "Escalar (cA)":
                entrada = ttk.Entry(fila_botones, textvariable=self.escalar_matriz, width=5, justify="center")
                entrada.pack(side="left", padx=(0, 8))
                entrada.bind("<Return>", lambda _e: self.operar_matriz("Escalar (cA)"))

    def _ayuda_operacion(self, nombre):
        """Muestra qué hace la operación y, si está deshabilitada, por qué."""
        if not nombre:
            self.ayuda_matrices.set("Pase el cursor sobre una operación para ver qué matrices usa.")
            return
        ayuda = self.OPERACIONES_MATRIZ[nombre][2]
        motivo = self._requisito_matriz(nombre)
        self.ayuda_matrices.set(f"{ayuda}\n⚠ No disponible: {motivo}" if motivo else ayuda)

    def _requisito_matriz(self, nombre):
        """Devuelve por qué la operación no aplica a las dimensiones actuales, o None si aplica."""
        try:
            fa, ca = int(self.filas_a.get()), int(self.columnas_a.get())
            fb, cb = int(self.filas_b.get()), int(self.columnas_b.get())
        except (ValueError, tk.TclError):
            return None
        if nombre in ("Suma (A + B)", "Resta (A - B)") and (fa, ca) != (fb, cb):
            return f"A es {fa}×{ca} y B es {fb}×{cb}; deben tener las mismas dimensiones."
        if nombre in ("Multiplicación (A · B)", "Traspuesta del producto (A · B)ᵀ") and ca != fb:
            return f"las columnas de A ({ca}) deben ser iguales a las filas de B ({fb})."
        if nombre == "Determinante por Sarrus (det A)" and (fa, ca) != (3, 3):
            return f"A es {fa}×{ca}; Sarrus solo aplica a matrices 3×3."
        if nombre in ("Inversa por adjunta (A⁻¹)", "Inversa por Gauss-Jordan (A⁻¹)",
                      "Determinante por cofactores (det A)",
                      "Determinante por reducción de filas (det A)") and fa != ca:
            return f"A es {fa}×{ca}; debe ser cuadrada."
        if nombre == "Regla de Cramer (Ax = b)":
            if fa != ca:
                return f"A es {fa}×{ca}; debe ser cuadrada."
            if fb != fa:
                return f"B tiene {fb} filas; necesita {fa} (su primera columna es b)."
        if nombre in ("Aᵀ − A·B", "A·B − Bᵀ"):
            if fa != ca or fb != cb or fa != fb:
                return "A y B deben ser matrices cuadradas del mismo orden."
        if nombre == "(A − 5/3 B) · C":
            if (fa, ca) != (fb, cb):
                return "A y B deben tener las mismas dimensiones."
            if not getattr(self, "matriz_c_entries", None):
                return "El ejercicio requiere la matriz C; cargue un ejercicio que la incluya."
            if len(self.matriz_c_entries) != ca:
                return f"C debe tener {ca} filas."
        if nombre == "A · (B − 1/2 C)":
            if not getattr(self, "matriz_c_entries", None):
                return "El ejercicio requiere la matriz C; cargue un ejercicio que la incluya."
            if (len(self.matriz_c_entries), len(self.matriz_c_entries[0])) != (fb, cb):
                return "B y C deben tener las mismas dimensiones."
            if ca != fb:
                return "Las columnas de A deben coincidir con las filas de B."
        if nombre == "Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ)" and (fa, ca) != (fb, cb):
            return "A y B deben tener las mismas dimensiones."
        if nombre == "Verificar det(AB)=det(A)det(B)":
            if fa != ca or fb != cb or ca != fb:
                return "A y B deben ser cuadradas y del mismo orden."
        return None

    def actualizar_botones_matrices(self):
        """Habilita o deshabilita cada botón según las dimensiones y resalta la operación activa."""
        activa = self.operacion_matriz.get()
        for nombre, boton in self.botones_operacion.items():
            # Si _requisito_matriz devuelve un motivo, el botón se deshabilita.
            boton.state(["disabled"] if self._requisito_matriz(nombre) else ["!disabled"])
            boton.configure(style="OpActive.TButton" if nombre == activa else "Op.TButton")
        self._ayuda_operacion(activa or None)

    def cambiar_dimensiones_matrices(self):
        """Regenera las casillas al cambiar una dimensión sin perder los valores ya escritos."""
        try:
            nuevas = tuple(int(v.get()) for v in (self.filas_a, self.columnas_a, self.filas_b, self.columnas_b))
        except (ValueError, tk.TclError):
            return  # Mientras el usuario escribe puede haber texto incompleto.
        if not all(1 <= x <= 8 for x in nuevas):
            return
        actuales = (len(self.matriz_a_entries), len(self.matriz_a_entries[0]),
                    len(self.matriz_b_entries), len(self.matriz_b_entries[0]))
        if nuevas == actuales:
            self.actualizar_botones_matrices()
            return
        # Se guarda lo escrito, se regeneran las casillas y se vuelve a rellenar.
        texto_a = [[e.get() for e in fila] for fila in self.matriz_a_entries]
        texto_b = [[e.get() for e in fila] for fila in self.matriz_b_entries]
        self.generar_matrices()
        self._rellenar_matrices(texto_a, texto_b)

    def crear_entradas_matriz(self, contenedor, filas, columnas, titulo):
        """Crea una cuadrícula m×n; cada casilla corresponde a una entrada a_ij."""
        marco = ttk.Frame(contenedor, style="Card.TFrame")
        marco.pack(fill="x", pady=(5, 10))
        ttk.Label(marco, text=titulo, style="SectionTitle.TLabel").grid(row=0, column=0, columnspan=columnas, sticky="w", pady=(0, 5))
        entradas = []
        for i in range(filas):
            fila = []
            for j in range(columnas):
                e = ttk.Entry(marco, width=7, justify="center")
                e.insert(0, "0")
                e.grid(row=i+1, column=j, padx=3, pady=3)
                fila.append(e)
            entradas.append(fila)
        return entradas

    def generar_matrices(self, conservar_expresion=False):
        """Regenera las matrices A y B de acuerdo con sus dimensiones seleccionadas.

        Al generar datos nuevos, A y B vuelven a llamarse «A» y «B». Cuando se
        carga un resultado (modo calculadora) se conserva lo que representa cada una.
        """
        try:
            fa, ca = int(self.filas_a.get()), int(self.columnas_a.get())
            fb, cb = int(self.filas_b.get()), int(self.columnas_b.get())
            if not all(1 <= x <= 8 for x in (fa, ca, fb, cb)):
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Datos inválidos", "Use dimensiones entre 1 y 8.")
            return
        if not conservar_expresion:
            self.expresion_a = "A"
            self.expresion_b = "B"
        for widget in self.marco_matrices.winfo_children():
            widget.destroy()
        titulo_a = "Matriz A" if self.expresion_a == "A" else f"Matriz A = {self.expresion_a}"
        titulo_b = "Matriz B" if self.expresion_b == "B" else f"Matriz B = {self.expresion_b}"
        self.matriz_a_entries = self.crear_entradas_matriz(self.marco_matrices, fa, ca, titulo_a)
        self.matriz_b_entries = self.crear_entradas_matriz(self.marco_matrices, fb, cb, titulo_b)
        self.preparar_navegacion(self.matriz_a_entries + self.matriz_b_entries)
        self.operacion_matriz.set("")
        self.actualizar_botones_matrices()
        self.mostrar_resultado_matriz("Complete las matrices y pulse una operación para ver el procedimiento.")

    def leer_matriz_entries(self, entries):
        """Convierte las casillas de una matriz en una lista de filas de números racionales."""
        try:
            return [[leer_fraccion(e.get()) for e in fila] for fila in entries]
        except ValueError as error:
            messagebox.showerror("Entrada inválida", str(error))
            return None

    def mostrar_resultado_matriz(self, texto):
        """Presenta una matriz o mensaje en el panel de resultados."""
        for widget in self.marco_resultado_matriz.winfo_children():
            widget.destroy()
        texto_widget = tk.Text(self.marco_resultado_matriz, font=("Consolas", 11), bg=self.SURFACE_ALT, fg=self.DARK, relief="flat", state="normal", height=12, insertbackground=self.DARK)
        texto_widget.insert("1.0", texto)
        texto_widget.config(state="disabled")
        texto_widget.pack(fill="both", expand=True)
        self.text_widgets.append(texto_widget)

    def operar_matriz(self, op):
        """Ejecuta la operación matricial `op` y muestra el procedimiento visual."""
        # Flujo: validar dimensiones → leer solo A/B → llamar a algoritmos/ → mostrar pasos.
        # La interfaz no calcula nada: solo dibuja lo que devuelven las funciones.
        motivo = self._requisito_matriz(op)
        if motivo:
            self.ayuda_matrices.set(f"⚠ No disponible: {motivo}")
            return
        usa_a, usa_b, _ = self.OPERACIONES_MATRIZ[op]
        a = self.leer_matriz_entries(self.matriz_a_entries) if usa_a else None
        b = self.leer_matriz_entries(self.matriz_b_entries) if usa_b else None
        if (usa_a and a is None) or (usa_b and b is None):
            return
        usa_c = op in ("(A − 5/3 B) · C", "A · (B − 1/2 C)")
        c = self.leer_matriz_entries(self.matriz_c_entries) if usa_c else None
        if usa_c and c is None:
            return

        producto = None
        sarrus = None
        cramer = None
        b_vector = None
        comprobacion = None
        inversa = None
        inversa_gj = None
        desarrollo = None
        reduccion = None
        try:
            if op == "Aᵀ − A·B":
                producto = multiplicar_matrices(a, b)
                transpuesta = trasponer_matriz(a)
                resultado = restar_matrices(transpuesta, producto)
                comprobacion = None
                titulo = "Operación matricial Aᵀ − A·B"
                formula = "Aᵀ − A·B"
                explicacion = "Se calcula Aᵀ y A·B por separado; después se resta entrada por entrada."
            elif op == "A·B − Bᵀ":
                producto = multiplicar_matrices(a, b)
                transpuesta = trasponer_matriz(b)
                resultado = restar_matrices(producto, transpuesta)
                comprobacion = None
                titulo = "Operación matricial A·B − Bᵀ"
                formula = "A·B − Bᵀ"
                explicacion = "Primero se calcula A·B y Bᵀ; finalmente se resta Bᵀ al producto."
            elif op == "(A − 5/3 B) · C":
                cinco_tercios = leer_fraccion("5/3")
                diferencia = restar_matrices(a, multiplicar_matriz_escalar(b, cinco_tercios))
                resultado = multiplicar_matrices(diferencia, c)
                producto = diferencia
                comprobacion = None
                titulo = "Operación matricial (A − 5/3 B)·C"
                formula = "(A − 5/3 B) · C"
                explicacion = "Se conserva la fracción exacta 5/3. Primero se calcula A − (5/3)B y después se multiplica por C."
            elif op == "A · (B − 1/2 C)":
                mitad_c = multiplicar_matriz_escalar(c, leer_fraccion("1/2"))
                diferencia = restar_matrices(b, mitad_c)
                resultado = multiplicar_matrices(a, diferencia)
                producto = diferencia
                comprobacion = None
                titulo = "Operación matricial A·(B − 1/2 C)"
                formula = "A · (B − 1/2 C)"
                explicacion = "Se conserva la fracción exacta 1/2. Primero se calcula B − (1/2)C y luego se multiplica por A."
            elif op == "Forma escalonada reducida (RREF)":
                n_columnas = len(a[0])
                aumentada = [list(fila) + [0] for fila in a]
                reducida_aug, pivotes, inconsistente, pasos_rref = gauss_jordan(aumentada, n_columnas)
                resultado = [fila[:n_columnas] for fila in reducida_aug]
                titulo = "Forma escalonada reducida (RREF)"
                formula = "A → RREF(A)"
                explicacion = "Se agrega una columna nula auxiliar para reutilizar el procedimiento Gauss-Jordan de la calculadora. Se muestran únicamente las columnas de la matriz original."
                comprobacion = {"pivotes": pivotes, "pasos": pasos_rref, "inconsistente": inconsistente}
            elif op == "Clasificar forma escalonada":
                def _clasificar_escalonada(matriz):
                    pivotes = []
                    fila_cero_encontrada = False
                    escalonada = True
                    reducida = True
                    fila_pivote = 0
                    for fila in matriz:
                        no_ceros = [j for j, valor in enumerate(fila) if valor != 0]
                        if not no_ceros:
                            fila_cero_encontrada = True
                            continue
                        if fila_cero_encontrada:
                            escalonada = False
                        columna_pivote = no_ceros[0]
                        if pivotes and columna_pivote <= pivotes[-1]:
                            escalonada = False
                        if any(matriz[i][columna_pivote] != 0 for i in range(fila_pivote + 1, len(matriz))):
                            escalonada = False
                        if fila[columna_pivote] != 1:
                            reducida = False
                        if any(
                            matriz[i][columna_pivote] != 0
                            for i in range(len(matriz)) if i != fila_pivote
                        ):
                            reducida = False
                        pivotes.append(columna_pivote)
                        fila_pivote += 1
                    return escalonada, reducida and escalonada, pivotes
                escalonada, reducida, pivotes = _clasificar_escalonada(a)
                resultado = [[1 if escalonada else 0, 1 if reducida else 0]]
                titulo = "Clasificación de la matriz"
                formula = "Forma escalonada / forma escalonada reducida"
                explicacion = (
                    ("La matriz está en forma escalonada." if escalonada else "La matriz no está en forma escalonada.")
                    + (" También está en forma escalonada reducida." if reducida else " No cumple todos los criterios de forma escalonada reducida.")
                    + f" Columnas pivote (base 1): {[p + 1 for p in pivotes]}."
                )
                comprobacion = None
            elif op == "Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ)":
                r_escalar = leer_fraccion(self.escalar_matriz.get())
                izquierda_prop = trasponer_matriz(multiplicar_matriz_escalar(sumar_matrices(a, b), r_escalar))
                derecha_prop = multiplicar_matriz_escalar(
                    sumar_matrices(trasponer_matriz(a), trasponer_matriz(b)), r_escalar
                )
                coincide = izquierda_prop == derecha_prop
                resultado = derecha_prop
                titulo = "Propiedad de escalar y traspuesta"
                formula = "(r(A+B))ᵀ = r(Aᵀ+Bᵀ)"
                explicacion = "Se calculan ambos lados de la identidad con las matrices originales y el escalar indicado."
                comprobacion = {"lado_izquierdo": izquierda_prop, "lado_derecho": derecha_prop, "coincide": coincide}
            elif op == "Verificar det(AB)=det(A)det(B)":
                producto_ab = multiplicar_matrices(a, b)
                det_a = determinante(a)
                det_b = determinante(b)
                det_ab = determinante(producto_ab)
                lado_derecho = det_a * det_b
                coincide = det_ab == lado_derecho
                resultado = [[det_ab]]
                titulo = "Propiedad del determinante del producto"
                formula = "det(AB) = det(A)·det(B)"
                explicacion = (
                    f"det(A)={formatear_numero(det_a)}; det(B)={formatear_numero(det_b)}; "
                    f"det(AB)={formatear_numero(det_ab)}; det(A)det(B)={formatear_numero(lado_derecho)}. "
                    + ("La identidad se cumple." if coincide else "La identidad no se verificó.")
                )
                comprobacion = {"det_A": det_a, "det_B": det_b, "det_AB": det_ab, "producto": lado_derecho, "coincide": coincide}
            elif op == "Regla de Cramer (Ax = b)":
                b_vector = [fila[0] for fila in b]
                cramer = resolver_cramer(a, b_vector)
                resultado = [[x] for x in cramer["solucion"]]
                # Comprobación: A·x debe reproducir b.
                comprobacion = multiplicar_matrices(a, resultado)
                titulo = "Regla de Cramer"
                formula = "xᵢ = det(Aᵢ) / det(A),  Aᵢ = A con la columna i reemplazada por b"
                explicacion = (
                    "Si det(A) ≠ 0, el sistema Ax = b tiene solución única. Cada incógnita xᵢ "
                    "es el cociente entre el determinante de Aᵢ (A con su columna i sustituida "
                    "por b) y el determinante de A."
                )
            elif op == "Determinante por Sarrus (det A)":
                sarrus = determinante_sarrus(a)
                resultado = [[sarrus["determinante"]]]
                comprobacion = determinante_cofactores(a)
                titulo = "Determinante por la regla de Sarrus"
                formula = "det(A) = (suma de diagonales ↘) − (suma de diagonales ↗)"
                explicacion = (
                    "Solo para matrices 3×3. Se repiten las dos primeras columnas a la derecha "
                    "de A; se suman los productos de las tres diagonales descendentes y se "
                    "restan los de las tres ascendentes."
                )
            elif op == "Determinante por reducción de filas (det A)":
                reduccion = determinante_reduccion(a)
                resultado = [[reduccion["determinante"]]]
                # Comprobación con el desarrollo por cofactores.
                comprobacion = determinante_cofactores(a)
                titulo = "Determinante por reducción de filas"
                formula = "det(A) = (signo) · producto de la diagonal de la triangular"
                explicacion = (
                    "Se lleva A a forma triangular superior con operaciones de fila. "
                    "Intercambiar filas cambia el signo del determinante; sumar a una fila "
                    "un múltiplo de otra no lo cambia. Al final, det(A) es el signo por el "
                    "producto de la diagonal. Si una columna queda sin pivote, det(A) = 0."
                )
            elif op == "Determinante por cofactores (det A)":
                desarrollo = desarrollo_cofactores(a)
                # El determinante es un número; se guarda como matriz 1×1 para
                # que el modo calculadora pueda seguir usándolo.
                resultado = [[desarrollo["determinante"]]]
                # Comprobación con el método de eliminación por filas.
                comprobacion = determinante(a)
                titulo = "Determinante por cofactores"
                formula = "det(A) = Σ aᵢⱼ · Cᵢⱼ,   Cᵢⱼ = (−1)^(i+j)·det(Mᵢⱼ)"
                explicacion = (
                    "Se elige una fila (la que tiene más ceros) y se suma cada entrada "
                    "multiplicada por su cofactor. Cada cofactor usa el determinante de un "
                    "menor, que se calcula de la misma forma hasta llegar a matrices 2×2 "
                    "(ad − bc). Si det(A) ≠ 0, A es invertible."
                )
            elif op == "Inversa por Gauss-Jordan (A⁻¹)":
                inversa_gj = inversa_gauss_jordan(a)
                resultado = inversa_gj["inversa"]
                # Comprobación: A·A⁻¹ debe ser la matriz identidad.
                comprobacion = multiplicar_matrices(a, resultado)
                titulo = "Inversa por el método de Gauss-Jordan"
                formula = "[A | I]  →  [I | A⁻¹]"
                explicacion = (
                    "Se escribe la matriz aumentada [A | I] y se aplican operaciones "
                    "elementales de fila hasta que a la izquierda quede la identidad. "
                    "Las mismas operaciones transforman I en A⁻¹. Si alguna columna "
                    "no tiene pivote, A es singular y no tiene inversa."
                )
            elif op == "Inversa por adjunta (A⁻¹)":
                inversa = inversa_por_adjunta(a)
                resultado = inversa["inversa"]
                # Comprobación: A·A⁻¹ debe ser la matriz identidad.
                comprobacion = multiplicar_matrices(a, resultado)
                titulo = "Inversa por el método de la adjunta"
                formula = "A⁻¹ = (1/det A)·adj(A)"
                explicacion = (
                    "Una matriz cuadrada tiene inversa solo si det(A) ≠ 0. Se calculan los "
                    "cofactores Cᵢⱼ = (−1)^(i+j)·det(Mᵢⱼ), la adjunta adj(A) = Cᵀ y "
                    "finalmente A⁻¹ = (1/det A)·adj(A)."
                )
            elif op == "Traspuesta (Aᵀ)":
                resultado = trasponer_matriz(a)
                titulo = "Traspuesta de una matriz"
                formula = "Aᵀ"
                explicacion = (
                    "La traspuesta convierte cada fila de A en una columna: la entrada "
                    "(i, j) pasa a la posición (j, i). Si A es m×n, Aᵀ es n×m."
                )
            elif op == "Traspuesta (Bᵀ)":
                resultado = trasponer_matriz(b)
                titulo = "Traspuesta de una matriz"
                formula = "Bᵀ"
                explicacion = (
                    "La traspuesta convierte cada fila de B en una columna: la entrada "
                    "(i, j) pasa a la posición (j, i). Si B es m×n, Bᵀ es n×m."
                )
            elif op == "Traspuesta del producto (A · B)ᵀ":
                producto = multiplicar_matrices(a, b)
                resultado = trasponer_matriz(producto)
                # Se comprueba la propiedad (AB)ᵀ = BᵀAᵀ calculando el lado derecho aparte.
                comprobacion = multiplicar_matrices(trasponer_matriz(b), trasponer_matriz(a))
                titulo = "Traspuesta del producto"
                formula = "(A · B)ᵀ"
                explicacion = (
                    "Primero se calcula A·B (las columnas de A deben coincidir con las "
                    "filas de B) y luego se traspone el resultado. Se cumple la propiedad "
                    "(A·B)ᵀ = BᵀAᵀ: el orden de los factores se invierte."
                )
            elif op == "Suma (A + B)":
                resultado = sumar_matrices(a, b)
                titulo = "Suma de matrices"
                formula = "A + B"
                explicacion = "Las matrices deben tener las mismas dimensiones y se suman sus componentes correspondientes."
            elif op == "Resta (A - B)":
                resultado = restar_matrices(a, b)
                titulo = "Resta de matrices"
                formula = "A − B"
                explicacion = "Las matrices deben tener las mismas dimensiones y se restan sus componentes correspondientes."
            elif op == "Escalar (cA)":
                c = leer_fraccion(self.escalar_matriz.get())
                resultado = multiplicar_matriz_escalar(a, c)
                titulo = "Multiplicación por escalar"
                formula = f"({formatear_numero(c)})A"
                explicacion = "El escalar multiplica cada entrada de A sin modificar sus dimensiones."
            else:
                resultado = multiplicar_matrices(a, b)
                formula = "A · B"
                titulo = "Multiplicación de matrices"
                explicacion = (
                    "Para A·B, las columnas de A deben coincidir con las filas de B. "
                    "Cada entrada cᵢⱼ se obtiene multiplicando una fila de A por una columna de B."
                )
        except ValueError as error:
            # Las funciones de algoritmos/ lanzan ValueError; aquí se convierte en mensaje.
            if op.startswith("Inversa"):
                titulo_error = "Matriz sin inversa"
            elif op.startswith("Regla de Cramer"):
                titulo_error = "Cramer no aplica"
            elif op.startswith("Escalar"):
                titulo_error = "Escalar inválido"
            elif op.startswith("Determinante"):
                titulo_error = "Determinante no definido"
            else:
                titulo_error = "Dimensiones incompatibles"
            messagebox.showerror(titulo_error, str(error))
            return

        # Expresión acumulada: dice qué representa el resultado en función
        # de los datos originales, por ejemplo «(A·B)ᵀ + B».
        ea = self._envolver(self.expresion_a)
        eb = self._envolver(self.expresion_b)
        if cramer is not None:
            expresion = f"x({ea}x = {eb})"
        elif desarrollo is not None or reduccion is not None or sarrus is not None:
            expresion = f"det{ea}" if ea.startswith("(") else f"det({ea})"
        elif inversa is not None or inversa_gj is not None:
            expresion = f"{ea}⁻¹"
        elif op == "Traspuesta (Aᵀ)":
            expresion = f"{ea}ᵀ"
        elif op == "Traspuesta (Bᵀ)":
            expresion = f"{eb}ᵀ"
        elif op == "Traspuesta del producto (A · B)ᵀ":
            expresion = f"({ea}·{eb})ᵀ"
        elif op in ("Aᵀ − A·B", "A·B − Bᵀ"):
            expresion = op
        elif op == "(A − 5/3 B) · C":
            expresion = "(A − 5/3 B)·C"
        elif op == "A · (B − 1/2 C)":
            expresion = "A·(B − 1/2 C)"
        elif op in ("Forma escalonada reducida (RREF)", "Clasificar forma escalonada"):
            expresion = op
        elif op in ("Verificar (r(A+B))ᵀ = r(Aᵀ+Bᵀ)", "Verificar det(AB)=det(A)det(B)"):
            expresion = op
        elif op == "Suma (A + B)":
            expresion = f"{ea} + {eb}"
        elif op == "Resta (A - B)":
            expresion = f"{ea} − {eb}"
        elif op == "Escalar (cA)":
            expresion = f"({formatear_numero(c)}){ea}"
        else:
            expresion = f"{ea}·{eb}"
        self.ultimo_resultado_matriz = resultado
        self.ultima_expresion = expresion
        self.borrador = ([fila[:] for fila in resultado], expresion)
        self._actualizar_constructor()
        self.operacion_matriz.set(op)
        self.actualizar_botones_matrices()

        for widget in self.marco_resultado_matriz.winfo_children():
            widget.destroy()
        interior = self._crear_area_desplazable(self.marco_resultado_matriz)

        datos = self._agregar_seccion_analisis(
            interior, titulo, explicacion
        )
        fila = ttk.Frame(datos, style="Card.TFrame")
        fila.pack(fill="x", pady=6)
        if usa_a:
            crear_matriz_visual(
                fila, a, len(a[0])
            ).pack(side="left", padx=(0, 18))
        if cramer is not None:
            # En Cramer solo interviene el vector b (primera columna de B).
            crear_matriz_visual(fila, [[x] for x in b_vector], 1).pack(side="left")
        elif usa_b:
            crear_matriz_visual(
                fila, b, len(b[0])
            ).pack(side="left")
        if usa_c:
            crear_matriz_visual(fila, c, len(c[0])).pack(side="left", padx=(12, 0))

        paso = self._agregar_seccion_analisis(
            interior, "Paso 1 — Aplicar la operación",
            "Primero se calcula A · B" if producto is not None else formula
        )

        if op == "Multiplicación (A · B)":
            self._mostrar_pasos_producto(paso, a, b, resultado)
        elif inversa is not None:
            self._mostrar_pasos_inversa(interior, paso, a, inversa, comprobacion)
        elif inversa_gj is not None:
            self._mostrar_pasos_inversa_gj(interior, paso, inversa_gj["pasos"], len(a), comprobacion)
        elif cramer is not None:
            self._mostrar_pasos_cramer(interior, paso, a, b_vector, cramer, comprobacion)
        elif sarrus is not None:
            self._mostrar_pasos_sarrus(interior, paso, a, sarrus, comprobacion)
        elif desarrollo is not None:
            self._mostrar_pasos_determinante(interior, paso, a, desarrollo, comprobacion)
        elif reduccion is not None:
            self._mostrar_pasos_det_reduccion(interior, paso, reduccion, comprobacion)
        elif op == "Traspuesta (Aᵀ)":
            self._mostrar_pasos_traspuesta(paso, a, "A", "Aᵀ")
        elif op == "Traspuesta (Bᵀ)":
            self._mostrar_pasos_traspuesta(paso, b, "B", "Bᵀ")
        elif producto is not None:
            self._mostrar_pasos_producto(paso, a, b, producto)
            crear_matriz_visual(
                paso, producto, len(producto[0])
            ).pack(anchor="center", pady=6)

            paso2 = self._agregar_seccion_analisis(
                interior, "Paso 2 — Trasponer el producto",
                "Cada fila de A·B se convierte en una columna de (A·B)ᵀ."
            )
            self._mostrar_pasos_traspuesta(paso2, producto, "A·B", "(A·B)ᵀ")

            coincide = comprobacion == resultado
            comp = self._agregar_seccion_analisis(
                interior, "Comprobación — (A·B)ᵀ = BᵀAᵀ",
                "Se calcula BᵀAᵀ por separado; observe que el orden de A y B se invierte."
            )
            crear_matriz_visual(
                comp, comprobacion, len(comprobacion[0])
            ).pack(anchor="center", pady=6)
            ttk.Label(
                comp,
                text="✓ BᵀAᵀ coincide con (A·B)ᵀ." if coincide else "✗ BᵀAᵀ no coincide con (A·B)ᵀ.",
                style="Status.TLabel" if coincide else "StatusBad.TLabel",
                padding=8,
            ).pack(anchor="w", pady=(4, 0))

            # Contraejemplo: la igualdad «(A·B)ᵀ = AᵀBᵀ» es falsa en general.
            prop = comprobar_traspuesta_del_producto(a, b)
            falsa = self._agregar_seccion_analisis(
                interior, "Contraejemplo — (A·B)ᵀ ≠ AᵀBᵀ",
                "Un error común es no invertir el orden. Comparemos ambos lados."
            )
            lados = ttk.Frame(falsa, style="Card.TFrame")
            lados.pack(anchor="center", pady=6)
            crear_matriz_visual(lados, prop["izquierda"], len(prop["izquierda"][0])).pack(side="left", padx=8)
            ttk.Label(lados, text="=" if prop["incorrecta_se_cumple"] else "≠", style="SectionTitle.TLabel").pack(side="left", padx=8)
            if prop["incorrecta"] is None:
                ttk.Label(lados, text="AᵀBᵀ no está definido (dimensiones)", style="AnalysisBody.TLabel").pack(side="left")
            else:
                crear_matriz_visual(lados, prop["incorrecta"], len(prop["incorrecta"][0])).pack(side="left", padx=8)
        else:
            for i in range(len(resultado)):
                ttk.Label(
                    paso,
                    text="   ".join(
                        f"{formatear_numero(a[i][j])}"
                        for j in range(len(a[i]))
                    ),
                    style="AnalysisBody.TLabel",
                ).pack(anchor="w", pady=2)

        final = self._agregar_seccion_analisis(
            interior, f"Paso final — Resultado = {expresion}",
            "Pulse «Guardar resultado» para enviarlo a la memoria (R1–R7) y usarlo en una expresión."
        )
        crear_matriz_visual(
            final, resultado, len(resultado[0])
        ).pack(anchor="center", pady=6)

        metricas = [("Expresión", expresion)]
        if usa_a:
            metricas.append(("Dimensión A", f"{len(a)}×{len(a[0])}"))
        if usa_b and cramer is None:
            metricas.append(("Dimensión B", f"{len(b)}×{len(b[0])}"))
        if producto is not None:
            metricas.append(("Dimensión A·B", f"{len(producto)}×{len(producto[0])}"))
        metricas.append(("Dimensión resultado", f"{len(resultado)}×{len(resultado[0])}"))
        if inversa is not None:
            metricas.append(("det(A)", formatear_numero(inversa["determinante"])))
            metricas.append(("A·A⁻¹ = I", "Verificada" if self._es_identidad(comprobacion) else "No coincide"))
        elif cramer is not None:
            metricas.append(("det(A)", formatear_numero(cramer["determinante"])))
            metricas.append(("Solución x", "(" + ", ".join(formatear_numero(x) for x in cramer["solucion"]) + ")"))
            metricas.append(("A·x = b", "Verificada" if [fila[0] for fila in comprobacion] == b_vector else "No coincide"))
        elif sarrus is not None:
            det = sarrus["determinante"]
            metricas.append(("det(A)", formatear_numero(det)))
            metricas.append(("¿Invertible?", "Sí (det ≠ 0)" if det != 0 else "No (det = 0)"))
            metricas.append(("Comprobación por cofactores", "Coincide" if comprobacion == det else "No coincide"))
        elif desarrollo is not None:
            det = desarrollo["determinante"]
            metricas.append(("det(A)", formatear_numero(det)))
            metricas.append(("Fila de desarrollo", desarrollo["fila"] + 1))
            metricas.append(("¿Invertible?", "Sí (det ≠ 0)" if det != 0 else "No (det = 0)"))
            metricas.append(("Comprobación por eliminación", "Coincide" if comprobacion == det else "No coincide"))
        elif reduccion is not None:
            det = reduccion["determinante"]
            intercambios = sum(1 for p in reduccion["pasos"] if p["titulo"] == "Intercambio de filas")
            metricas.append(("det(A)", formatear_numero(det)))
            metricas.append(("Intercambios de filas", intercambios))
            metricas.append(("¿Invertible?", "Sí (det ≠ 0)" if det != 0 else "No (det = 0)"))
            metricas.append(("Comprobación por cofactores", "Coincide" if comprobacion == det else "No coincide"))
        elif inversa_gj is not None:
            # Se descuentan el paso inicial [A | I] y el resumen final [I | A⁻¹].
            metricas.append(("Operaciones de fila", len(inversa_gj["pasos"]) - 2))
            metricas.append(("A·A⁻¹ = I", "Verificada" if self._es_identidad(comprobacion) else "No coincide"))
        elif comprobacion is not None:
            metricas.append(("(A·B)ᵀ = BᵀAᵀ", "Verificada" if comprobacion == resultado else "No coincide"))

        entrada = a if usa_a else b
        pasos_visuales = [{"titulo": "Datos de entrada", "matriz": entrada, "numero_variables": len(entrada[0])}]
        if producto is not None:
            pasos_visuales.append({"titulo": "Producto A·B", "matriz": producto, "numero_variables": len(producto[0])})
        pasos_visuales.append({"titulo": "Resultado", "matriz": resultado, "numero_variables": len(resultado[0])})

        self.mostrar_analisis_completo({
            "tipo": titulo,
            "veredicto": f"Resultado {expresion} calculado correctamente.",
            "positivo": True,
            "metricas": metricas,
            "explicacion": explicacion,
            "pasos_visuales": pasos_visuales,
        }, ir_a_resultados=False)

    @staticmethod
    def _envolver(expresion):
        """Pone paréntesis a una expresión compuesta para poder seguir operándola."""
        return expresion if expresion in ("A", "B") else f"({expresion})"

    def _rellenar_matrices(self, texto_a, texto_b):
        """Escribe los valores dados en las casillas de A y B."""
        for entradas, valores in ((self.matriz_a_entries, texto_a), (self.matriz_b_entries, texto_b)):
            for fila_entradas, fila_valores in zip(entradas, valores):
                for entrada, valor in zip(fila_entradas, fila_valores):
                    entrada.delete(0, "end")
                    entrada.insert(0, valor)

    def _construir_panel_expresiones(self, padre):
        """Panel de clics: operandos (A, B, R1–R7), operadores y la tira de la expresión.

        Usa 9 columnas iguales (A, B, R1–R7) y un ancho mínimo pequeño para que el panel
        quepa en media ventana; la dimensión de cada matriz va en una etiqueta debajo.
        """
        panel = ttk.Frame(padre, style="Card.TFrame")
        panel.pack(fill="x", pady=(10, 0))
        for columna in range(9):
            panel.columnconfigure(columna, weight=1, uniform="tokens")
        cabecera = ttk.Frame(panel, style="Card.TFrame")
        cabecera.grid(row=0, column=0, columnspan=9, sticky="ew")
        ttk.Label(cabecera, text="Constructor de expresiones", style="SectionTitle.TLabel").pack(anchor="w")
        ttk.Label(cabecera, textvariable=self.texto_guia, style="CardSubtitle.TLabel", wraplength=380, justify="left").pack(anchor="w")

        # Fila de operandos: A, B y las siete ranuras. Debajo, su dimensión y la ✕ de cada ranura.
        self.botones_token = {}
        self.botones_eliminar = []
        self.etiquetas_dimension = {}
        for columna, nombre in enumerate(BASES + GUARDADOS):
            boton = ttk.Button(panel, text=nombre, style="Slot.TButton", width=0, command=lambda n=nombre: self.pulsar_token(n))
            boton.grid(row=1, column=columna, padx=1, pady=(6, 0), sticky="ew")
            self.botones_token[nombre] = boton
            etiqueta = ttk.Label(panel, text="", style="CardSubtitle.TLabel", anchor="center")
            etiqueta.grid(row=2, column=columna, sticky="ew")
            self.etiquetas_dimension[nombre] = etiqueta
            if nombre in GUARDADOS:
                indice = len(self.botones_eliminar)
                quitar = ttk.Button(panel, text="✕", style="Ghost.TButton", width=2, command=lambda i=indice: self.eliminar_ranura(i))
                quitar.grid(row=3, column=columna, padx=1, sticky="ew")
                self.botones_eliminar.append(quitar)

        # Fila de operadores: siete símbolos, deshacer y limpiar (9 columnas).
        operadores = [("+", "+"), ("-", "−"), ("*", "·"), ("T", "ᵀ"), ("INV", "⁻¹"), ("(", "("), (")", ")")]
        for columna, (token, texto) in enumerate(operadores):
            boton = ttk.Button(panel, text=texto, style="Sym.TButton", width=0, command=lambda t=token: self.pulsar_token(t))
            boton.grid(row=4, column=columna, padx=1, pady=(8, 0), sticky="ew")
            self.botones_token[token] = boton
        ttk.Button(panel, text="⌫", style="Sym.TButton", width=0, command=self.deshacer_token).grid(row=4, column=7, columnspan=2, padx=1, pady=(8, 0), sticky="ew")

        self.etiqueta_expresion = ttk.Label(panel, textvariable=self.texto_expresion, style="ExprAyuda.TLabel", wraplength=380, justify="left")
        self.etiqueta_expresion.grid(row=5, column=0, columnspan=9, sticky="w", pady=(8, 2))

        # Acciones: se reparten el ancho disponible en vez de forzar columnas fijas.
        acciones = ttk.Frame(panel, style="Card.TFrame")
        acciones.grid(row=6, column=0, columnspan=9, sticky="ew", pady=(2, 0))
        acciones.columnconfigure(0, weight=3)
        acciones.columnconfigure(1, weight=2)
        acciones.columnconfigure(2, weight=6)
        self.boton_fijar = ttk.Button(acciones, text="Fijar A y B", style="Accent.TButton", command=self.fijar_matrices_base)
        self.boton_fijar.grid(row=0, column=0, padx=1, sticky="ew")
        self.boton_evaluar = ttk.Button(acciones, text="Evaluar", style="Accent.TButton", command=self.evaluar_expresion)
        self.boton_evaluar.grid(row=0, column=1, padx=1, sticky="ew")
        self.boton_guardar = ttk.Button(acciones, text="Guardar resultado", style="Accent.TButton", command=self.guardar_resultado)
        self.boton_guardar.grid(row=0, column=2, padx=1, sticky="ew")
        # Acción poco frecuente y destructiva: fila aparte, sin competir con las principales.
        ttk.Button(panel, text="Nueva sesión", style="Slot.TButton", command=self.nueva_sesion).grid(row=7, column=0, columnspan=3, padx=1, pady=(6, 0), sticky="ew")
        ttk.Button(panel, text="Borrar todo", style="Slot.TButton", command=self.limpiar_expresion).grid(row=7, column=3, columnspan=3, padx=1, pady=(6, 0), sticky="ew")
        ttk.Label(panel, textvariable=self.texto_memoria, style="CardSubtitle.TLabel", anchor="e").grid(row=7, column=6, columnspan=3, padx=1, pady=(6, 0), sticky="ew")
        # Al pasar el cursor por un botón apagado, la guía explica por qué no se puede pulsar.
        for token, boton in self.botones_token.items():
            boton.bind("<Enter>", lambda _e, t=token: self._ayuda_token(t))
            boton.bind("<Leave>", lambda _e: self._actualizar_constructor())
        self._actualizar_constructor()

    def _motivo_token(self, token):
        """Devuelve por qué el botón `token` no se puede pulsar ahora, o None si sí se puede."""
        definidas = self.base_matrices.definidas
        if token in BASES and not definidas:
            return "Primero pulse «Fijar A y B» para poder usarlas."
        if token in GUARDADOS and self.pila_resultados.obtener(GUARDADOS.index(token)) is None:
            return f"{token} está vacío: guarde un resultado primero."
        if token in self.constructor.permitidos:
            return None
        if token == ")":
            return "No hay ningún paréntesis abierto que cerrar."
        if token in OPERANDOS or token == "(":
            return "Ahora va un operador, ᵀ, ⁻¹ o «)»."
        return "Aquí va una matriz (A, B, R1–R7) o «(»."

    def _ayuda_token(self, token):
        """Muestra en la guía el motivo por el que un botón está apagado."""
        motivo = self._motivo_token(token)
        if motivo:
            self.texto_guia.set(f"⚠ {motivo}")

    def _actualizar_constructor(self):
        """Habilita solo los botones válidos y refresca la expresión, la memoria y «Guardar»."""
        permitidos = self.constructor.permitidos
        definidas = self.base_matrices.definidas
        for token, boton in self.botones_token.items():
            if token in BASES:
                disponible = definidas
            elif token in GUARDADOS:
                disponible = self.pila_resultados.obtener(GUARDADOS.index(token)) is not None
            else:
                disponible = True
            boton.state(["!disabled"] if token in permitidos and disponible else ["disabled"])
        for indice, nombre in enumerate(GUARDADOS):
            valor = self.pila_resultados.obtener(indice)
            self.etiquetas_dimension[nombre].configure(text=f"{len(valor)}×{len(valor[0])}" if valor else "—")
            self.botones_eliminar[indice].state(["!disabled"] if valor else ["disabled"])
        for nombre, matriz in (("A", self.base_matrices.a if definidas else None), ("B", self.base_matrices.b if definidas else None)):
            self.etiquetas_dimension[nombre].configure(text=f"{len(matriz)}×{len(matriz[0])}" if matriz else "—")
        self.texto_memoria.set(f"Guardados {self.pila_resultados.cantidad}/{CAPACIDAD_PILA}")
        if self.constructor.tokens:
            self.texto_expresion.set(self.constructor.texto)
            self.etiqueta_expresion.configure(style="Expr.TLabel")
        else:
            self.texto_expresion.set("Pulse A, B o un resultado guardado para empezar.")
            self.etiqueta_expresion.configure(style="ExprAyuda.TLabel")
        actual = 0 if not definidas else (1 if not self.constructor.completa else 2)
        pasos = ["Fije A y B", "Arme la expresión", "Evalúe y guarde"]
        self.texto_guia.set("   ".join(f"{'▶' if i == actual else '·'} {i + 1}. {texto}" for i, texto in enumerate(pasos)))
        self.boton_fijar.state(["disabled"] if definidas else ["!disabled"])
        self.boton_evaluar.state(["!disabled"] if self.constructor.completa and definidas else ["disabled"])
        self.boton_guardar.state(["!disabled"] if self.borrador is not None else ["disabled"])

    def pulsar_token(self, token):
        """Agrega el token pulsado a la expresión."""
        self.constructor.agregar(token)
        self._actualizar_constructor()

    def deshacer_token(self):
        """Quita el último token de la expresión."""
        self.constructor.deshacer()
        self._actualizar_constructor()

    def limpiar_expresion(self):
        """Borra la expresión armada (no toca A, B ni los resultados guardados)."""
        self.constructor.limpiar()
        self._actualizar_constructor()

    def _bloquear_entradas(self, bloquear):
        """Activa o desactiva las casillas y dimensiones de A y B."""
        estado = "disabled" if bloquear else "normal"
        for fila in self.matriz_a_entries + self.matriz_b_entries:
            for entrada in fila:
                entrada.configure(state=estado)
        for spin in self.spinboxes_dimension:
            spin.configure(state=estado)

    def fijar_matrices_base(self):
        """Lee A y B, las fija como solo lectura y habilita sus botones en el constructor."""
        a = self.leer_matriz_entries(self.matriz_a_entries)
        b = self.leer_matriz_entries(self.matriz_b_entries) if a is not None else None
        if a is None or b is None:
            return
        self.base_matrices.definir(a, b)
        self._bloquear_entradas(True)
        self._actualizar_constructor()
        self.mostrar_resultado_matriz("A y B quedaron fijas (solo lectura). Arme una expresión con los botones o use una operación.")

    def evaluar_expresion(self):
        """Evalúa la expresión armada y muestra el resultado como borrador guardable."""
        contexto = {**self.base_matrices.contexto(), **self.pila_resultados.contexto()}
        tokens = list(self.constructor.tokens)
        try:
            resultado = evaluar_tokens(tokens, contexto)
        except ValueError as error:
            messagebox.showerror("No se puede evaluar", str(error))
            return
        texto = self.constructor.texto
        self.borrador = ([fila[:] for fila in resultado], texto)
        self.ultimo_resultado_matriz = resultado
        self.ultima_expresion = texto
        for widget in self.marco_resultado_matriz.winfo_children():
            widget.destroy()
        interior = self._crear_area_desplazable(self.marco_resultado_matriz)
        usados = ", ".join(nombres_usados(tokens))
        datos = self._agregar_seccion_analisis(
            interior, f"Resultado = {texto}",
            f"Se usaron: {usados}. Pulse «Guardar resultado» para enviarlo a la memoria."
        )
        crear_matriz_visual(datos, resultado, len(resultado[0])).pack(anchor="center", pady=6)
        self._actualizar_constructor()

    def guardar_resultado(self):
        """Envía el borrador a la pila; si está llena, reemplaza la ranura más antigua con confirmación."""
        if self.borrador is None:
            return
        matriz, texto = self.borrador
        pila = self.pila_resultados
        if pila.esta_llena:
            antigua = GUARDADOS[pila.indice_mas_antiguo]
            if not messagebox.askyesno("Memoria llena (7/7)", f"Se reemplazará {antigua}, el resultado más antiguo.\n¿Continuar?"):
                return
        indice = pila.guardar(matriz, reemplazar=pila.esta_llena)
        self.borrador = None
        self.mostrar_resultado_matriz(f"Guardado en {GUARDADOS[indice]}:  {GUARDADOS[indice]} = {texto}")
        self._actualizar_constructor()

    def eliminar_ranura(self, indice):
        """Vacía la ranura R(indice+1)."""
        self.pila_resultados.eliminar(indice)
        self._actualizar_constructor()

    def nueva_sesion(self):
        """Reinicia todo: desbloquea A y B, vacía la memoria y borra la expresión."""
        if not messagebox.askyesno("Nueva sesión", "Se vaciarán A y B fijas, la expresión y los resultados guardados. ¿Continuar?"):
            return
        self.base_matrices = MatricesBase()
        self.pila_resultados = PilaResultados()
        self.constructor.limpiar()
        self.borrador = None
        self.ultimo_resultado_matriz = None
        self._bloquear_entradas(False)
        self.generar_matrices()
        self._actualizar_constructor()

    @staticmethod
    def _es_identidad(matriz):
        """True si la matriz tiene unos en la diagonal y ceros fuera de ella."""
        return all(
            valor == (1 if i == j else 0)
            for i, fila in enumerate(matriz)
            for j, valor in enumerate(fila)
        )

    def _mostrar_pasos_inversa(self, interior, paso, a, inversa, comprobacion):
        """Muestra el método de la adjunta: det → cofactores → adjunta → inversa → comprobación."""
        det = inversa["determinante"]
        n = len(a)

        # Paso 1: determinante y condición de invertibilidad.
        ttk.Label(
            paso, text=f"det(A) = {formatear_numero(det)} ≠ 0  →  A sí tiene inversa.",
            style="Operation.TLabel",
        ).pack(anchor="w", pady=(4, 2))

        # Paso 2: cofactores, uno por entrada (los valores vienen de inversa_por_adjunta).
        paso2 = self._agregar_seccion_analisis(
            interior, "Paso 2 — Matriz de cofactores",
            "Cada cofactor es Cᵢⱼ = (−1)^(i+j)·det(Mᵢⱼ), donde Mᵢⱼ es A sin la fila i ni la columna j."
        )
        for i in range(n):
            for j in range(n):
                signo = 1 if (i + j) % 2 == 0 else -1
                det_menor = determinante(menor(a, i, j))
                ttk.Label(
                    paso2,
                    text=(f"C{i+1},{j+1} = (−1)^({i+1}+{j+1})·det(M{i+1},{j+1}) = "
                          f"({signo})({formatear_numero(det_menor)}) = "
                          f"{formatear_numero(inversa['cofactores'][i][j])}"),
                    style="AnalysisBody.TLabel", wraplength=650,
                ).pack(anchor="w", pady=1)
        crear_matriz_visual(
            paso2, inversa["cofactores"], n
        ).pack(anchor="center", pady=6)

        # Paso 3: adjunta = traspuesta de los cofactores.
        paso3 = self._agregar_seccion_analisis(
            interior, "Paso 3 — Matriz adjunta",
            "adj(A) = Cᵀ: la fila i de los cofactores pasa a ser la columna i."
        )
        crear_matriz_visual(paso3, inversa["adjunta"], n).pack(anchor="center", pady=6)

        # Paso 4: inversa.
        paso4 = self._agregar_seccion_analisis(
            interior, "Paso 4 — Inversa",
            f"A⁻¹ = (1/det A)·adj(A) = (1/{formatear_numero(det)})·adj(A): "
            "se divide cada entrada de la adjunta entre el determinante."
        )
        crear_matriz_visual(paso4, inversa["inversa"], n).pack(anchor="center", pady=6)

        self._mostrar_comprobacion_identidad(interior, comprobacion, n)

    def _mostrar_pasos_determinante(self, interior, paso, a, desarrollo, comprobacion):
        """Muestra det(A) por cofactores: fila elegida, un término por columna y la suma."""
        f = desarrollo["fila"]
        det = desarrollo["determinante"]
        n = len(a)

        # Paso 1: fila elegida.
        if n == 1:
            texto_fila = "Matriz 1×1: el determinante es su única entrada."
        else:
            ceros = sum(1 for x in a[f] if x == 0)
            texto_fila = f"Se desarrolla por la fila {f + 1}"
            texto_fila += f" porque tiene más ceros ({ceros})." if ceros else " (ninguna fila tiene ceros)."
        ttk.Label(paso, text=texto_fila, style="Operation.TLabel", wraplength=650).pack(anchor="w", pady=(4, 2))

        # Paso 2: un término por cada entrada de la fila.
        if n > 1:
            for t in desarrollo["terminos"]:
                i, j = f + 1, t["columna"] + 1
                tarjeta = self._agregar_seccion_analisis(interior, f"Término a{i},{j} · C{i},{j}")
                if t["det_menor"] is None:
                    ttk.Label(
                        tarjeta, text=f"a{i},{j} = 0  →  el término vale 0; no hace falta calcular su menor.",
                        style="AnalysisBody.TLabel",
                    ).pack(anchor="w")
                    continue
                crear_matriz_visual(tarjeta, t["menor"], len(t["menor"][0])).pack(anchor="center", pady=4)
                if len(t["menor"]) == 2:
                    (p, q), (r, s) = t["menor"]
                    ttk.Label(
                        tarjeta,
                        text=(f"det(M{i},{j}) = ({formatear_numero(p)})({formatear_numero(s)}) − "
                              f"({formatear_numero(q)})({formatear_numero(r)}) = {formatear_numero(t['det_menor'])}"),
                        style="AnalysisBody.TLabel",
                    ).pack(anchor="w")
                ttk.Label(
                    tarjeta,
                    text=(f"a{i},{j}·C{i},{j} = ({formatear_numero(t['valor'])})·(−1)^({i}+{j})·det(M{i},{j}) = "
                          f"({formatear_numero(t['valor'])})({t['signo']})({formatear_numero(t['det_menor'])}) = "
                          f"{formatear_numero(t['producto'])}"),
                    style="Operation.TLabel", wraplength=650,
                ).pack(anchor="w", pady=(4, 0))

            # Paso 3: suma de los términos.
            suma = " + ".join(f"({formatear_numero(t['producto'])})" for t in desarrollo["terminos"])
            total = self._agregar_seccion_analisis(interior, "Suma de los términos")
            ttk.Label(
                total, text=f"det(A) = {suma} = {formatear_numero(det)}",
                style="Operation.TLabel", wraplength=650,
            ).pack(anchor="w")

        self._mostrar_comprobacion_determinante(interior, det, comprobacion, "reducción de filas")

    def _mostrar_pasos_det_reduccion(self, interior, paso, reduccion, comprobacion):
        """Muestra det(A) por reducción de filas: cada operación, su efecto en el
        determinante y el producto final de la diagonal."""
        det = reduccion["determinante"]
        pasos = reduccion["pasos"]

        ttk.Label(
            paso, text="Se lleva A a forma triangular superior (ceros debajo de la diagonal).",
            style="Operation.TLabel", wraplength=650,
        ).pack(anchor="w", pady=(4, 2))
        crear_matriz_visual(paso, pasos[0]["matriz"]).pack(anchor="center", pady=6)

        # Una tarjeta por operación de fila; la nota explica su efecto en el signo de det.
        for numero, datos in enumerate(pasos[1:], start=2):
            tarjeta = self._agregar_seccion_analisis(
                interior, f"Paso {numero} — {datos['titulo']}", datos["operacion"]
            )
            if datos["nota"]:
                ttk.Label(
                    tarjeta, text=datos["nota"], style="AnalysisBody.TLabel", wraplength=650,
                ).pack(anchor="w", pady=(0, 4))
            crear_matriz_visual(tarjeta, datos["matriz"]).pack(anchor="center", pady=6)

        final = self._agregar_seccion_analisis(interior, "Producto de la diagonal")
        if reduccion["diagonal"] is None:
            texto = "Una columna quedó sin pivote, por lo que det(A) = 0."
        else:
            factores = "".join(f"({formatear_numero(x)})" for x in reduccion["diagonal"])
            texto = f"det(A) = ({reduccion['signo']})·{factores} = {formatear_numero(det)}"
        ttk.Label(final, text=texto, style="Operation.TLabel", wraplength=650).pack(anchor="w")

        self._mostrar_comprobacion_determinante(interior, det, comprobacion, "cofactores")

    def _mostrar_comprobacion_determinante(self, interior, det, otro, otro_metodo):
        """Compara det(A) con el obtenido por el otro método e indica si A es invertible."""
        # Cada método se verifica contra el otro; det ≠ 0 ⇔ A invertible.
        coincide = otro == det
        comp = self._agregar_seccion_analisis(
            interior, f"Comprobación — {otro_metodo}",
            f"Calculado por {otro_metodo}: det(A) = {formatear_numero(otro)}."
        )
        ttk.Label(
            comp,
            text="✓ Ambos métodos dan el mismo determinante." if coincide else "✗ Los métodos no coinciden.",
            style="Status.TLabel" if coincide else "StatusBad.TLabel",
            padding=8,
        ).pack(anchor="w", pady=(4, 0))
        ttk.Label(
            comp,
            text="det(A) ≠ 0 → A es invertible." if det != 0 else "det(A) = 0 → A es singular (no tiene inversa).",
            style="AnalysisBody.TLabel",
        ).pack(anchor="w", pady=(6, 0))

    @staticmethod
    def _sub(numero):
        """Escribe un entero como subíndice (1 → ₁) para x₁, A₂, ..."""
        return str(numero).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))

    def _mostrar_pasos_sarrus(self, interior, paso, a, sarrus, comprobacion):
        """Muestra Sarrus: A con dos columnas repetidas, productos de cada diagonal y la resta."""
        ttk.Label(
            paso, text="Se repiten las dos primeras columnas a la derecha de A:",
            style="Operation.TLabel", wraplength=650,
        ).pack(anchor="w", pady=(4, 2))
        # Solo para mostrar: el cálculo real (determinante_sarrus) usa "% 3" en vez de copiar columnas.
        crear_matriz_visual(paso, [fila + fila[:2] for fila in a], 3).pack(anchor="center", pady=6)

        grupos = [
            ("Diagonales descendentes ↘ (se suman)", "principales", "prod_principales", "suma_principales"),
            ("Diagonales ascendentes ↗ (se restan)", "secundarias", "prod_secundarias", "suma_secundarias"),
        ]
        for titulo, claves, productos, suma in grupos:
            tarjeta = self._agregar_seccion_analisis(interior, titulo)
            for entradas, producto in zip(sarrus[claves], sarrus[productos]):
                factores = "".join(f"({formatear_numero(x)})" for x in entradas)
                ttk.Label(
                    tarjeta, text=f"{factores} = {formatear_numero(producto)}",
                    style="AnalysisBody.TLabel",
                ).pack(anchor="w", pady=1)
            ttk.Label(
                tarjeta,
                text="Suma = " + " + ".join(f"({formatear_numero(p)})" for p in sarrus[productos])
                     + f" = {formatear_numero(sarrus[suma])}",
                style="Operation.TLabel", wraplength=650,
            ).pack(anchor="w", pady=(4, 0))

        total = self._agregar_seccion_analisis(interior, "Resultado")
        ttk.Label(
            total,
            text=(f"det(A) = {formatear_numero(sarrus['suma_principales'])} − "
                  f"({formatear_numero(sarrus['suma_secundarias'])}) = {formatear_numero(sarrus['determinante'])}"),
            style="Operation.TLabel", wraplength=650,
        ).pack(anchor="w")

        self._mostrar_comprobacion_determinante(interior, sarrus["determinante"], comprobacion, "cofactores")

    def _mostrar_pasos_cramer(self, interior, paso, a, b_vector, cramer, comprobacion):
        """Muestra Cramer: det(A), cada Aᵢ con su determinante y xᵢ, y la comprobación A·x = b."""
        det = cramer["determinante"]
        ttk.Label(
            paso, text=f"det(A) = {formatear_numero(det)} ≠ 0  →  el sistema tiene solución única.",
            style="Operation.TLabel", wraplength=650,
        ).pack(anchor="w", pady=(4, 2))

        # Una tarjeta por incógnita: Aᵢ, su determinante y xᵢ = det(Aᵢ)/det(A).
        for datos in cramer["pasos"]:
            i = datos["columna"] + 1
            tarjeta = self._agregar_seccion_analisis(
                interior, f"Paso {i + 1} — x{self._sub(i)} = det(A{self._sub(i)}) / det(A)",
                f"A{self._sub(i)} es A con la columna {i} reemplazada por b."
            )
            crear_matriz_visual(tarjeta, datos["matriz"], len(a)).pack(anchor="center", pady=6)
            ttk.Label(
                tarjeta,
                text=(f"det(A{self._sub(i)}) = {formatear_numero(datos['determinante'])}   →   "
                      f"x{self._sub(i)} = {formatear_numero(datos['determinante'])} / {formatear_numero(det)} "
                      f"= {formatear_numero(datos['x'])}"),
                style="Operation.TLabel", wraplength=650,
            ).pack(anchor="w")

        # Con Fraction la igualdad es exacta, sin errores de redondeo.
        coincide = [fila[0] for fila in comprobacion] == b_vector
        comp = self._agregar_seccion_analisis(
            interior, "Comprobación — A·x = b",
            "Se multiplica A por la solución encontrada y se compara con b."
        )
        crear_matriz_visual(comp, comprobacion, 1).pack(anchor="center", pady=6)
        ttk.Label(
            comp,
            text="✓ A·x coincide con b." if coincide else "✗ A·x no coincide con b.",
            style="Status.TLabel" if coincide else "StatusBad.TLabel",
            padding=8,
        ).pack(anchor="w", pady=(4, 0))

    def _mostrar_pasos_inversa_gj(self, interior, paso, pasos, n, comprobacion):
        """Muestra Gauss-Jordan sobre [A | I]: una tarjeta por operación de fila."""
        ttk.Label(
            paso, text="Se reduce [A | I] hasta que la parte izquierda sea la identidad.",
            style="Operation.TLabel",
        ).pack(anchor="w", pady=(4, 2))
        # Pasando numero_variables = n, la barra «│» separa A de I.
        # Cada paso de inversa_gauss_jordan trae su matriz [A | I] ya transformada.
        crear_matriz_visual(paso, pasos[0]["matriz"], n).pack(anchor="center", pady=6)

        for numero, datos in enumerate(pasos[1:], start=2):
            tarjeta = self._agregar_seccion_analisis(
                interior, f"Paso {numero} — {datos['titulo']}", datos["operacion"]
            )
            crear_matriz_visual(tarjeta, datos["matriz"], n).pack(anchor="center", pady=6)

        self._mostrar_comprobacion_identidad(interior, comprobacion, n)

    def _mostrar_comprobacion_identidad(self, interior, comprobacion, n):
        """Tarjeta final de ambas inversas: comprueba que A·A⁻¹ = I."""
        es_identidad = self._es_identidad(comprobacion)
        comp = self._agregar_seccion_analisis(
            interior, "Comprobación — A·A⁻¹ = I",
            "Si la inversa es correcta, al multiplicarla por A se obtiene la matriz identidad."
        )
        crear_matriz_visual(comp, comprobacion, n).pack(anchor="center", pady=6)
        ttk.Label(
            comp,
            text="✓ A·A⁻¹ es la identidad." if es_identidad else "✗ A·A⁻¹ no es la identidad.",
            style="Status.TLabel" if es_identidad else "StatusBad.TLabel",
            padding=8,
        ).pack(anchor="w", pady=(4, 0))

    def _mostrar_pasos_producto(self, parent, a, b, producto):
        """Muestra cada entrada cᵢⱼ de A·B como fila de A por columna de B."""
        for i in range(len(a)):
            for j in range(len(b[0])):
                terminos = " + ".join(
                    f"({formatear_numero(a[i][k])})({formatear_numero(b[k][j])})"
                    for k in range(len(a[0]))
                )
                ttk.Label(
                    parent,
                    text=f"c{i+1},{j+1} = {terminos} = {formatear_numero(producto[i][j])}",
                    style="AnalysisBody.TLabel",
                    wraplength=650,
                ).pack(anchor="w", pady=2)

    def _mostrar_pasos_traspuesta(self, parent, matriz, nombre, nombre_traspuesta):
        """Explica la traspuesta fila por fila: la fila i pasa a ser la columna i."""
        for i, fila in enumerate(matriz):
            valores = ", ".join(formatear_numero(x) for x in fila)
            ttk.Label(
                parent,
                text=f"Fila {i+1} de {nombre}: ({valores})  →  columna {i+1} de {nombre_traspuesta}",
                style="AnalysisBody.TLabel",
                wraplength=650,
            ).pack(anchor="w", pady=2)
        ttk.Label(
            parent,
            text=f"Dimensión: {len(matriz)}×{len(matriz[0])}  →  {len(matriz[0])}×{len(matriz)}",
            style="Operation.TLabel",
        ).pack(anchor="w", pady=(6, 2))

    def construir_vista_matriz_vector(self):
        """Módulo directo para productos A·v y la distributividad A(u+v)=Au+Av.

        Este módulo cubre directamente los ejercicios del examen que requieren
        producto matriz-vector y la interpretación del resultado como
        combinación lineal de las columnas de A.
        """
        self.vista_matriz_vector = self.nueva_vista()
        self.vista_matriz_vector.columnconfigure(0, weight=1)
        self.vista_matriz_vector.columnconfigure(1, weight=1)
        self.vista_matriz_vector.rowconfigure(0, weight=1)

        izquierda = Tarjeta(
            self.vista_matriz_vector,
            "Producto matriz · vector",
            "Ingrese A y dos vectores. El vector v se usa para A·v; u y v permiten verificar la distributividad."
        )
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        derecha = Tarjeta(
            self.vista_matriz_vector,
            "Procedimiento",
            "Muestra el cálculo paso a paso, la igualdad distributiva y la combinación lineal de las columnas."
        )
        derecha.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        config = ttk.Frame(izquierda, style="Card.TFrame")
        config.pack(fill="x", pady=(16, 8))
        ttk.Label(config, text="Filas de A (m)", style="CardSubtitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(config, text="Columnas de A (n)", style="CardSubtitle.TLabel").grid(row=0, column=2, sticky="w", padx=(20, 0))
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.filas_mv, width=6).grid(row=1, column=0, pady=5, sticky="w")
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.columnas_mv, width=6).grid(row=1, column=2, padx=(20, 0), pady=5, sticky="w")
        ttk.Button(config, text="Generar", style="Accent.TButton", command=self.generar_matriz_vector).grid(row=1, column=4, padx=(20, 0))

        self.marco_matriz_vector = ttk.Frame(izquierda, style="Card.TFrame")
        self.marco_matriz_vector.pack(fill="both", expand=True, pady=(8, 0))

        botones = ttk.Frame(izquierda, style="Card.TFrame")
        botones.pack(fill="x", pady=(12, 0))
        ttk.Button(
            botones, text="Calcular A·v", style="Accent.TButton",
            command=self.calcular_matriz_vector
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(
            botones, text="Verificar A(u+v)", style="Accent.TButton",
            command=self.verificar_distributividad_mv
        ).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(
            botones, text="Limpiar", style="Coral.TButton",
            command=self.generar_matriz_vector
        ).pack(side="right", fill="x", expand=True, padx=(4, 0))

        self.marco_resultado_matriz_vector = ttk.Frame(derecha, style="Card.TFrame")
        self.marco_resultado_matriz_vector.pack(fill="both", expand=True, pady=(16, 0))
        self.generar_matriz_vector()

    def crear_entradas_vector_mv(self, contenedor, titulo, n):
        """Crea las casillas de entrada para un vector de dimensión n."""
        marco = ttk.Frame(contenedor, style="Card.TFrame")
        marco.pack(fill="x", pady=(5, 7))
        ttk.Label(marco, text=titulo, style="SectionTitle.TLabel").grid(row=0, column=0, sticky="w")
        entradas = []
        for j in range(n):
            e = ttk.Entry(marco, width=7, justify="center")
            e.insert(0, "0")
            e.grid(row=1, column=j, padx=3, pady=5)
            entradas.append(e)
        return entradas

    def generar_matriz_vector(self):
        """Genera A, u y v respetando que A sea m×n y cada vector tenga n componentes."""
        try:
            m = int(self.filas_mv.get())
            n = int(self.columnas_mv.get())
            if not 1 <= m <= 8 or not 1 <= n <= 8:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Datos inválidos", "Use dimensiones entre 1 y 8.")
            return

        for widget in self.marco_matriz_vector.winfo_children():
            widget.destroy()

        ttk.Label(
            self.marco_matriz_vector,
            text=f"Matriz A ({m}×{n})",
            style="SectionTitle.TLabel"
        ).pack(anchor="w", pady=(0, 4))

        marco_a = ttk.Frame(self.marco_matriz_vector, style="Card.TFrame")
        marco_a.pack(fill="x", pady=(0, 7))
        self.matriz_mv_entries = []
        for i in range(m):
            fila = []
            for j in range(n):
                e = ttk.Entry(marco_a, width=7, justify="center")
                e.insert(0, "0")
                e.grid(row=i, column=j, padx=3, pady=3)
                fila.append(e)
            self.matriz_mv_entries.append(fila)

        self.vector_u_mv_entries = self.crear_entradas_vector_mv(
            self.marco_matriz_vector, "Vector u", n
        )
        self.vector_v_mv_entries = self.crear_entradas_vector_mv(
            self.marco_matriz_vector, "Vector v", n
        )

        self.preparar_navegacion(
            self.matriz_mv_entries + [self.vector_u_mv_entries, self.vector_v_mv_entries]
        )
        self.mostrar_resultado_matriz_vector(
            "Complete A, u y v.\n\n"
            "• «Calcular A·v» resuelve el producto y muestra la combinación lineal.\n"
            "• «Verificar A(u+v)» comprueba A(u+v)=Au+Av."
        )

    def leer_matriz_vector_entries(self):
        """Lee y convierte los valores ingresados para la operación matriz-vector."""
        try:
            matriz = [
                [leer_fraccion(e.get()) for e in fila]
                for fila in self.matriz_mv_entries
            ]
            u = [leer_fraccion(e.get()) for e in self.vector_u_mv_entries]
            v = [leer_fraccion(e.get()) for e in self.vector_v_mv_entries]
            return matriz, u, v
        except ValueError as error:
            messagebox.showerror("Entrada inválida", str(error))
            return None

    def mostrar_resultado_matriz_vector(self, datos):
        """Muestra el procedimiento A·v con componentes visuales."""
        for widget in self.marco_resultado_matriz_vector.winfo_children():
            widget.destroy()

        if isinstance(datos, str):
            ttk.Label(
                self.marco_resultado_matriz_vector,
                text=datos,
                style="CardSubtitle.TLabel",
                wraplength=520,
            ).pack(anchor="w", pady=20)
            return

        interior = self._crear_area_desplazable(self.marco_resultado_matriz_vector)

        titulo = self._agregar_seccion_analisis(
            interior,
            datos["titulo"],
            datos.get("descripcion")
        )

        fila_datos = ttk.Frame(titulo, style="Card.TFrame")
        fila_datos.pack(fill="x", pady=(6, 0))
        crear_matriz_visual(
            fila_datos, datos["matriz"], len(datos["matriz"][0])
        ).pack(side="left", padx=(0, 18))
        crear_vector_visual(
            fila_datos, datos["vector"], "Vector v"
        ).pack(side="left")

        if datos.get("suma"):
            ttk.Label(
                titulo, text="Primero se calcula u + v:",
                style="AnalysisBody.TLabel"
            ).pack(anchor="w", pady=(10, 3))
            crear_vector_visual(
                titulo, datos["suma"], "u + v"
            ).pack(anchor="w")

        for paso in datos.get("pasos", []):
            tarjeta = self._agregar_seccion_analisis(
                interior,
                paso["titulo"],
                paso.get("descripcion")
            )
            if paso.get("ecuacion"):
                ttk.Label(
                    tarjeta,
                    text=paso["ecuacion"],
                    style="Operation.TLabel",
                    wraplength=650,
                ).pack(anchor="w", pady=(3, 7))
            if paso.get("vector") is not None:
                crear_vector_visual(
                    tarjeta, paso["vector"], paso.get("vector_titulo")
                ).pack(anchor="center", pady=5)
            if paso.get("componentes"):
                for componente in paso["componentes"]:
                    ttk.Label(
                        tarjeta,
                        text=componente,
                        style="AnalysisBody.TLabel",
                        wraplength=650,
                    ).pack(anchor="w", pady=2)

        final = self._agregar_seccion_analisis(
            interior, "Resultado final", datos.get("final_texto")
        )
        crear_vector_visual(
            final, datos["resultado"], "Resultado"
        ).pack(anchor="center", pady=6)

    def _paso_producto_fila(self, fila, vector, numero_fila):
        """Calcula el producto punto de una fila de la matriz con el vector."""
        terminos = " + ".join(
            f"({formatear_numero(a)})({formatear_numero(b)})"
            for a, b in zip(fila, vector)
        )
        resultado = sum(
            (a * b for a, b in zip(fila, vector)), 0
        )
        return (
            f"Fila {numero_fila}: {terminos} = "
            f"{formatear_numero(resultado)}"
        )

    def calcular_matriz_vector(self):
        """Calcula el producto de una matriz por un vector."""
        datos = self.leer_matriz_vector_entries()
        if datos is None:
            return
        matriz, u, v = datos
        try:
            resultado = multiplicar_matriz_vector(matriz, v)
        except ValueError as error:
            messagebox.showerror("Dimensiones incompatibles", str(error))
            return

        columnas = [
            [fila[j] for fila in matriz]
            for j in range(len(v))
        ]
        combinacion = " + ".join(
            f"({formatear_numero(coef)})C{j + 1}"
            for j, coef in enumerate(v)
        )
        componentes = [
            self._paso_producto_fila(fila, v, i + 1)
            for i, fila in enumerate(matriz)
        ]

        datos_resultado = {
            "titulo": "Procedimiento: producto matriz · vector",
            "descripcion": "Se calcula cada componente de A·v mediante el producto fila por columna.",
            "matriz": matriz,
            "vector": v,
            "resultado": resultado,
            "pasos": [
                {
                    "titulo": "Paso 1 — Producto fila por columna",
                    "descripcion": "Cada fila de A se multiplica componente a componente por v y luego se suman los productos.",
                    "componentes": componentes,
                },
                {
                    "titulo": "Paso 2 — Interpretación como combinación lineal",
                    "descripcion": "Los componentes de v funcionan como escalares de las columnas de A.",
                    "ecuacion": f"A·v = {combinacion}",
                },
                {
                    "titulo": "Paso 3 — Columnas de A",
                    "descripcion": "Se identifican las columnas y se multiplican por sus respectivos coeficientes.",
                    "componentes": [
                        f"({formatear_numero(coef)})C{j + 1} = "
                        f"{self.formatear_vector_columna(columna)}"
                        for j, (coef, columna) in enumerate(zip(v, columnas))
                    ],
                },
            ],
            "final_texto": f"Por tanto, A·v = {combinacion}.",
        }
        self.mostrar_resultado_matriz_vector(datos_resultado)

        self.mostrar_analisis_completo({
            "tipo": "Producto matriz · vector",
            "veredicto": "Producto calculado correctamente.",
            "positivo": True,
            "metricas": [
                ("Dimensión de A", f"{len(matriz)}×{len(matriz[0])}"),
                ("Dimensión de v", f"{len(v)} componentes"),
            ],
            "explicacion": "Cada componente del resultado se obtiene con el producto de una fila de A por el vector v. Además, A·v puede interpretarse como una combinación lineal de las columnas de A usando las entradas de v como escalares.",
            "pasos_visuales": [
                {
                    "titulo": "Matriz A y vector v",
                    "matriz": matriz,
                    "numero_variables": len(v),
                    "vector": v,
                    "vector_titulo": "v",
                },
                {
                    "titulo": "Resultado A·v",
                    "vector": resultado,
                    "vector_titulo": "A·v",
                    "descripcion": f"A·v = {combinacion}",
                },
            ],
        }, ir_a_resultados=False)

    def verificar_distributividad_mv(self):
        """Comprueba la propiedad distributiva del producto matriz-vector."""
        datos = self.leer_matriz_vector_entries()
        if datos is None:
            return
        matriz, u, v = datos
        try:
            suma = sumar_vectores(u, v)
            izquierda = multiplicar_matriz_vector(matriz, suma)
            au = multiplicar_matriz_vector(matriz, u)
            av = multiplicar_matriz_vector(matriz, v)
            derecha = sumar_vectores(au, av)
        except ValueError as error:
            messagebox.showerror("Dimensiones incompatibles", str(error))
            return

        cumple = izquierda == derecha
        datos_resultado = {
            "titulo": "Procedimiento: propiedad distributiva",
            "descripcion": "Se verifica A(u + v) = Au + Av calculando ambos lados por separado.",
            "matriz": matriz,
            "vector": v,
            "suma": suma,
            "resultado": izquierda,
            "pasos": [
                {
                    "titulo": "Paso 1 — Sumar los vectores",
                    "ecuacion": "u + v",
                    "vector": suma,
                    "vector_titulo": "u + v",
                },
                {
                    "titulo": "Paso 2 — Calcular A(u + v)",
                    "vector": izquierda,
                    "vector_titulo": "A(u + v)",
                },
                {
                    "titulo": "Paso 3 — Calcular Au y Av",
                    "componentes": [
                        f"Au = {self.formatear_vector_columna(au)}",
                        f"Av = {self.formatear_vector_columna(av)}",
                    ],
                },
                {
                    "titulo": "Paso 4 — Sumar Au + Av",
                    "vector": derecha,
                    "vector_titulo": "Au + Av",
                },
            ],
            "final_texto": (
                "✓ Se cumple A(u + v) = Au + Av."
                if cumple else
                "✗ No coincide; revise las dimensiones y los datos."
            ),
        }
        self.mostrar_resultado_matriz_vector(datos_resultado)

        self.mostrar_analisis_completo({
            "tipo": "Verificación de propiedad distributiva",
            "veredicto": "La propiedad se verifica." if cumple else "La igualdad no coincide.",
            "positivo": cumple,
            "metricas": [
                ("A(u + v)", self.formatear_vector(izquierda)),
                ("Au + Av", self.formatear_vector(derecha)),
            ],
            "explicacion": "La propiedad distributiva del producto matriz–vector establece que multiplicar A por la suma de dos vectores produce el mismo resultado que sumar los productos Au y Av.",
            "pasos_visuales": [
                {"titulo": "u + v", "vector": suma, "vector_titulo": "u + v"},
                {"titulo": "Lado izquierdo", "vector": izquierda, "vector_titulo": "A(u + v)"},
                {"titulo": "Lado derecho", "vector": derecha, "vector_titulo": "Au + Av"},
            ],
        }, ir_a_resultados=False)

    def construir_vista_propiedades(self):
        """Construye el módulo para verificar las 8 propiedades solicitadas,
        más un contraejemplo (A·B = B·A) donde la igualdad puede fallar."""
        self.vista_propiedades = self.nueva_vista()
        self.vista_propiedades.columnconfigure(0, weight=3)
        self.vista_propiedades.columnconfigure(1, weight=2)
        self.vista_propiedades.rowconfigure(1, weight=1)

        izquierda = Tarjeta(
            self.vista_propiedades,
            "Propiedades de matrices y producto matriz–vector",
            "Las mismas matrices y vectores permanecen cargados al cambiar de propiedad."
        )
        izquierda.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 10))
        derecha = Tarjeta(
            self.vista_propiedades,
            "Resultado y dependencias",
            "Se comprueba la igualdad y se explican las condiciones de dimensiones y componentes."
        )
        derecha.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(10, 0))

        config = ttk.Frame(izquierda, style="Card.TFrame")
        config.pack(fill="x", pady=(16, 8))
        ttk.Label(config, text="Filas m", style="CardSubtitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(config, text="Columnas n", style="CardSubtitle.TLabel").grid(row=0, column=2, sticky="w", padx=(15, 0))
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.filas_propiedad, width=5).grid(row=1, column=0, sticky="w")
        ttk.Spinbox(config, from_=1, to=8, textvariable=self.columnas_propiedad, width=5).grid(row=1, column=2, sticky="w", padx=(15, 0))
        ttk.Button(config, text="Generar datos", style="Accent.TButton", command=self.generar_propiedades).grid(row=1, column=4, padx=(18, 0))

        ttk.Label(config, text="Propiedad a verificar", style="CardSubtitle.TLabel").grid(row=2, column=0, sticky="w", pady=(10, 0))
        propiedades = [
            "1. Conmutatividad: A + B = B + A",
            "2. Asociatividad: (A + B) + C = A + (B + C)",
            "3. Identidad aditiva: A + 0 = A",
            "4. Distributiva: r(A + B) = rA + rB",
            "5. Distributiva de escalares: (r + s)A = rA + sA",
            "6. Asociatividad escalar: r(sA) = (rs)A",
            "7. Producto matriz–vector: A(u + v) = Au + Av",
            "8. Homogeneidad matriz–vector: A(cu) = c(Au)",
            "9. ¿Conmutatividad del producto?: A · B = B · A",
        ]
        combo = ttk.Combobox(config, textvariable=self.propiedad_seleccionada, values=propiedades, state="readonly", width=58)
        combo.grid(row=3, column=0, columnspan=5, sticky="ew", pady=4)
        ttk.Button(config, text="Resolver propiedad", style="Accent.TButton", command=self.operar_propiedad).grid(row=3, column=5, padx=(8, 0))

        # El área de entrada de propiedades también es desplazable, igual que
        # el procedimiento paso a paso. Esto evita que matrices, vectores y
        # controles inferiores queden fuera de la pantalla.
        self.marco_propiedades = self._crear_area_desplazable(izquierda)
        self.marco_propiedades.pack_configure(pady=(8, 0))
        self.marco_resultado_propiedad = ttk.Frame(derecha, style="Card.TFrame")
        self.marco_resultado_propiedad.pack(fill="both", expand=True, pady=(16, 0))
        self.generar_propiedades()

    def crear_entradas_propiedad_matriz(self, contenedor, filas, columnas, titulo):
        """Crea las casillas para ingresar una matriz usada en una propiedad."""
        marco = ttk.Frame(contenedor, style="Card.TFrame")
        marco.pack(side="left", padx=(0, 10), pady=5, anchor="n")
        ttk.Label(marco, text=titulo, style="SectionTitle.TLabel").grid(row=0, column=0, columnspan=columnas, sticky="w", pady=(0, 5))
        entradas = []
        for i in range(filas):
            fila = []
            for j in range(columnas):
                e = ttk.Entry(marco, width=6, justify="center")
                e.insert(0, "0")
                e.grid(row=i+1, column=j, padx=2, pady=2)
                fila.append(e)
            entradas.append(fila)
        return entradas

    def crear_entradas_propiedad_vector(self, contenedor, dimension, titulo):
        marco = ttk.Frame(contenedor, style="Card.TFrame")
        marco.pack(side="left", padx=(0, 10), pady=5, anchor="n")
        ttk.Label(marco, text=titulo, style="SectionTitle.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 5))
        entradas = []
        for i in range(dimension):
            e = ttk.Entry(marco, width=6, justify="center")
            e.insert(0, "0")
            e.grid(row=i+1, column=0, padx=2, pady=2)
            entradas.append(e)
        return entradas

    def generar_propiedades(self):
        try:
            m, n = int(self.filas_propiedad.get()), int(self.columnas_propiedad.get())
            if not (1 <= m <= 8 and 1 <= n <= 8):
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Datos inválidos", "Las dimensiones deben estar entre 1 y 8.")
            return
        for widget in self.marco_propiedades.winfo_children():
            widget.destroy()

        fila_superior = ttk.Frame(self.marco_propiedades, style="Card.TFrame")
        fila_superior.pack(fill="x", pady=(4, 8))
        self.prop_a_entries = self.crear_entradas_propiedad_matriz(fila_superior, m, n, "Matriz A")
        self.prop_b_entries = self.crear_entradas_propiedad_matriz(fila_superior, m, n, "Matriz B")
        self.prop_c_entries = self.crear_entradas_propiedad_matriz(fila_superior, m, n, "Matriz C")

        fila_inferior = ttk.Frame(self.marco_propiedades, style="Card.TFrame")
        fila_inferior.pack(fill="x", pady=(5, 8))
        self.prop_u_entries = self.crear_entradas_propiedad_vector(fila_inferior, n, "Vector u")
        self.prop_v_entries = self.crear_entradas_propiedad_vector(fila_inferior, n, "Vector v")

        escalares = ttk.Frame(fila_inferior, style="Card.TFrame")
        escalares.pack(side="left", padx=(8, 0), pady=5, anchor="n")
        for fila, texto, variable in [(0, "r", self.escalar_r), (1, "s", self.escalar_s), (2, "c", self.escalar_c)]:
            ttk.Label(escalares, text=texto, style="CardSubtitle.TLabel").grid(row=fila, column=0, padx=(0, 5), pady=2)
            ttk.Entry(escalares, textvariable=variable, width=7, justify="center").grid(row=fila, column=1, pady=2)

        ttk.Label(
            self.marco_propiedades,
            text=f"Condición base: A, B y C son {m}×{n}; u y v pertenecen a Rⁿ ({n} componentes). Para A·u, las {n} columnas de A deben coincidir con la dimensión del vector.",
            style="CardSubtitle.TLabel", wraplength=720
        ).pack(anchor="w", pady=(6, 0))
        self.preparar_navegacion(self.prop_a_entries + self.prop_b_entries + self.prop_c_entries + [self.prop_u_entries, self.prop_v_entries])
        self.mostrar_resultado_propiedad("Seleccione una propiedad y presione «Resolver propiedad».")

    def leer_prop_matriz(self, entries):
        try:
            return [[leer_fraccion(e.get()) for e in fila] for fila in entries]
        except ValueError as error:
            messagebox.showerror("Entrada inválida", str(error))
            return None

    def leer_prop_vector(self, entries):
        try:
            return [leer_fraccion(e.get()) for e in entries]
        except ValueError as error:
            messagebox.showerror("Entrada inválida", str(error))
            return None

    def mostrar_resultado_propiedad(self, datos):
        for widget in self.marco_resultado_propiedad.winfo_children():
            widget.destroy()

        if isinstance(datos, str):
            ttk.Label(
                self.marco_resultado_propiedad,
                text=datos, style="CardSubtitle.TLabel",
                wraplength=480
            ).pack(anchor="w", pady=20)
            return

        interior = self._crear_area_desplazable(self.marco_resultado_propiedad)
        titulo = self._agregar_seccion_analisis(
            interior, datos["titulo"], datos["detalle"]
        )

        fila = ttk.Frame(titulo, style="Card.TFrame")
        fila.pack(fill="x", pady=8)

        izq = ttk.Frame(fila, style="Card.TFrame")
        izq.pack(side="left", fill="both", expand=True, padx=(0, 10))
        ttk.Label(
            izq, text="Lado izquierdo", style="SectionTitle.TLabel"
        ).pack(anchor="w")
        self._mostrar_valor_visual(izq, datos["izquierda"])

        der = ttk.Frame(fila, style="Card.TFrame")
        der.pack(side="left", fill="both", expand=True, padx=(10, 0))
        ttk.Label(
            der, text="Lado derecho", style="SectionTitle.TLabel"
        ).pack(anchor="w")
        self._mostrar_valor_visual(der, datos["derecha"])

        estado = "✓ Igualdad verificada." if datos["cumple"] else "✗ La igualdad no coincide."
        ttk.Label(
            interior, text=estado,
            style="Status.TLabel" if datos["cumple"] else "StatusBad.TLabel",
            padding=10
        ).pack(anchor="w", pady=(8, 8))

        self._agregar_seccion_analisis(
            interior, "Dependencias de dimensión y componentes",
            datos["dependencias"]
        )

    def _mostrar_valor_visual(self, parent, valor):
        """Muestra matrices o vectores en el panel de propiedades."""
        if isinstance(valor, list) and valor and isinstance(valor[0], list):
            crear_matriz_visual(
                parent, valor, len(valor[0])
            ).pack(anchor="center", pady=6)
        elif isinstance(valor, list):
            crear_vector_visual(
                parent, valor
            ).pack(anchor="center", pady=6)
        else:
            ttk.Label(
                parent, text=str(valor), style="Operation.TLabel"
            ).pack(anchor="center", pady=6)

    def formatear_lado_propiedad(self, valor, es_vector=False):
        """Compatibilidad con versiones anteriores del módulo."""
        if es_vector:
            return self.formatear_vector_columna(valor)
        return "\n".join(formatear_matriz_lineas(valor, len(valor[0])))

    def operar_propiedad(self):
        A = self.leer_prop_matriz(self.prop_a_entries)
        B = self.leer_prop_matriz(self.prop_b_entries)
        C = self.leer_prop_matriz(self.prop_c_entries)
        u = self.leer_prop_vector(self.prop_u_entries)
        v = self.leer_prop_vector(self.prop_v_entries)
        if any(x is None for x in (A, B, C, u, v)):
            return

        try:
            nombre = self.propiedad_seleccionada.get()
            r = leer_fraccion(self.escalar_r.get())
            s = leer_fraccion(self.escalar_s.get())
            c = leer_fraccion(self.escalar_c.get())

            if nombre.startswith("1."):
                izquierda = sumar_matrices(A, B)
                derecha = sumar_matrices(B, A)
                titulo = "Propiedad 1 — Conmutatividad de la suma"
                detalle = "A + B = B + A"
                dep = "A y B deben tener exactamente las mismas dimensiones."
            elif nombre.startswith("2."):
                izquierda = sumar_matrices(sumar_matrices(A, B), C)
                derecha = sumar_matrices(A, sumar_matrices(B, C))
                titulo = "Propiedad 2 — Asociatividad de la suma"
                detalle = "(A + B) + C = A + (B + C)"
                dep = "A, B y C deben tener las mismas filas y columnas."
            elif nombre.startswith("3."):
                cero = [[0 for _ in range(len(A[0]))] for _ in range(len(A))]
                izquierda = sumar_matrices(A, cero)
                derecha = A
                titulo = "Propiedad 3 — Identidad aditiva"
                detalle = "A + 0 = A"
                dep = "La matriz cero debe tener las mismas dimensiones que A."
            elif nombre.startswith("4."):
                izquierda = multiplicar_matriz_escalar(sumar_matrices(A, B), r)
                derecha = sumar_matrices(
                    multiplicar_matriz_escalar(A, r),
                    multiplicar_matriz_escalar(B, r)
                )
                titulo = "Propiedad 4 — Distributividad del escalar"
                detalle = "r(A + B) = rA + rB"
                dep = "A y B deben compartir dimensiones; r es un escalar."
            elif nombre.startswith("5."):
                izquierda = multiplicar_matriz_escalar(A, r + s)
                derecha = sumar_matrices(
                    multiplicar_matriz_escalar(A, r),
                    multiplicar_matriz_escalar(A, s)
                )
                titulo = "Propiedad 5 — Distributividad respecto a escalares"
                detalle = "(r + s)A = rA + sA"
                dep = "r y s son escalares y A conserva sus dimensiones."
            elif nombre.startswith("6."):
                izquierda = multiplicar_matriz_escalar(
                    multiplicar_matriz_escalar(A, s), r
                )
                derecha = multiplicar_matriz_escalar(A, r * s)
                titulo = "Propiedad 6 — Asociatividad de la multiplicación escalar"
                detalle = "r(sA) = (rs)A"
                dep = "r y s son escalares; el producto no cambia las dimensiones de A."
            elif nombre.startswith("7."):
                suma_uv = sumar_vectores(u, v)
                izquierda = multiplicar_matriz_vector(A, suma_uv)
                derecha = sumar_vectores(
                    multiplicar_matriz_vector(A, u),
                    multiplicar_matriz_vector(A, v)
                )
                titulo = "Propiedad 7 — Distributividad del producto matriz–vector"
                detalle = "A(u + v) = Au + Av"
                dep = "u y v deben tener n componentes y A debe ser m×n."
            elif nombre.startswith("8."):
                cu = multiplicar_escalar(u, c)
                izquierda = multiplicar_matriz_vector(A, cu)
                derecha = multiplicar_escalar(
                    multiplicar_matriz_vector(A, u), c
                )
                titulo = "Propiedad 8 — Homogeneidad del producto matriz–vector"
                detalle = "A(cu) = c(Au)"
                dep = "u debe tener n componentes y A debe ser m×n."
            else:
                # A diferencia de las anteriores, esta igualdad NO es una
                # propiedad general: sirve para mostrar un caso donde falla.
                if len(A) != len(A[0]):
                    raise ValueError(
                        "A·B y B·A solo existen a la vez si A y B son cuadradas. "
                        "Genere los datos con filas m = columnas n."
                    )
                izquierda = multiplicar_matrices(A, B)
                derecha = multiplicar_matrices(B, A)
                titulo = "Propiedad 9 — ¿Conmutatividad del producto de matrices?"
                detalle = "A · B = B · A"
                dep = (
                    "A y B deben ser cuadradas (n×n) para que existan A·B y B·A. "
                    "Aun así, en general A·B ≠ B·A: el producto de matrices NO es "
                    "conmutativo, por lo que es normal que esta igualdad no se cumpla."
                )

        except ValueError as error:
            messagebox.showerror("Dimensiones incompatibles", str(error))
            return

        cumple = izquierda == derecha
        datos = {
            "titulo": titulo,
            "detalle": detalle,
            "izquierda": izquierda,
            "derecha": derecha,
            "cumple": cumple,
            "dependencias": dep,
        }
        self.mostrar_resultado_propiedad(datos)

        self.mostrar_analisis_completo({
            "tipo": titulo,
            "veredicto": "La propiedad se cumple." if cumple else "La igualdad no coincide.",
            "positivo": cumple,
            "metricas": [
                ("Igualdad", "Verificada" if cumple else "No coincide"),
                ("Dimensión de A", f"{len(A)}×{len(A[0])}"),
            ],
            "explicacion": f"{detalle}. {dep}",
            "pasos_visuales": [
                {
                    "titulo": "Lado izquierdo",
                    "matriz": izquierda if isinstance(izquierda, list) and izquierda and isinstance(izquierda[0], list) else None,
                    "numero_variables": len(izquierda[0]) if isinstance(izquierda, list) and izquierda and isinstance(izquierda[0], list) else None,
                    "vector": izquierda if isinstance(izquierda, list) and izquierda and not isinstance(izquierda[0], list) else None,
                },
                {
                    "titulo": "Lado derecho",
                    "matriz": derecha if isinstance(derecha, list) and derecha and isinstance(derecha[0], list) else None,
                    "numero_variables": len(derecha[0]) if isinstance(derecha, list) and derecha and isinstance(derecha[0], list) else None,
                    "vector": derecha if isinstance(derecha, list) and derecha and not isinstance(derecha[0], list) else None,
                },
            ],
        }, ir_a_resultados=False)

    def abrir_cargador_ejercicios(self):
        """Abre el cargador desde el título de la barra lateral."""
        ventana = getattr(self, "_ventana_cargador_ejercicios", None)
        if ventana is not None and ventana.winfo_exists():
            ventana.deiconify()
            ventana.lift()
            ventana.focus_force()
            return
        from interfaces.cargador_ejercicios import CargadorEjercicios
        self._ventana_cargador_ejercicios = CargadorEjercicios(self)

    def preparar_ejercicio_catalogo(self, registro):
        """Delega la carga transaccional al adaptador del catálogo JSON."""
        from integracion.adaptadores_cargador import preparar_ejercicio
        return preparar_ejercicio(self, registro)

    def mostrar_vista(self, nombre):
        vistas = {
            "entrada": self.vista_entrada,
            "proceso": self.vista_proceso,
            "resultados": self.vista_resultados,
            "vectores": self.vista_vectores,
            "matrices": self.vista_matrices,
            "matriz_vector": self.vista_matriz_vector,
            "propiedades": self.vista_propiedades,
            "lu": self.vista_lu,
            "metodos_numericos": self.vista_metodos_numericos,
        }
        for vista in vistas.values():
            vista.lower()
        vistas[nombre].lift()
        self.vista_actual = nombre
        self.marcar_sidebar_activa(nombre)

    def generar_matriz(self):
        try:
            ecuaciones = int(self.numero_ecuaciones.get())
            variables = int(self.numero_variables.get())
            if not 1 <= ecuaciones <= 8 or not 1 <= variables <= 8:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Datos inválidos", "Seleccione entre 1 y 8 ecuaciones y entre 1 y 8 variables.")
            return

        for widget in self.marco_entries.winfo_children():
            widget.destroy()

        self.matriz_entries = []

        ttk.Label(self.marco_entries, text="", style="CardSubtitle.TLabel").grid(row=0, column=0, padx=5, pady=5)
        for j in range(variables):
            ttk.Label(self.marco_entries, text=f"x{j + 1}", style="SectionTitle.TLabel").grid(row=0, column=j + 1, padx=5, pady=5)
        ttk.Label(self.marco_entries, text="|", style="SectionTitle.TLabel").grid(row=0, column=variables + 1, padx=10)
        ttk.Label(self.marco_entries, text="b", style="SectionTitle.TLabel").grid(row=0, column=variables + 2, padx=5)

        for i in range(ecuaciones):
            ttk.Label(self.marco_entries, text=f"E{i + 1}", style="CardSubtitle.TLabel").grid(row=i + 1, column=0, padx=5, pady=7)
            fila_entries = []

            for j in range(variables):
                entrada = ttk.Entry(self.marco_entries, width=8, justify="center")
                entrada.insert(0, "0")
                entrada.grid(row=i + 1, column=j + 1, padx=3, pady=5)
                fila_entries.append(entrada)

            ttk.Label(self.marco_entries, text="|", style="SectionTitle.TLabel").grid(row=i + 1, column=variables + 1, padx=10)
            entrada_b = ttk.Entry(self.marco_entries, width=8, justify="center")
            entrada_b.insert(0, "0")
            entrada_b.grid(row=i + 1, column=variables + 2, padx=3, pady=5)
            fila_entries.append(entrada_b)
            self.matriz_entries.append(fila_entries)

        self.preparar_navegacion(self.matriz_entries)
        self.construir_resumen_placeholder()
        self.mostrar_resultado_placeholder()
        self.proceso_titulo.config(text="Primero resuelva un sistema")
        self.proceso_operacion.config(text="Aquí se mostrará la operación elemental aplicada.")
        self.actualizar_texto(self.proceso_texto, "No hay proceso disponible.")

        self.mostrar_vista("entrada")

    def leer_matriz(self):
        try:
            matriz = []
            for fila_entries in self.matriz_entries:
                fila = []
                for entrada in fila_entries:
                    fila.append(leer_fraccion(entrada.get()))
                matriz.append(fila)
            return matriz
        except ValueError as error:
            messagebox.showerror(
                "Entrada inválida",
                f"{error}\n\nEjemplos válidos: 2, -3, 1/2, -5/8 o 0.25.",
            )
            return None

    def mostrar_forma_matricial(self):
        """Muestra Ax=b de forma visual, sin una caja de texto monoespaciada."""
        matriz = self.leer_matriz()
        if matriz is None:
            return

        n = int(self.numero_variables.get())
        if not matriz or any(len(fila) != n + 1 for fila in matriz):
            messagebox.showerror(
                "Datos inválidos",
                "Primero genere una matriz aumentada válida."
            )
            return

        a = [fila[:n] for fila in matriz]
        b = [fila[n] for fila in matriz]
        x = [f"x{i + 1}" for i in range(n)]

        ventana = tk.Toplevel(self.root)
        ventana.title("Forma matricial — Ax = b")
        ventana.geometry("850x620")
        ventana.minsize(720, 520)
        ventana.transient(self.root)

        contenedor = ttk.Frame(ventana, padding=24)
        contenedor.pack(fill="both", expand=True)

        ttk.Label(
            contenedor, text="Forma matricial del sistema",
            style="PageTitle.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            contenedor,
            text="Se separan visualmente A, x y b para mostrar cómo se construye Ax = b.",
            style="ProcessSubtitle.TLabel"
        ).pack(anchor="w", pady=(3, 15))

        cuerpo = ttk.Frame(contenedor, style="Card.TFrame", padding=20)
        cuerpo.pack(fill="both", expand=True)

        fila = ttk.Frame(cuerpo, style="Card.TFrame")
        fila.pack(expand=True)

        marco_a = self._crear_bloque_matriz(fila, "A — Matriz de coeficientes")
        crear_matriz_visual(marco_a, a, n).pack(pady=8)

        ttk.Label(
            fila, text="×", style="PageTitle.TLabel"
        ).pack(side="left", padx=16)

        marco_x = self._crear_bloque_matriz(fila, "x — Vector incógnita")
        cuerpo_x = ttk.Frame(marco_x, style="Matrix.TFrame", padding=8)
        cuerpo_x.pack(pady=8)
        for i, nombre in enumerate(x):
            ttk.Label(
                cuerpo_x, text=nombre, style="MatrixCell.TLabel",
                width=8, anchor="center", padding=(8, 6)
            ).grid(row=i, column=0, padx=2, pady=2)

        ttk.Label(
            fila, text="=", style="PageTitle.TLabel"
        ).pack(side="left", padx=16)

        marco_b = self._crear_bloque_matriz(fila, "b — Términos independientes")
        crear_vector_visual(marco_b, b, vertical=True).pack(pady=8)

        ttk.Label(
            cuerpo,
            text="Por lo tanto, el sistema se representa como  A · x = b.",
            style="Operation.TLabel"
        ).pack(anchor="center", pady=(25, 5))

        ttk.Button(
            contenedor, text="Cerrar",
            command=ventana.destroy
        ).pack(anchor="e", pady=(12, 0))

        self.mostrar_analisis_completo({
            "tipo": "Forma matricial Ax = b",
            "veredicto": "Representación matricial construida correctamente.",
            "positivo": True,
            "metricas": [
                ("Matriz A", f"{len(a)}×{len(a[0])}"),
                ("Vector x", f"{len(x)} incógnitas"),
                ("Vector b", f"{len(b)} términos"),
            ],
            "explicacion": "La matriz A contiene los coeficientes, x contiene las incógnitas y b contiene los términos independientes. Al multiplicar A por x se obtiene el vector b.",
            "pasos_visuales": [
                {"titulo": "Matriz A", "matriz": a, "numero_variables": n},
                {"titulo": "Vector b", "vector": b, "vector_titulo": "b"},
            ],
        }, ir_a_resultados=False)

    def _crear_bloque_matriz(self, parent, titulo):
        marco = ttk.Frame(parent, style="Card.TFrame")
        marco.pack(side="left", padx=6, anchor="center")
        ttk.Label(
            marco, text=titulo, style="SectionTitle.TLabel",
            wraplength=180
        ).pack(anchor="center")
        return marco

    def _resolver_parametro_ejercicio(self):
        """Resuelve simbólicamente el parámetro h del ejercicio 43."""
        registro = getattr(self, "ejercicio_cargado", None) or {}
        if registro.get("solver") != "parameter_linear_combination":
            return False
        from integracion.parametricos import resolver_parametro_generado
        payload = registro["payload"]
        resultado = resolver_parametro_generado(
            payload["vectors"], payload["target"]
        )
        matriz = [
            [str(resultado["matriz_columnas"][i, j])
             for j in range(resultado["matriz_columnas"].cols)]
            for i in range(resultado["matriz_columnas"].rows)
        ]
        objetivo = [str(v) for v in resultado["objetivo_compatible"]]
        coeficientes = [str(v) for v in resultado["coeficientes"]]
        self.mostrar_analisis_completo({
            "tipo": "Pertenencia a espacio generado con parámetro",
            "veredicto": f"El valor requerido es h = {resultado['valor']}.",
            "positivo": True,
            "metricas": [
                ("Parámetro", "h"),
                ("Valor compatible", str(resultado["valor"])),
                ("Coeficientes", "(" + ", ".join(coeficientes) + ")"),
                ("Dimensión del objetivo", len(objetivo)),
            ],
            "explicacion": (
                "Se construye la matriz con los vectores como columnas. "
                "La compatibilidad exige que el objetivo pertenezca al espacio columna; "
                "se calcula el espacio nulo izquierdo y se imponen sus condiciones "
                "de ortogonalidad sobre el vector objetivo. Después se sustituyen "
                "en el sistema las condiciones obtenidas para expresar los coeficientes.\n\n"
                f"Objetivo compatible: ({', '.join(objetivo)}).\n"
                f"Coeficientes de la combinación: ({', '.join(coeficientes)})."
            ),
            "pasos_visuales": [{
                "titulo": "Matriz de vectores generadores",
                "matriz": matriz,
                "numero_variables": len(payload["vectors"]),
            }],
        }, ir_a_resultados=False)
        return True

    def resolver(self):
        if self._resolver_parametro_ejercicio():
            return
        matriz_original = self.leer_matriz()
        if matriz_original is None:
            return

        numero_variables = int(self.numero_variables.get())
        sistema = SistemaEcuaciones(matriz_original, numero_variables)

        escalonada, pivotes, inconsistente, pasos = eliminacion_gaussiana(
            sistema.matriz_aumentada, sistema.numero_variables
        )
        clasificacion, libres = obtener_clasificacion(
            escalonada, numero_variables, pivotes, inconsistente
        )

        solucion = None
        verificacion = None
        if clasificacion == "unica":
            solucion = resolver_solucion_unica(escalonada, numero_variables, pivotes)
            verificacion = verificar_solucion(matriz_original, solucion)

        self.ultimo_resultado = {
            "matriz_original": matriz_original,
            "escalonada": escalonada,
            "pivotes": pivotes,
            "inconsistente": inconsistente,
            "clasificacion": clasificacion,
            "variables_libres": libres,
            "solucion": solucion,
            "verificacion": verificacion,
            "pasos": pasos,
            "metodo": "Gauss",
        }

        self.actualizar_resumen()
        self.mostrar_vista("resultados")

    def resolver_jordan(self):
        if self._resolver_parametro_ejercicio():
            return
        matriz_original = self.leer_matriz()
        if matriz_original is None:
            return

        numero_variables = int(self.numero_variables.get())
        sistema = SistemaEcuaciones(matriz_original, numero_variables)
        reducida, pivotes, inconsistente, pasos = gauss_jordan(
            sistema.matriz_aumentada, sistema.numero_variables
        )
        clasificacion, libres = obtener_clasificacion(
            reducida, numero_variables, pivotes, inconsistente
        )

        solucion = None
        verificacion = None
        if clasificacion == "unica":
            # En Gauss-Jordan la matriz ya está reducida, por lo que la
            # solución se lee directamente de la columna independiente.
            solucion = [reducida[fila][numero_variables] for fila, _ in pivotes]
            verificacion = verificar_solucion(matriz_original, solucion)

        self.ultimo_resultado = {
            "matriz_original": matriz_original,
            "escalonada": reducida,
            "pivotes": pivotes,
            "inconsistente": inconsistente,
            "clasificacion": clasificacion,
            "variables_libres": libres,
            "solucion": solucion,
            "verificacion": verificacion,
            "pasos": pasos,
            "metodo": "Gauss-Jordan",
        }

        self.proceso_titulo.config(text="Proceso Gauss-Jordan")
        self.actualizar_resumen()
        self.mostrar_vista("resultados")


    def actualizar_resumen(self):
        """Construye el análisis completo de un sistema Ax=b."""
        resultado = self.ultimo_resultado
        if not resultado:
            return

        numero_variables = int(self.numero_variables.get())
        clasificacion = resultado["clasificacion"]
        homogeneo = es_homogeneo(resultado["matriz_original"], numero_variables)
        tipo_sistema = "homogéneo (b = 0)" if homogeneo else "heterogéneo (b ≠ 0)"

        if clasificacion == "unica":
            veredicto = f"Sistema {tipo_sistema} consistente determinado: tiene una única solución."
            if homogeneo:
                veredicto += " Es la solución trivial x = 0."
            positivo = True
        elif clasificacion == "infinita":
            veredicto = f"Sistema {tipo_sistema} consistente indeterminado: tiene infinitas soluciones."
            positivo = True
        else:
            veredicto = f"Sistema {tipo_sistema} inconsistente: no tiene solución."
            positivo = False

        pasos_visuales = []
        for i, paso in enumerate(resultado["pasos"], start=1):
            pasos_visuales.append({
                "titulo": f"Paso {i}: {paso['titulo']}",
                "descripcion": paso["operacion"],
                "matriz": paso["matriz"],
                "numero_variables": numero_variables,
            })

        pivotes = resultado["pivotes"]
        libres = resultado["variables_libres"]
        explicacion = (
            f"Se aplicó {resultado['metodo']} sobre la matriz aumentada [A|b]. "
            f"Se identificaron {len(pivotes)} pivote(s) y "
            f"{len(libres)} variable(s) libre(s). "
        )
        if clasificacion == "unica":
            explicacion += (
                "Como existe un pivote para cada variable, la solución es única. "
                "La sustitución en el sistema original "
                + ("fue correcta." if resultado["verificacion"] else "no coincidió; revise los datos.")
            )
        elif clasificacion == "infinita":
            explicacion += (
                "Como hay menos pivotes que variables y no aparece una fila "
                "0 ... 0 | c con c ≠ 0, existen variables libres y por ello infinitas soluciones."
            )
        else:
            explicacion += (
                "Se detectó una fila equivalente a 0 ... 0 | c con c ≠ 0, "
                "por lo que el sistema es incompatible."
            )

        comparacion_referencia = None
        ejercicio_actual = getattr(self, "ejercicio_cargado", None) or {}
        numero_ejercicio = ejercicio_actual.get("id")
        if isinstance(numero_ejercicio, int) and 50 <= numero_ejercicio <= 60:
            comparacion_referencia = comparar_resultado_solver(numero_ejercicio, resultado)
            detalle_comparacion = comparacion_referencia.get("detail", "")
            veredicto += (
                "\nComparación con respuesta de referencia: "
                + ("COINCIDE. " if comparacion_referencia.get("status") == "coincide" else "REVISAR. ")
                + detalle_comparacion
            )
            explicacion += "\n\n" + detalle_comparacion
            cargador = getattr(self, "_ventana_cargador_ejercicios", None)
            if cargador is not None and cargador.winfo_exists():
                cargador.actualizar_resultado_solver(comparacion_referencia, resultado)

        metricas = [
            ("Tipo de sistema", "Homogéneo" if homogeneo else "Heterogéneo"),
            ("Método", resultado["metodo"]),
            ("Pivotes", len(pivotes)),
            ("Variables", numero_variables),
            ("Variables libres", len(libres)),
        ]
        if clasificacion == "unica" and resultado["solucion"] is not None:
            metricas.append((
                "Solución",
                ", ".join(
                    f"x{i+1}={formatear_numero(v)}"
                    for i, v in enumerate(resultado["solucion"])
                )
            ))
        if libres:
            metricas.append((
                "Libres",
                ", ".join(f"x{i+1}" for i in libres)
            ))

        datos = {
            "tipo": "Resolución de sistema Ax = b",
            "veredicto": veredicto,
            "positivo": positivo,
            "metricas": metricas,
            "explicacion": explicacion,
            "pasos_visuales": pasos_visuales,
        }
        self.mostrar_analisis_completo(datos)

        # La matriz final también queda disponible en la vista de procedimiento.
        self.proceso_titulo.config(
            text=f"Resultado final • {resultado['metodo']}"
        )
        self.proceso_operacion.config(
            text=resultado["pasos"][-1]["operacion"]
        )
        for widget in self.proceso_texto.winfo_children():
            widget.destroy()
        self.actualizar_texto(
            self.proceso_texto,
            "\n".join(
                formatear_matriz_lineas(
                    resultado["escalonada"], numero_variables
                )
            )
        )

    def abrir_proceso_jordan(self):
        if not self.ultimo_resultado:
            messagebox.showinfo("Proceso Gauss-Jordan", "Primero resuelva el sistema con el botón «Gauss-Jordan» para mostrar el proceso paso a paso.")
            return
        if self.ultimo_resultado.get("metodo") != "Gauss-Jordan":
            messagebox.showinfo("Proceso Gauss-Jordan", "El resultado actual fue obtenido con Gauss. Presione «Gauss-Jordan» para generar el proceso correspondiente.")
            return
        self.vista_actual = "jordan"
        self.marcar_sidebar_activa("jordan")
        VentanaProceso(self.root, self.ultimo_resultado["pasos"], int(self.numero_variables.get()), titulo="Proceso Gauss-Jordan • Paso a paso")


    def abrir_proceso(self):
        if not self.ultimo_resultado:
            messagebox.showinfo("Proceso Gaussiano", "Primero resuelva un sistema para poder mostrar el proceso paso a paso.")
            return
        self.vista_actual = "proceso"
        self.marcar_sidebar_activa("proceso")
        VentanaProceso(self.root, self.ultimo_resultado["pasos"], int(self.numero_variables.get()), titulo="Proceso Gaussiano • Paso a paso")

    def actualizar_texto(self, widget, texto):
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", texto)
        widget.config(state="disabled")

    def limpiar(self):
        for fila in self.matriz_entries:
            for entrada in fila:
                entrada.delete(0, "end")
                entrada.insert(0, "0")
        self.ultimo_resultado = None
        self.ultimo_analisis = None
        self.construir_resumen_placeholder()
        self.mostrar_resultado_placeholder()
        self.proceso_titulo.config(text="Primero resuelva un sistema")
        self.proceso_operacion.config(text="Aquí se mostrará la operación elemental aplicada.")
        self.actualizar_texto(self.proceso_texto, "No hay proceso disponible.")
        self.mostrar_vista("entrada")

    def mostrar_info(self):
        messagebox.showinfo(
            "Grupo 4",
            "Programa 7 - Calculadora de Álgebra Lineal\n\n"
            "Rafael Antonio Arauz Navarro\n"
            "Patricia del Carmen Oquist Talavera\n"
            "Cristopher Rafael Santana Ríos\n"
            "Blanca Alejandra Zeledón Abea\n\n"
            "Universidad Americana (UAM)\n"
            "Álgebra Lineal (MTM0120)",
        )


def iniciar_aplicacion():
    """Inicializa la aplicación."""
    root = tk.Tk()
    CalculadoraAlgebraLineal(root)
    root.mainloop()
