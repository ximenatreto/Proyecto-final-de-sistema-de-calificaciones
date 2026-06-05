# ===== LOGIN DEL SISTEMA PYGRADE =====

import os
import tkinter as tk
from tkinter import messagebox, ttk

from bienvenida import mostrar_bienvenida


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo_login.png")
LOGO_ORIGINAL_PATH = os.path.join(BASE_DIR, "logo_de_proyecto.png")


# Cada usuario tiene su propia contrasena.
USUARIOS = {
    "eva": "eva123",
    "america": "america123",
    "meredid": "meredid123",
    "kimberly": "kimberly123",
    "gael": "gael123",
    "yosmar": "yosmar123",
}


class LoginPyGrade(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("INICIO DE PYGRADE")
        self.minsize(1000, 650)

        try:
            self.state("zoomed")
        except Exception:
            self.attributes("-fullscreen", True)

        self.paletas = [
            {
                "fondo": "#eaf7fb",
                "panel": "#ffffff",
                "acento": "#176b87",
                "boton": "#cdeef5",
                "boton_activo": "#a9dce8",
                "texto": "#17324d",
            },
            {
                "fondo": "#fff8df",
                "panel": "#ffffff",
                "acento": "#d4a500",
                "boton": "#ffef9c",
                "boton_activo": "#ffe46b",
                "texto": "#2d2a18",
            },
            {
                "fondo": "#edf9ef",
                "panel": "#ffffff",
                "acento": "#2f8f5b",
                "boton": "#d7f2df",
                "boton_activo": "#b9e7c8",
                "texto": "#17351f",
            },
        ]
        self.indice_color = 0
        self.logo = None

        self.crear_estilos()
        self.crear_controles()
        self.aplicar_paleta()
        self.animar_colores()

    def crear_estilos(self):
        self.estilo = ttk.Style(self)
        try:
            self.estilo.theme_use("clam")
        except Exception:
            pass

        self.option_add("*Font", ("Arial", 17))
        self.option_add("*Menu.Font", ("Arial", 16))

    def crear_controles(self):
        self.contenedor = tk.Frame(self, padx=38, pady=34)
        self.contenedor.pack(fill="both", expand=True)
        self.contenedor.columnconfigure(0, weight=1)
        self.contenedor.columnconfigure(1, weight=1)
        self.contenedor.rowconfigure(0, weight=1)

        self.panel_logo = tk.Frame(self.contenedor, padx=24, pady=24, highlightthickness=3)
        self.panel_logo.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        self.panel_logo.rowconfigure(0, weight=1)
        self.panel_logo.columnconfigure(0, weight=1)

        self.cargar_logo()
        self.label_logo = tk.Label(self.panel_logo, image=self.logo)
        self.label_logo.grid(row=0, column=0, sticky="nsew")

        self.label_nombre = tk.Label(
            self.panel_logo,
            text="PYGRADE",
            font=("Consolas", 32, "bold"),
        )
        self.label_nombre.grid(row=1, column=0, pady=(16, 0))

        self.panel_login = tk.Frame(self.contenedor, padx=42, pady=38, highlightthickness=3)
        self.panel_login.grid(row=0, column=1, sticky="nsew", padx=(16, 0))
        self.panel_login.columnconfigure(0, weight=1)

        self.titulo = tk.Label(
            self.panel_login,
            text="INICIO DE PYGRADE",
            font=("Consolas", 34, "bold"),
        )
        self.titulo.grid(row=0, column=0, sticky="ew", pady=(0, 28))

        self.label_usuario = tk.Label(self.panel_login, text="Usuario", font=("Arial", 19, "bold"), anchor="w")
        self.label_usuario.grid(row=1, column=0, sticky="ew", pady=(0, 6))

        self.entrada_usuario = tk.Entry(self.panel_login, font=("Arial", 20), relief="solid", bd=1)
        self.entrada_usuario.grid(row=2, column=0, sticky="ew", ipady=8, pady=(0, 18))

        self.label_password = tk.Label(self.panel_login, text="Contraseña", font=("Arial", 19, "bold"), anchor="w")
        self.label_password.grid(row=3, column=0, sticky="ew", pady=(0, 6))

        self.entrada_password = tk.Entry(self.panel_login, font=("Arial", 20), show="*", relief="solid", bd=1)
        self.entrada_password.grid(row=4, column=0, sticky="ew", ipady=8, pady=(0, 10))

        self.var_mostrar = tk.BooleanVar(value=False)
        self.check_mostrar = tk.Checkbutton(
            self.panel_login,
            text="Mostrar contraseña",
            variable=self.var_mostrar,
            command=self.cambiar_visibilidad_password,
            font=("Arial", 16),
            activebackground="#ffffff",
        )
        self.check_mostrar.grid(row=5, column=0, sticky="w", pady=(0, 14))

        self.estado = tk.Label(self.panel_login, text="", font=("Arial", 16, "bold"))
        self.estado.grid(row=6, column=0, sticky="ew", pady=(0, 8))

        self.barra = ttk.Progressbar(self.panel_login, orient="horizontal", mode="determinate", maximum=100)
        self.barra.grid(row=7, column=0, sticky="ew", pady=(0, 18))

        self.boton = tk.Button(
            self.panel_login,
            text="ENTRAR",
            font=("Arial", 20, "bold"),
            cursor="hand2",
            relief="flat",
            command=self.login,
        )
        self.boton.grid(row=8, column=0, sticky="ew", ipady=10, pady=(4, 10))

        self.boton_salir = tk.Button(
            self.panel_login,
            text="SALIR",
            font=("Arial", 16, "bold"),
            cursor="hand2",
            relief="flat",
            command=self.destroy,
        )
        self.boton_salir.grid(row=9, column=0, sticky="ew", ipady=6)

        self.entrada_usuario.focus()
        self.bind("<Return>", lambda _evento: self.login())

    def cargar_logo(self):
        try:
            ruta = LOGO_PATH if os.path.exists(LOGO_PATH) else LOGO_ORIGINAL_PATH
            imagen = tk.PhotoImage(file=ruta)
            ancho = max(imagen.width(), 1)
            alto = max(imagen.height(), 1)
            factor = max(ancho // 520, alto // 520, 1)
            self.logo = imagen.subsample(factor, factor)
        except Exception:
            self.logo = tk.PhotoImage(width=420, height=420)

    def aplicar_paleta(self):
        paleta = self.paletas[self.indice_color]
        self.configure(bg=paleta["fondo"])
        self.contenedor.configure(bg=paleta["fondo"])
        self.panel_logo.configure(bg=paleta["panel"], highlightbackground=paleta["acento"])
        self.panel_login.configure(bg=paleta["panel"], highlightbackground=paleta["acento"])

        for etiqueta in [
            self.label_logo,
            self.label_nombre,
            self.titulo,
            self.label_usuario,
            self.label_password,
            self.estado,
            self.check_mostrar,
        ]:
            etiqueta.configure(bg=paleta["panel"])

        self.label_nombre.configure(fg=paleta["acento"])
        self.titulo.configure(fg=paleta["acento"])
        self.label_usuario.configure(fg=paleta["texto"])
        self.label_password.configure(fg=paleta["texto"])
        self.estado.configure(fg=paleta["acento"])
        self.check_mostrar.configure(fg=paleta["texto"], selectcolor=paleta["panel"])

        self.entrada_usuario.configure(bg="#f9fdff", fg=paleta["texto"], insertbackground=paleta["texto"])
        self.entrada_password.configure(bg="#f9fdff", fg=paleta["texto"], insertbackground=paleta["texto"])

        self.boton.configure(bg=paleta["boton"], fg=paleta["texto"], activebackground=paleta["boton_activo"])
        self.boton_salir.configure(bg="#f2f6f8", fg=paleta["texto"], activebackground=paleta["boton_activo"])

        self.estilo.configure(
            "TProgressbar",
            troughcolor="#edf3f5",
            background=paleta["acento"],
            bordercolor=paleta["panel"],
            lightcolor=paleta["acento"],
            darkcolor=paleta["acento"],
        )

    def animar_colores(self):
        self.indice_color = (self.indice_color + 1) % len(self.paletas)
        self.aplicar_paleta()
        self.after(1400, self.animar_colores)

    def cambiar_visibilidad_password(self):
        if self.var_mostrar.get():
            self.entrada_password.config(show="")
        else:
            self.entrada_password.config(show="*")

    def login(self):
        usuario = self.entrada_usuario.get().strip().lower()
        password = self.entrada_password.get().strip()

        if not usuario or not password:
            messagebox.showwarning("Validacion", "Debes escribir usuario y contrasena.", parent=self)
            return

        if usuario not in USUARIOS:
            messagebox.showerror("Error", "El usuario no esta registrado.", parent=self)
            return

        if USUARIOS[usuario] != password:
            messagebox.showerror("Error", "La contrasena es incorrecta.", parent=self)
            return

        self.estado.config(text="Acceso concedido")
        self.boton.config(state="disabled")
        self.barra["value"] = 0
        self.animar_barra(usuario, 0)

    def animar_barra(self, usuario, valor):
        self.barra["value"] = valor
        if valor < 100:
            self.after(18, lambda: self.animar_barra(usuario, valor + 2))
        else:
            self.boton.config(state="normal")
            self.withdraw()
            mostrar_bienvenida(self, usuario, self.abrir_sistema)

    def abrir_sistema(self):
        self.destroy()
        from main import MenuPrincipal

        app = MenuPrincipal()
        app.mainloop()


if __name__ == "__main__":
    app = LoginPyGrade()
    app.mainloop()
