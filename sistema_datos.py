# ===== DATOS Y FUNCIONES DEL SISTEMA =====

import csv
import gc
import os
import sqlite3
import statistics
import time
from datetime import datetime
from tkinter import ttk


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_ALUMNOS = os.path.join(BASE_DIR, "alumnos_calificaciones.csv")
CSV_RESUMEN = os.path.join(BASE_DIR, "resumen_grupo.csv")
CSV_DB_ALUMNOS = os.path.join(BASE_DIR, "tabla_alumnos_db.csv")
CSV_DB_HISTORIAL = os.path.join(BASE_DIR, "tabla_historial_db.csv")
CSV_DB_ESTADISTICAS = os.path.join(BASE_DIR, "tabla_estadisticas_db.csv")

DB_ALUMNOS = os.path.join(BASE_DIR, "alumnos.db")
DB_HISTORIAL = os.path.join(BASE_DIR, "historial.db")
DB_ESTADISTICAS = os.path.join(BASE_DIR, "estadisticas.db")

ICONO_MENU = os.path.join(BASE_DIR, "icono_menu.png")
ICONO_REGISTRO = os.path.join(BASE_DIR, "icono_registro.png")
ICONO_CONSULTA = os.path.join(BASE_DIR, "icono_consulta.png")
ICONO_REPORTES = os.path.join(BASE_DIR, "icono_reportes.png")

COLOR_FONDO = "#eaf6f8"
COLOR_PANEL = "#ffffff"
COLOR_TEXTO = "#17324d"
COLOR_ACENTO = "#2b8ca3"
COLOR_BOTON = "#d7eef4"
COLOR_BOTON_ACTIVO = "#bfe3ec"
COLOR_ENTRADA = "#f9fdff"

FUENTE_NORMAL = ("Arial", 15)
FUENTE_TITULO = ("Arial", 30, "bold")
FUENTE_SUBTITULO = ("Arial", 17)
FUENTE_GRUPO = ("Arial", 17, "bold")
FUENTE_BOTON = ("Arial", 16, "bold")
FUENTE_TEXTO = ("Consolas", 14)

GRUPOS_DISPONIBLES = [
    "2A-Agropecuario",
    "2B-Agropecuario",
    "2C-Agropecuario",
    "2A- Agromatica",
    "4A-Agropecuario",
    "4B-Agropecuario",
    "4A-Ofimatica",
    "4B-Ofimatica",
    "6A-Agropecuario",
    "6B-Agropecuario",
    "6A-Ofimatica",
    "6B-Ofimatica",
]


def fecha_actual():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def validar_rango(valor, minimo, maximo, nombre):
    try:
        numero = float(valor)
    except ValueError:
        raise ValueError(f"{nombre} debe ser un numero.")

    if numero < minimo or numero > maximo:
        raise ValueError(f"{nombre} debe estar entre {minimo} y {maximo}.")

    return numero


def validar_matricula_texto(texto):
    return texto.isdigit() and len(texto) == 6


def normalizar_lista_evaluacion(valor, cantidad=3):
    if isinstance(valor, (list, tuple)):
        datos = list(valor)
    else:
        datos = [valor] * cantidad

    if len(datos) < cantidad:
        datos.extend([0] * (cantidad - len(datos)))

    return datos[:cantidad]


def calcular_promedios_parciales(calificaciones, tareas, asistencias):
    calificaciones = normalizar_lista_evaluacion(calificaciones)
    tareas = normalizar_lista_evaluacion(tareas)
    asistencias = normalizar_lista_evaluacion(asistencias)

    promedios = []
    for calificacion, tareas_parcial, asistencias_parcial in zip(calificaciones, tareas, asistencias):
        tareas_norm = (tareas_parcial / 20) * 10
        asistencias_norm = (asistencias_parcial / 10) * 10
        promedio = (calificacion * 0.70) + (tareas_norm * 0.20) + (asistencias_norm * 0.10)
        promedios.append(round(promedio, 2))

    return promedios


def calcular_promedio(calificaciones, tareas, asistencias):
    promedios_parciales = calcular_promedios_parciales(calificaciones, tareas, asistencias)
    return round(sum(promedios_parciales) / len(promedios_parciales), 2)


def evaluar_aprobacion(promedio):
    if promedio >= 6:
        return "APROBADO"
    return "REPROBADO"


