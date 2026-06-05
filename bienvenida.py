# ===== SCRIPT DE BIENVENIDA CON VOZ =====

import os
import threading
import tkinter as tk
from tkinter import ttk
from datetime import datetime

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


MUJERES = ["eva", "america", "meredid", "kimberly"]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo_de_proyecto.png")
LOGO_DIFUMINADO_PATH = os.path.join(BASE_DIR, "logo_bienvenida_difuminado.png")
LOGO_FONDO_PATH = os.path.join(BASE_DIR, "logo_bienvenida_fondo.png")


def hablar(texto):
    if pyttsx3 is None:
        return

    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 150)
        engine.say(texto)
        engine.runAndWait()
    except Exception:
        return


class VentanaBienvenida(tk.Toplevel):
    def __init__(self, master, usuario, accion_entrar=None):
        super().__init__(master)
        self.usuario = usuario
        self.accion_entrar = accion_entrar
        self.title("Bienvenida a PyGrade")
        self.configure(bg="#eaf7fb")
        self.minsize(900, 500)

        try:
            self.state("zoomed")
        except Exception:
            self.attributes("-fullscreen", True)

        if usuario in MUJERES:
            self.saludo = "BIENVENIDA"
            self.voz = "Bienvenida"
        else:
            self.saludo = "BIENVENIDO"
            self.voz = "Bienvenido"

        self.texto_completo = f"{self.saludo} {usuario.upper()}"
        self.texto_mostrado = ""
        self.indice = 0
        self.progreso = 0
        self.logo = None

        self.crear_controles()
        self.iniciar_voz()
        self.animar_texto()
        self.animar_carga()

    def crear_controles(self):
        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except Exception:
            pass

        estilo.configure("TButton", font=("Arial", 18, "bold"), padding=(18, 12))
        estilo.configure(
            "TProgressbar",
            troughcolor="#edf3f5",
            background="#f0c400",
            bordercolor="#eaf7fb",
            lightcolor="#f0c400",
            darkcolor="#176b87",
        )

        self.cargar_logo()
        self.canvas = tk.Canvas(self, bg="#eaf7fb", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.logo_item = self.canvas.create_image(0, 0, image=self.logo, anchor="center")
        self.sombra_item = self.canvas.create_text(
            0,
            0,
            text="",
            fill="#ffffff",
            font=("Consolas", 58, "bold"),
            anchor="center",
            justify="center",
        )
        self.mensaje_item = self.canvas.create_text(
            0,
            0,
            text="",
            fill="#176b87",
            font=("Consolas", 58, "bold"),
            anchor="center",
            justify="center",
        )

        self.acceso_item = self.canvas.create_text(
            0,
            0,
            text="Acceso concedido al sistema PyGrade",
            fill="#17324d",
            font=("Arial", 26, "bold"),
            anchor="center",
        )

        self.frase_item = self.canvas.create_text(
            0,
            0,
            text="Gestiona calificaciones, reportes y alumnos de forma sencilla",
            fill="#31566b",
            font=("Arial", 20),
            anchor="center",
        )

        fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        self.fecha_item = self.canvas.create_text(
            0,
            0,
            text=f"Fecha de acceso: {fecha}",
            anchor="center",
            fill="#31566b",
            font=("Arial", 18),
        )

        self.carga_item = self.canvas.create_text(
            0,
            0,
            text="Preparando sistema de calificaciones...",
            fill="#17324d",
            font=("Arial", 22, "bold"),
            anchor="center",
        )

        self.barra = ttk.Progressbar(self.canvas, orient="horizontal", mode="determinate", maximum=100)
        self.barra_item = self.canvas.create_window(0, 0, window=self.barra, anchor="center", width=720)

        self.boton_entrar = ttk.Button(self.canvas, text="Entrar al sistema", command=self.entrar_al_sistema, state="disabled")
        self.boton_item = self.canvas.create_window(0, 0, window=self.boton_entrar, anchor="center")

        self.canvas.bind("<Configure>", self.posicionar_elementos)

    def cargar_logo(self):
        try:
            if os.path.exists(LOGO_FONDO_PATH):
                ruta = LOGO_FONDO_PATH
            elif os.path.exists(LOGO_DIFUMINADO_PATH):
                ruta = LOGO_DIFUMINADO_PATH
            else:
                ruta = LOGO_PATH
            imagen = tk.PhotoImage(file=ruta)
            ancho = max(imagen.width(), 1)
            alto = max(imagen.height(), 1)
            factor = max(ancho // 760, alto // 760, 1)
            self.logo = imagen.subsample(factor, factor)
        except Exception:
            self.logo = tk.PhotoImage(width=760, height=760)

    def posicionar_elementos(self, evento=None):
        ancho = self.canvas.winfo_width()
        alto = self.canvas.winfo_height()
        centro_x = ancho / 2
        centro_y = alto / 2
        max_text_width = max(600, ancho * 0.86)

        self.canvas.coords(self.logo_item, centro_x, centro_y - 25)
        self.canvas.coords(self.sombra_item, centro_x + 3, centro_y - 55 + 3)
        self.canvas.coords(self.mensaje_item, centro_x, centro_y - 55)
        self.canvas.coords(self.acceso_item, centro_x, centro_y + 62)
        self.canvas.coords(self.frase_item, centro_x, centro_y + 108)
        self.canvas.coords(self.fecha_item, centro_x, centro_y + 150)
        self.canvas.coords(self.carga_item, centro_x, centro_y + 210)
        self.canvas.coords(self.barra_item, centro_x, centro_y + 255)
        self.canvas.coords(self.boton_item, centro_x, centro_y + 325)
        self.canvas.itemconfigure(self.sombra_item, width=max_text_width)
        self.canvas.itemconfigure(self.mensaje_item, width=max_text_width)
        self.canvas.itemconfigure(self.frase_item, width=max_text_width)
        self.canvas.itemconfigure(self.barra_item, width=min(760, max(420, ancho * 0.58)))

    def iniciar_voz(self):
        threading.Thread(
            target=hablar,
            args=(f"{self.voz} {self.usuario}",),
            daemon=True,
        ).start()

    def animar_texto(self):
        if self.indice < len(self.texto_completo):
            self.texto_mostrado += self.texto_completo[self.indice]
            self.canvas.itemconfigure(self.sombra_item, text=self.texto_mostrado)
            self.canvas.itemconfigure(self.mensaje_item, text=self.texto_mostrado)
            self.indice += 1
            self.after(80, self.animar_texto)

    def animar_carga(self):
        self.barra["value"] = self.progreso

        if self.progreso < 100:
            self.progreso += 2
            self.after(45, self.animar_carga)
        else:
            self.canvas.itemconfigure(self.carga_item, text="Sistema listo para iniciar")
            self.boton_entrar.config(state="normal")

    def entrar_al_sistema(self):
        self.destroy()
        if self.accion_entrar is not None:
            self.accion_entrar()


def mostrar_bienvenida(master, usuario, accion_entrar=None):
    VentanaBienvenida(master, usuario, accion_entrar)
