# ===== FORMULARIO 3: REPORTES Y ARCHIVOS =====

import os
import tkinter as tk
from tkinter import messagebox, ttk

from sistema_datos import (
    COLOR_ENTRADA,
    COLOR_TEXTO,
    CSV_ALUMNOS,
    CSV_DB_ALUMNOS,
    CSV_DB_ESTADISTICAS,
    CSV_DB_HISTORIAL,
    CSV_RESUMEN,
    DB_ALUMNOS,
    DB_ESTADISTICAS,
    DB_HISTORIAL,
    FUENTE_TEXTO,
    ICONO_REPORTES,
    cerrar_sesion_desde,
    maximizar_ventana,
)


class FormularioReportes(tk.Toplevel):
    def __init__(self, master, sistema):
        super().__init__(master)
        self.sistema = sistema
        self.title("Formulario 3 - Reportes y Archivos")
        self.icono_reportes = None
        maximizar_ventana(self)
        self.crear_controles()
        self.actualizar()

    def crear_controles(self):
        contenedor = ttk.Frame(self, padding=10)
        contenedor.pack(fill="both", expand=True)
        contenedor.columnconfigure(0, weight=1)
        contenedor.columnconfigure(1, weight=1)
        contenedor.rowconfigure(1, weight=1)

        banner = tk.Frame(contenedor, bg="#ffffff", highlightbackground="#2b8ca3", highlightthickness=2, padx=14, pady=8)
        banner.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        banner.columnconfigure(0, weight=1)

        textos = tk.Frame(banner, bg="#ffffff")
        textos.grid(row=0, column=0, sticky="w")
        tk.Label(
            textos,
            text="Formulario 3 - Reportes y Archivos",
            bg="#ffffff",
            fg="#2b8ca3",
            font=("Arial", 20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            textos,
            text="Genera CSV, bases de datos y resumen del grupo",
            bg="#ffffff",
            fg="#17324d",
            font=("Arial", 12),
        ).pack(anchor="w", pady=(2, 0))

        self.icono_reportes = tk.PhotoImage(file=ICONO_REPORTES).subsample(4, 4)
        acciones_banner = tk.Frame(banner, bg="#ffffff")
        acciones_banner.grid(row=0, column=1, sticky="e")
        tk.Label(acciones_banner, image=self.icono_reportes, bg="#ffffff").pack()
        ttk.Button(acciones_banner, text="Volver al menu", command=self.destroy, style="Banner.TButton").pack(fill="x", pady=(4, 2))
        ttk.Button(acciones_banner, text="Cerrar sesion", command=lambda: cerrar_sesion_desde(self), style="Banner.TButton").pack(fill="x")

        resumen_box = ttk.LabelFrame(contenedor, text="Resumen del grupo", padding=12)
        resumen_box.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        resumen_box.rowconfigure(0, weight=1)
        resumen_box.columnconfigure(0, weight=1)

        self.txt_resumen = tk.Text(
            resumen_box,
            wrap="word",
            font=FUENTE_TEXTO,
            bg=COLOR_ENTRADA,
            fg=COLOR_TEXTO,
            insertbackground=COLOR_TEXTO,
        )
        self.txt_resumen.grid(row=0, column=0, sticky="nsew")
        self.txt_resumen.config(state="disabled")

        archivos_box = ttk.LabelFrame(contenedor, text="Generacion de archivos", padding=12)
        archivos_box.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        archivos_box.rowconfigure(1, weight=1)
        archivos_box.columnconfigure(0, weight=1)

        botones = ttk.Frame(archivos_box)
        botones.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        botones.columnconfigure((0, 1, 2), weight=1)

        ttk.Button(botones, text="Generar CSV y DB", command=self.generar_archivos).grid(row=0, column=0, sticky="ew", padx=4)
        ttk.Button(botones, text="Cargar ejemplos", command=self.cargar_ejemplos).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(botones, text="Actualizar", command=self.actualizar).grid(row=0, column=2, sticky="ew", padx=4)

        self.txt_archivos = tk.Text(
            archivos_box,
            wrap="word",
            font=FUENTE_TEXTO,
            bg=COLOR_ENTRADA,
            fg=COLOR_TEXTO,
            insertbackground=COLOR_TEXTO,
        )
        self.txt_archivos.grid(row=1, column=0, sticky="nsew")
        self.txt_archivos.config(state="disabled")

    def generar_archivos(self):
        try:
            self.sistema.generar_archivos()
            self.actualizar()
            messagebox.showinfo("Archivos generados", "Se generaron los CSV y se actualizaron las bases DB.", parent=self)
        except Exception as error:
            messagebox.showerror("Error", f"No se pudieron generar los archivos: {error}", parent=self)

    def cargar_ejemplos(self):
        try:
            self.sistema.cargar_datos_ejemplo()
            self.actualizar()
            messagebox.showinfo("Datos cargados", "Se cargaron datos de ejemplo.", parent=self)
        except Exception as error:
            messagebox.showerror("Error", f"No se pudieron cargar ejemplos: {error}", parent=self)

    def actualizar(self):
        resumen = self.sistema.obtener_resumen()
        texto_resumen = (
            f"Total de alumnos: {resumen['total']}\n"
            f"Aprobados: {resumen['aprobados']}\n"
            f"Reprobados: {resumen['reprobados']}\n"
            f"Promedio general: {resumen['promedio_general']}\n"
            f"Promedio mas alto: {resumen['promedio_mayor']}\n"
            f"Promedio mas bajo: {resumen['promedio_menor']}\n\n"
            "Archivos requeridos por el proyecto:\n"
            "1. alumnos_calificaciones.csv\n"
            "2. resumen_grupo.csv\n"
            "3. tabla_alumnos_db.csv\n"
            "4. tabla_historial_db.csv\n"
            "5. tabla_estadisticas_db.csv\n"
            "6. alumnos.db\n"
            "7. historial.db\n"
            "8. estadisticas.db\n"
        )

        archivos = [
            CSV_ALUMNOS,
            CSV_RESUMEN,
            CSV_DB_ALUMNOS,
            CSV_DB_HISTORIAL,
            CSV_DB_ESTADISTICAS,
            DB_ALUMNOS,
            DB_HISTORIAL,
            DB_ESTADISTICAS,
        ]
        texto_archivos = "Ubicacion de archivos generados:\n\n"
        for archivo in archivos:
            estado = "EXISTE" if os.path.exists(archivo) else "PENDIENTE"
            texto_archivos += f"{estado}: {archivo}\n"

        self.txt_resumen.config(state="normal")
        self.txt_resumen.delete("1.0", "end")
        self.txt_resumen.insert("1.0", texto_resumen)
        self.txt_resumen.config(state="disabled")

        self.txt_archivos.config(state="normal")
        self.txt_archivos.delete("1.0", "end")
        self.txt_archivos.insert("1.0", texto_archivos)
        self.txt_archivos.config(state="disabled")