def clasificar_rendimiento(promedio):
    if promedio >= 9:
        return "Excelente"
    if promedio >= 7:
        return "Bueno"
    if promedio >= 6:
        return "Suficiente"
    return "Insuficiente"


def analizar_cambio(a, b):
    if b > a:
        return "Subio"
    if b < a:
        return "Bajo"
    return "Sin cambio"


def puntos_faltantes(promedio):
    if promedio < 6:
        return round(6 - promedio, 2)
    return 0


class SistemaDatos:
    def __init__(self):
        self.crear_bases_datos()

    def crear_bases_datos(self):
        with sqlite3.connect(DB_ALUMNOS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS alumnos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricula TEXT UNIQUE,
                    nombre TEXT,
                    grupo TEXT,
                    materia TEXT,
                    turno TEXT,
                    parcial1 REAL,
                    parcial2 REAL,
                    parcial3 REAL,
                    tareas INTEGER,
                    asistencias INTEGER,
                    tareas1 INTEGER DEFAULT 0,
                    tareas2 INTEGER DEFAULT 0,
                    tareas3 INTEGER DEFAULT 0,
                    asistencias1 INTEGER DEFAULT 0,
                    asistencias2 INTEGER DEFAULT 0,
                    asistencias3 INTEGER DEFAULT 0,
                    promedio REAL,
                    estado TEXT,
                    rendimiento TEXT,
                    beca TEXT,
                    observaciones TEXT,
                    fecha TEXT
                )
                """
            )
            self.asegurar_columnas_alumnos(cursor)
            self.corregir_nombres_grupos(cursor)
            self.crear_orden_alumnos(cursor)

        with sqlite3.connect(DB_HISTORIAL) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS historial (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricula TEXT,
                    nombre TEXT,
                    accion TEXT,
                    promedio REAL,
                    fecha TEXT
                )
                """
            )

        with sqlite3.connect(DB_ESTADISTICAS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS estadisticas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT,
                    total_alumnos INTEGER,
                    aprobados INTEGER,
                    reprobados INTEGER,
                    promedio_general REAL,
                    promedio_mayor REAL,
                    promedio_menor REAL
                )
                """
            )

    def asegurar_columnas_alumnos(self, cursor):
        cursor.execute("PRAGMA table_info(alumnos)")
        columnas = {fila[1] for fila in cursor.fetchall()}
        nuevas_columnas = {
            "tareas1": "INTEGER DEFAULT 0",
            "tareas2": "INTEGER DEFAULT 0",
            "tareas3": "INTEGER DEFAULT 0",
            "asistencias1": "INTEGER DEFAULT 0",
            "asistencias2": "INTEGER DEFAULT 0",
            "asistencias3": "INTEGER DEFAULT 0",
        }

        for columna, definicion in nuevas_columnas.items():
            if columna not in columnas:
                cursor.execute(f"ALTER TABLE alumnos ADD COLUMN {columna} {definicion}")

        cursor.execute(
            """
            UPDATE alumnos
            SET tareas1 = tareas,
                tareas2 = tareas,
                tareas3 = tareas,
                asistencias1 = asistencias,
                asistencias2 = asistencias,
                asistencias3 = asistencias
            WHERE tareas1 = 0
              AND tareas2 = 0
              AND tareas3 = 0
              AND asistencias1 = 0
              AND asistencias2 = 0
              AND asistencias3 = 0
              AND (tareas > 0 OR asistencias > 0)
            """
        )

    def crear_orden_alumnos(self, cursor):
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_alumnos_orden
            ON alumnos (grupo, materia, turno, nombre)
            """
        )

    def corregir_nombres_grupos(self, cursor):
        correcciones = {
            "2A-Ageropecuario": "2A-Agropecuario",
            "2B-Ageropecuario": "2B-Agropecuario",
            "2C-Ageropecuario": "2C-Agropecuario",
            "2A-Agromatica": "2A- Agromatica",
            "4A-Ageropecuario": "4A-Agropecuario",
            "4B-Ageropecuario": "4B-Agropecuario",
            "6A-Ageropecuario": "6A-Agropecuario",
            "6B-Ageropecuario": "6B-Agropecuario",
        }

        for anterior, nuevo in correcciones.items():
            cursor.execute(
                "UPDATE alumnos SET grupo = ? WHERE grupo = ?",
                (nuevo, anterior),
            )
        cursor.execute("DROP VIEW IF EXISTS alumnos_ordenados")
        cursor.execute(
            """
            CREATE VIEW alumnos_ordenados AS
            SELECT matricula, nombre, grupo, materia, turno,
                   parcial1, tareas1, asistencias1,
                   parcial2, tareas2, asistencias2,
                   parcial3, tareas3, asistencias3,
                   (tareas1 + tareas2 + tareas3) AS tareas_total,
                   (asistencias1 + asistencias2 + asistencias3) AS asistencias_total,
                   promedio, estado, rendimiento, beca, observaciones, fecha
            FROM alumnos
            ORDER BY grupo, materia, turno, nombre
            """
        )

    def cargar_alumnos(self):
        alumnos = []
        with sqlite3.connect(DB_ALUMNOS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                SELECT matricula, nombre, grupo, materia, turno, parcial1, parcial2, parcial3,
                       tareas, asistencias, tareas1, tareas2, tareas3, asistencias1, asistencias2, asistencias3,
                       promedio, estado, rendimiento, beca, observaciones, fecha
                FROM alumnos
                ORDER BY grupo, materia, turno, nombre
                """
            )
            for fila in cursor.fetchall():
                tareas_parciales = [fila[10], fila[11], fila[12]]
                asistencias_parciales = [fila[13], fila[14], fila[15]]
                alumnos.append({
                    "matricula": fila[0],
                    "nombre": fila[1],
                    "grupo": fila[2],
                    "materia": fila[3],
                    "turno": fila[4],
                    "calificaciones": [fila[5], fila[6], fila[7]],
                    "tareas": fila[8],
                    "asistencias": fila[9],
                    "tareas_parciales": tareas_parciales,
                    "asistencias_parciales": asistencias_parciales,
                    "promedio": fila[16],
                    "estado": fila[17],
                    "rendimiento": fila[18],
                    "beca": fila[19],
                    "observaciones": fila[20],
                    "fecha": fila[21],
                })
        return alumnos

    def guardar_alumno(self, alumno):
        tareas_parciales = normalizar_lista_evaluacion(alumno.get("tareas_parciales", alumno["tareas"]))
        asistencias_parciales = normalizar_lista_evaluacion(alumno.get("asistencias_parciales", alumno["asistencias"]))
        with sqlite3.connect(DB_ALUMNOS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                INSERT OR REPLACE INTO alumnos (
                    matricula, nombre, grupo, materia, turno, parcial1, parcial2, parcial3,
                    tareas, asistencias, tareas1, tareas2, tareas3, asistencias1, asistencias2, asistencias3,
                    promedio, estado, rendimiento, beca, observaciones, fecha
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    alumno["matricula"],
                    alumno["nombre"],
                    alumno["grupo"],
                    alumno["materia"],
                    alumno["turno"],
                    alumno["calificaciones"][0],
                    alumno["calificaciones"][1],
                    alumno["calificaciones"][2],
                    alumno["tareas"],
                    alumno["asistencias"],
                    tareas_parciales[0],
                    tareas_parciales[1],
                    tareas_parciales[2],
                    asistencias_parciales[0],
                    asistencias_parciales[1],
                    asistencias_parciales[2],
                    alumno["promedio"],
                    alumno["estado"],
                    alumno["rendimiento"],
                    alumno["beca"],
                    alumno["observaciones"],
                    alumno["fecha"],
                ),
            )

        self.guardar_historial(alumno, "Registro o actualizacion de alumno")
        self.guardar_estadisticas()

    def guardar_historial(self, alumno, accion):
        with sqlite3.connect(DB_HISTORIAL) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                INSERT INTO historial (matricula, nombre, accion, promedio, fecha)
                VALUES (?, ?, ?, ?, ?)
                """,
                (alumno["matricula"], alumno["nombre"], accion, alumno["promedio"], fecha_actual()),
            )

    def obtener_resumen(self):
        alumnos = self.cargar_alumnos()
        if not alumnos:
            return {
                "total": 0,
                "aprobados": 0,
                "reprobados": 0,
                "promedio_general": 0,
                "promedio_mayor": 0,
                "promedio_menor": 0,
            }

        promedios = [alumno["promedio"] for alumno in alumnos]
        aprobados = sum(1 for alumno in alumnos if alumno["estado"] == "APROBADO")
        reprobados = len(alumnos) - aprobados

        return {
            "total": len(alumnos),
            "aprobados": aprobados,
            "reprobados": reprobados,
            "promedio_general": round(statistics.mean(promedios), 2),
            "promedio_mayor": max(promedios),
            "promedio_menor": min(promedios),
        }

    def guardar_estadisticas(self):
        resumen = self.obtener_resumen()
        try:
            self.insertar_estadisticas(resumen)
        except sqlite3.OperationalError as error:
            if "readonly" not in str(error).lower():
                raise
            if self.reparar_db_estadisticas():
                self.insertar_estadisticas(resumen)

    def insertar_estadisticas(self, resumen):
        with sqlite3.connect(DB_ESTADISTICAS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                INSERT INTO estadisticas (
                    fecha, total_alumnos, aprobados, reprobados,
                    promedio_general, promedio_mayor, promedio_menor
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fecha_actual(),
                    resumen["total"],
                    resumen["aprobados"],
                    resumen["reprobados"],
                    resumen["promedio_general"],
                    resumen["promedio_mayor"],
                    resumen["promedio_menor"],
                ),
            )

    def reparar_db_estadisticas(self):
        registros = []
        if os.path.exists(DB_ESTADISTICAS):
            with sqlite3.connect(DB_ESTADISTICAS) as conexion:
                cursor = conexion.cursor()
                try:
                    cursor.execute(
                        """
                        SELECT fecha, total_alumnos, aprobados, reprobados,
                               promedio_general, promedio_mayor, promedio_menor
                        FROM estadisticas
                        ORDER BY id
                        """
                    )
                    registros = cursor.fetchall()
                except sqlite3.OperationalError:
                    registros = []

        ruta_temporal = DB_ESTADISTICAS + ".tmp"
        if os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)

        with sqlite3.connect(ruta_temporal) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE estadisticas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT,
                    total_alumnos INTEGER,
                    aprobados INTEGER,
                    reprobados INTEGER,
                    promedio_general REAL,
                    promedio_mayor REAL,
                    promedio_menor REAL
                )
                """
            )
            cursor.executemany(
                """
                INSERT INTO estadisticas (
                    fecha, total_alumnos, aprobados, reprobados,
                    promedio_general, promedio_mayor, promedio_menor
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                registros,
            )

        gc.collect()
        for _intento in range(5):
            try:
                os.replace(ruta_temporal, DB_ESTADISTICAS)
                return True
            except PermissionError:
                time.sleep(0.4)

        return False

    def reemplazar_archivo_generado(self, ruta_temporal, ruta_final):
        gc.collect()
        for _intento in range(6):
            try:
                os.replace(ruta_temporal, ruta_final)
                return
            except PermissionError:
                time.sleep(0.4)
        raise PermissionError(f"No se pudo actualizar el archivo: {ruta_final}")

    def generar_csv_alumnos(self):
        alumnos = self.cargar_alumnos()
        ruta_temporal = CSV_ALUMNOS + ".tmp"
        with open(ruta_temporal, "w", newline="", encoding="utf-8") as archivo:
            campos = [
                "matricula", "nombre", "grupo", "materia", "turno",
                "parcial1", "tareas1", "asistencias1",
                "parcial2", "tareas2", "asistencias2",
                "parcial3", "tareas3", "asistencias3",
                "tareas_total", "asistencias_total",
                "promedio", "estado", "rendimiento", "beca", "observaciones", "fecha"
            ]
            escritor = csv.DictWriter(archivo, fieldnames=campos)
            escritor.writeheader()

            for alumno in alumnos:
                tareas_parciales = normalizar_lista_evaluacion(alumno.get("tareas_parciales", alumno["tareas"]))
                asistencias_parciales = normalizar_lista_evaluacion(
                    alumno.get("asistencias_parciales", alumno["asistencias"])
                )
                escritor.writerow({
                    "matricula": alumno["matricula"],
                    "nombre": alumno["nombre"],
                    "grupo": alumno["grupo"],
                    "materia": alumno["materia"],
                    "turno": alumno["turno"],
                    "parcial1": alumno["calificaciones"][0],
                    "tareas1": tareas_parciales[0],
                    "asistencias1": asistencias_parciales[0],
                    "parcial2": alumno["calificaciones"][1],
                    "tareas2": tareas_parciales[1],
                    "asistencias2": asistencias_parciales[1],
                    "parcial3": alumno["calificaciones"][2],
                    "tareas3": tareas_parciales[2],
                    "asistencias3": asistencias_parciales[2],
                    "tareas_total": sum(tareas_parciales),
                    "asistencias_total": sum(asistencias_parciales),
                    "promedio": alumno["promedio"],
                    "estado": alumno["estado"],
                    "rendimiento": alumno["rendimiento"],
                    "beca": alumno["beca"],
                    "observaciones": alumno["observaciones"],
                    "fecha": alumno["fecha"],
                })
        self.reemplazar_archivo_generado(ruta_temporal, CSV_ALUMNOS)

    def generar_csv_resumen(self):
        alumnos = self.cargar_alumnos()
        resumen = self.obtener_resumen()
        ruta_temporal = CSV_RESUMEN + ".tmp"
        with open(ruta_temporal, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Resumen general"])
            escritor.writerow(["dato", "valor"])
            escritor.writerow(["total_alumnos", resumen["total"]])
            escritor.writerow(["aprobados", resumen["aprobados"]])
            escritor.writerow(["reprobados", resumen["reprobados"]])
            escritor.writerow(["promedio_general", resumen["promedio_general"]])
            escritor.writerow(["promedio_mayor", resumen["promedio_mayor"]])
            escritor.writerow(["promedio_menor", resumen["promedio_menor"]])
            escritor.writerow(["fecha_reporte", fecha_actual()])
            escritor.writerow([])
            escritor.writerow(["Resumen por grupo, materia y turno"])
            escritor.writerow(["grupo", "materia", "turno", "total_alumnos", "aprobados", "reprobados", "promedio"])

            grupos = {}
            for alumno in alumnos:
                clave = (alumno["grupo"], alumno["materia"], alumno["turno"])
                grupos.setdefault(clave, []).append(alumno)

            for (grupo, materia, turno), registros in sorted(grupos.items()):
                promedios = [alumno["promedio"] for alumno in registros]
                aprobados = sum(1 for alumno in registros if alumno["estado"] == "APROBADO")
                escritor.writerow([
                    grupo,
                    materia,
                    turno,
                    len(registros),
                    aprobados,
                    len(registros) - aprobados,
                    round(statistics.mean(promedios), 2),
                ])
        self.reemplazar_archivo_generado(ruta_temporal, CSV_RESUMEN)

    def generar_csv_desde_consulta(self, ruta_db, ruta_csv, consulta):
        with sqlite3.connect(ruta_db) as conexion:
            cursor = conexion.cursor()
            cursor.execute(consulta)
            campos = [descripcion[0] for descripcion in cursor.description]
            filas = cursor.fetchall()

        ruta_temporal = ruta_csv + ".tmp"
        with open(ruta_temporal, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(campos)
            escritor.writerows(filas)
        self.reemplazar_archivo_generado(ruta_temporal, ruta_csv)

    def generar_csv_bases_datos(self):
        self.generar_csv_desde_consulta(
            DB_ALUMNOS,
            CSV_DB_ALUMNOS,
            """
            SELECT matricula, nombre, grupo, materia, turno,
                   parcial1, tareas1, asistencias1,
                   parcial2, tareas2, asistencias2,
                   parcial3, tareas3, asistencias3,
                   tareas_total, asistencias_total,
                   promedio, estado, rendimiento, beca, observaciones, fecha
            FROM alumnos_ordenados
            ORDER BY grupo, materia, turno, nombre
            """,
        )
        self.generar_csv_desde_consulta(
            DB_HISTORIAL,
            CSV_DB_HISTORIAL,
            """
            SELECT matricula, nombre, accion, promedio, fecha
            FROM historial
            ORDER BY fecha DESC, nombre
            """,
        )
        self.generar_csv_desde_consulta(
            DB_ESTADISTICAS,
            CSV_DB_ESTADISTICAS,
            """
            SELECT fecha, total_alumnos, aprobados, reprobados,
                   promedio_general, promedio_mayor, promedio_menor
            FROM estadisticas
            ORDER BY fecha DESC
            """,
        )

    def generar_archivos(self):
        self.generar_csv_alumnos()
        self.generar_csv_resumen()
        self.guardar_estadisticas()
        self.generar_csv_bases_datos()

    def cargar_datos_ejemplo(self):
        ejemplos = [
            {
                "matricula": "100001",
                "nombre": "Ana Lopez",
                "grupo": "2A-Agropecuario",
                "materia": "Programacion",
                "turno": "Matutino",
                "calificaciones": [9.2, 8.8, 9.5],
                "tareas_parciales": [19, 18, 20],
                "asistencias_parciales": [10, 9, 10],
                "beca": "Si",
                "observaciones": "Buen desempeno general.",
            },
            {
                "matricula": "100002",
                "nombre": "Carlos Perez",
                "grupo": "2A-Agropecuario",
                "materia": "Programacion",
                "turno": "Matutino",
                "calificaciones": [5.5, 6.0, 6.4],
                "tareas_parciales": [12, 14, 15],
                "asistencias_parciales": [8, 8, 9],
                "beca": "No",
                "observaciones": "Debe reforzar ejercicios practicos.",
            },
            {
                "matricula": "100003",
                "nombre": "Mariana Ruiz",
                "grupo": "2B-Agropecuario",
                "materia": "Matematicas",
                "turno": "Vespertino",
                "calificaciones": [7.8, 8.1, 8.5],
                "tareas_parciales": [17, 18, 19],
                "asistencias_parciales": [9, 9, 10],
                "beca": "No",
                "observaciones": "Participacion constante.",
            },
        ]

        for alumno in ejemplos:
            alumno["tareas"] = sum(alumno["tareas_parciales"])
            alumno["asistencias"] = sum(alumno["asistencias_parciales"])
            promedio = calcular_promedio(
                alumno["calificaciones"],
                alumno["tareas_parciales"],
                alumno["asistencias_parciales"],
            )
            alumno["promedio"] = promedio
            alumno["estado"] = evaluar_aprobacion(promedio)
            alumno["rendimiento"] = clasificar_rendimiento(promedio)
            alumno["fecha"] = fecha_actual()
            self.guardar_alumno(alumno)

        self.generar_archivos()


def maximizar_ventana(ventana):
    ventana.minsize(1000, 680)
    configurar_estilos(ventana)
    try:
        ventana.state("zoomed")
    except Exception:
        ventana.attributes("-fullscreen", True)


def configurar_estilos(ventana):
    ventana.configure(bg=COLOR_FONDO)
    ventana.option_add("*Font", FUENTE_NORMAL)
    ventana.option_add("*Menu.Font", FUENTE_NORMAL)

    estilo = ttk.Style(ventana)
    try:
        estilo.theme_use("clam")
    except Exception:
        pass

    estilo.configure("TFrame", background=COLOR_FONDO)
    estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("Titulo.TLabel", background=COLOR_FONDO, foreground=COLOR_ACENTO, font=FUENTE_TITULO)
    estilo.configure("Subtitulo.TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=FUENTE_SUBTITULO)

    estilo.configure(
        "TLabelframe",
        background=COLOR_PANEL,
        bordercolor=COLOR_ACENTO,
        borderwidth=2,
        relief="solid",
    )
    estilo.configure(
        "TLabelframe.Label",
        background=COLOR_PANEL,
        foreground=COLOR_ACENTO,
        font=FUENTE_GRUPO,
    )

    estilo.configure(
        "TButton",
        background=COLOR_BOTON,
        foreground=COLOR_TEXTO,
        font=FUENTE_BOTON,
        padding=(16, 12),
        borderwidth=1,
    )
    estilo.map(
        "TButton",
        background=[("active", COLOR_BOTON_ACTIVO), ("pressed", "#a9d6e1")],
        foreground=[("active", COLOR_TEXTO)],
    )
    estilo.configure(
        "Banner.TButton",
        background=COLOR_BOTON,
        foreground=COLOR_TEXTO,
        font=("Arial", 12, "bold"),
        padding=(8, 6),
        borderwidth=1,
    )
    estilo.map(
        "Banner.TButton",
        background=[("active", COLOR_BOTON_ACTIVO), ("pressed", "#a9d6e1")],
        foreground=[("active", COLOR_TEXTO)],
    )

    estilo.configure("TEntry", fieldbackground=COLOR_ENTRADA, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TCombobox", fieldbackground=COLOR_ENTRADA, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TSpinbox", fieldbackground=COLOR_ENTRADA, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TRadiobutton", background=COLOR_PANEL, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TCheckbutton", background=COLOR_PANEL, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)


def cerrar_sesion_desde(ventana):
    raiz = ventana.winfo_toplevel()
    while getattr(raiz, "master", None) is not None:
        raiz = raiz.master

    raiz.destroy()

    from login import LoginPyGrade

    app = LoginPyGrade()
    app.mainloop()
