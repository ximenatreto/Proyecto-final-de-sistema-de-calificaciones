# ===== MENU PRINCIPAL DEL SISTEMA =====

import tkinter as tk
from tkinter import messagebox, ttk

from formulario_consulta import FormularioConsulta
from formulario_registro import FormularioRegistro
from formulario_reportes import FormularioReportes
from sistema_datos import ICONO_MENU, SistemaDatos, cerrar_sesion_desde, maximizar_ventana


class MenuPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.sistema = SistemaDatos()
        self.title("Menu Principal - Sistema de Calificaciones")
        maximizar_ventana(self)
        self.icono_menu = None
        self.crear_menu()
        self.crear_controles()

    def crear_menu(self):
        barra_menu = tk.Menu(self)

        menu_archivo = tk.Menu(barra_menu, tearoff=0)
        menu_archivo.add_command(label="Generar archivos CSV y DB", command=self.generar_archivos)
        menu_archivo.add_command(label="Cerrar sesion", command=lambda: cerrar_sesion_desde(self))
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.destroy)
        barra_menu.add_cascade(label="Archivo", menu=menu_archivo)

        menu_formularios = tk.Menu(barra_menu, tearoff=0)
        menu_formularios.add_command(label="Formulario 1: Registro", command=self.abrir_registro)
        menu_formularios.add_command(label="Formulario 2: Consulta", command=self.abrir_consulta)
        menu_formularios.add_command(label="Formulario 3: Reportes", command=self.abrir_reportes)
        barra_menu.add_cascade(label="Formularios", menu=menu_formularios)

        menu_ayuda = tk.Menu(barra_menu, tearoff=0)
        menu_ayuda.add_command(label="Acerca del sistema", command=self.mostrar_acerca)
        barra_menu.add_cascade(label="Ayuda", menu=menu_ayuda)

        self.config(menu=barra_menu)

    def crear_controles(self):
        contenedor = ttk.Frame(self, padding=30)
        contenedor.pack(fill="both", expand=True)
        contenedor.columnconfigure((0, 1, 2), weight=1)
        contenedor.rowconfigure(2, weight=1)

        banner = tk.Frame(contenedor, bg="#ffffff", highlightbackground="#2b8ca3", highlightthickness=3, padx=24, pady=16)
        banner.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 18))
        banner.columnconfigure(0, weight=1)

        textos = tk.Frame(banner, bg="#ffffff")
        textos.grid(row=0, column=0, sticky="w")

        titulo = tk.Label(textos, text="Sistema de Calificaciones", bg="#ffffff", fg="#2b8ca3", font=("Arial", 32, "bold"))
        titulo.pack(anchor="w")

        subtitulo = tk.Label(
            textos,
            text="Menu principal con formularios separados",
            bg="#ffffff",
            fg="#17324d",
            font=("Arial", 18),
        )
        subtitulo.pack(anchor="w", pady=(4, 0))

        self.icono_menu = tk.PhotoImage(file=ICONO_MENU).subsample(2, 2)
        tk.Label(banner, image=self.icono_menu, bg="#ffffff").grid(row=0, column=1, sticky="e")

        ttk.Button(
            contenedor,
            text="Formulario 1\nRegistro de alumnos",
            command=self.abrir_registro,
        ).grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

        ttk.Button(
            contenedor,
            text="Formulario 2\nConsulta de alumnos",
            command=self.abrir_consulta,
        ).grid(row=2, column=1, sticky="nsew", padx=10, pady=10)

        ttk.Button(
            contenedor,
            text="Formulario 3\nReportes y archivos",
            command=self.abrir_reportes,
        ).grid(row=2, column=2, sticky="nsew", padx=10, pady=10)

        ttk.Button(
            contenedor,
            text="Generar archivos CSV y DB",
            command=self.generar_archivos,
        ).grid(row=3, column=0, columnspan=3, sticky="ew", padx=10, pady=(10, 0))

        ttk.Button(
            contenedor,
            text="Cerrar sesion",
            command=lambda: cerrar_sesion_desde(self),
        ).grid(row=4, column=0, columnspan=3, sticky="ew", padx=10, pady=(10, 0))

    def abrir_registro(self):
        FormularioRegistro(self, self.sistema)

    def abrir_consulta(self):
        FormularioConsulta(self, self.sistema)

    def abrir_reportes(self):
        FormularioReportes(self, self.sistema)

    def generar_archivos(self):
        try:
            self.sistema.generar_archivos()
            messagebox.showinfo("Archivos generados", "Se generaron los 2 CSV y se actualizaron los 3 DB.", parent=self)
        except Exception as error:
            messagebox.showerror("Error", f"No se pudieron generar los archivos: {error}", parent=self)

    def mostrar_acerca(self):
        messagebox.showinfo(
            "Acerca del sistema",
            "Sistema de calificaciones con tres formularios separados.\n"
            "Incluye validaciones, CSV, bases DB y procesamiento de informacion.",
            parent=self,
        )


if __name__ == "__main__":
    app = MenuPrincipal()
    app.mainloop()
