# ===== FORMULARIO 2: CONSULTA DE ALUMNOS =====

import tkinter as tk
from tkinter import ttk

from sistema_datos import (
    COLOR_ENTRADA,
    COLOR_PANEL,
    COLOR_TEXTO,
    FUENTE_TEXTO,
    ICONO_CONSULTA,
    analizar_cambio,
    calcular_promedios_parciales,
    cerrar_sesion_desde,
    maximizar_ventana,
    puntos_faltantes,
)


class FormularioConsulta(tk.Toplevel):
    def __init__(self, master, sistema):
        super().__init__(master)
        self.sistema = sistema
        self.alumnos = []
        self.title("Formulario 2 - Consulta de Alumnos")
        self.icono_consulta = None
        maximizar_ventana(self)
        self.crear_controles()
        self.actualizar_lista()

    def crear_controles(self):
        contenedor = ttk.Frame(self, padding=10)
        contenedor.pack(fill="both", expand=True)
        contenedor.columnconfigure(0, weight=1)
        contenedor.columnconfigure(1, weight=2)
        contenedor.rowconfigure(2, weight=1)

        banner = tk.Frame(contenedor, bg="#ffffff", highlightbackground="#2b8ca3", highlightthickness=2, padx=14, pady=8)
        banner.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        banner.columnconfigure(0, weight=1)

        textos = tk.Frame(banner, bg="#ffffff")
        textos.grid(row=0, column=0, sticky="w")
        tk.Label(
            textos,
            text="Formulario 2 - Consulta de Alumnos",
            bg="#ffffff",
            fg="#2b8ca3",
            font=("Arial", 20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            textos,
            text="Busca alumnos y revisa su rendimiento completo",
            bg="#ffffff",
            fg="#17324d",
            font=("Arial", 12),
        ).pack(anchor="w", pady=(2, 0))

        self.icono_consulta = tk.PhotoImage(file=ICONO_CONSULTA).subsample(4, 4)
        acciones_banner = tk.Frame(banner, bg="#ffffff")
        acciones_banner.grid(row=0, column=1, sticky="e")
        tk.Label(acciones_banner, image=self.icono_consulta, bg="#ffffff").pack()
        ttk.Button(acciones_banner, text="Volver al menu", command=self.destroy, style="Banner.TButton").pack(fill="x", pady=(4, 2))
        ttk.Button(acciones_banner, text="Cerrar sesion", command=lambda: cerrar_sesion_desde(self), style="Banner.TButton").pack(fill="x")

        busqueda = ttk.LabelFrame(contenedor, text="Busqueda", padding=10)
        busqueda.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        busqueda.columnconfigure(1, weight=1)

        self.var_busqueda = tk.StringVar()
        ttk.Label(busqueda, text="Nombre o matricula").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(busqueda, textvariable=self.var_busqueda).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        ttk.Button(busqueda, text="Buscar", command=self.buscar).grid(row=0, column=2, padx=4)
        ttk.Button(busqueda, text="Mostrar todos", command=self.actualizar_lista).grid(row=0, column=3, padx=4)

        lista_box = ttk.LabelFrame(contenedor, text="Lista de alumnos", padding=10)
        lista_box.grid(row=2, column=0, sticky="nsew", padx=(0, 8))
        lista_box.rowconfigure(0, weight=1)
        lista_box.columnconfigure(0, weight=1)

        self.lista = tk.Listbox(
            lista_box,
            font=FUENTE_TEXTO,
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO,
            selectbackground="#bfe3ec",
            selectforeground=COLOR_TEXTO,
        )
        self.lista.grid(row=0, column=0, sticky="nsew")
        self.lista.bind("<<ListboxSelect>>", self.mostrar_detalle)

        barra = ttk.Scrollbar(lista_box, orient="vertical", command=self.lista.yview)
        barra.grid(row=0, column=1, sticky="ns")
        self.lista.configure(yscrollcommand=barra.set)

        detalle_box = ttk.LabelFrame(contenedor, text="Detalle del alumno", padding=10)
        detalle_box.grid(row=2, column=1, sticky="nsew")
        detalle_box.rowconfigure(0, weight=1)
        detalle_box.columnconfigure(0, weight=1)

        self.txt_detalle = tk.Text(
            detalle_box,
            wrap="word",
            font=FUENTE_TEXTO,
            bg=COLOR_ENTRADA,
            fg=COLOR_TEXTO,
            insertbackground=COLOR_TEXTO,
        )
        self.txt_detalle.grid(row=0, column=0, sticky="nsew")
        self.txt_detalle.config(state="disabled")

    def actualizar_lista(self):
        self.alumnos = self.sistema.cargar_alumnos()
        self.lista.delete(0, "end")
        self.var_busqueda.set("")

        for alumno in self.alumnos:
            self.lista.insert(
                "end",
                f"{alumno['grupo']} | {alumno['turno']} | {alumno['materia']} | "
                f"{alumno['matricula']} | {alumno['nombre']} | {alumno['promedio']} | {alumno['estado']}"
            )

    def buscar(self):
        texto = self.var_busqueda.get().strip().lower()
        self.lista.delete(0, "end")

        for alumno in self.alumnos:
            coincide_nombre = texto in alumno["nombre"].lower()
            coincide_matricula = texto in alumno["matricula"].lower()
            if coincide_nombre or coincide_matricula:
                self.lista.insert(
                    "end",
                    f"{alumno['grupo']} | {alumno['turno']} | {alumno['materia']} | "
                    f"{alumno['matricula']} | {alumno['nombre']} | {alumno['promedio']} | {alumno['estado']}"
                )

    def mostrar_detalle(self, _evento=None):
        seleccion = self.lista.curselection()
        if not seleccion:
            return

        linea = self.lista.get(seleccion[0])
        matricula = linea.split("|")[3].strip()
        alumno = next((item for item in self.alumnos if item["matricula"] == matricula), None)
        if alumno is None:
            return

        c = alumno["calificaciones"]
        tareas = alumno.get("tareas_parciales", [alumno["tareas"]] * 3)
        asistencias = alumno.get("asistencias_parciales", [alumno["asistencias"]] * 3)
        promedios_parciales = calcular_promedios_parciales(c, tareas, asistencias)
        detalle = (
            f"Matricula: {alumno['matricula']}\n"
            f"Nombre: {alumno['nombre']}\n"
            f"Grupo: {alumno['grupo']}\n"
            f"Materia: {alumno['materia']}\n"
            f"Turno: {alumno['turno']}\n"
            f"Beca: {alumno['beca']}\n\n"
            f"Parcial 1: {c[0]} | Tareas: {tareas[0]}/20 | Asistencias: {asistencias[0]}/10 | "
            f"Promedio ponderado: {promedios_parciales[0]}\n"
            f"Parcial 2: {c[1]} | Tareas: {tareas[1]}/20 | Asistencias: {asistencias[1]}/10 | "
            f"Promedio ponderado: {promedios_parciales[1]}\n"
            f"Parcial 3: {c[2]} | Tareas: {tareas[2]}/20 | Asistencias: {asistencias[2]}/10 | "
            f"Promedio ponderado: {promedios_parciales[2]}\n\n"
            f"Promedio final: {alumno['promedio']}\n"
            f"Estado: {alumno['estado']}\n"
            f"Rendimiento: {alumno['rendimiento']}\n"
            f"Cambio parcial 1 a 2: {analizar_cambio(c[0], c[1])}\n"
            f"Cambio parcial 2 a 3: {analizar_cambio(c[1], c[2])}\n"
            f"Puntos faltantes: {puntos_faltantes(alumno['promedio'])}\n\n"
            f"Observaciones: {alumno['observaciones']}\n"
            f"Fecha: {alumno['fecha']}"
        )

        self.txt_detalle.config(state="normal")
        self.txt_detalle.delete("1.0", "end")
        self.txt_detalle.insert("1.0", detalle)
        self.txt_detalle.config(state="disabled")
