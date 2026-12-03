import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import string
import os
from datetime import datetime

DB_NAME = "ecopet.db"
META_BOTELLAS = 120

# NUEVO: paleta general azul y gris.
AZUL_OSCURO = "#17365D"
AZUL = "#245A8D"
AZUL_CLARO = "#DCE8F2"
GRIS_FONDO = "#E9EDF2"
GRIS_PANEL = "#F5F7FA"
GRIS_TEXTO = "#263445"
BLANCO = "#FFFFFF"


class EcoPETApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RECO-PET - Sistema de Recolección de Botellas PET")
        self.root.geometry("1320x760")  # MODIFICADO: más espacio para los campos y tablas.
        self.root.minsize(1100, 650)
        self.root.configure(bg=GRIS_FONDO)

        self.grados = [str(n) for n in range(1, 7)]  # Grados del 1 al 6.
        self.grupos = ["A", "B", "C"]  # Grupos disponibles: A, B y C.

        self.crear_bd()
        self.crear_interfaz()
        self.cargar_grupos_combobox()
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()

    def conectar(self):
        return sqlite3.connect(DB_NAME)

    # -----------------------------
    # BASE DE DATOS
    # -----------------------------
    def crear_bd(self):
        conn = self.conectar()
        cursor = conn.cursor()

        # MODIFICADO: se conservan las columnas antiguas para no perder compatibilidad
        # y se agregan grado, grupo_letra y botellas_iniciales.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alumnos (
                matricula TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                grupo TEXT NOT NULL DEFAULT '',
                grado TEXT NOT NULL DEFAULT '1',
                grupo_letra TEXT NOT NULL DEFAULT 'A',
                botellas_iniciales INTEGER NOT NULL DEFAULT 0
            )
        """)

        # NUEVO: migración automática para bases de datos creadas con la versión anterior.
        cursor.execute("PRAGMA table_info(alumnos)")
        columnas = [fila[1] for fila in cursor.fetchall()]
        if "grado" not in columnas:
            cursor.execute("ALTER TABLE alumnos ADD COLUMN grado TEXT NOT NULL DEFAULT '1'")
        if "grupo_letra" not in columnas:
            cursor.execute("ALTER TABLE alumnos ADD COLUMN grupo_letra TEXT NOT NULL DEFAULT 'A'")
        if "botellas_iniciales" not in columnas:
            cursor.execute("ALTER TABLE alumnos ADD COLUMN botellas_iniciales INTEGER NOT NULL DEFAULT 0")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entregas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricula TEXT NOT NULL,
                botellas INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                FOREIGN KEY (matricula) REFERENCES alumnos(matricula)
            )
        """)
        conn.commit()
        conn.close()

    # -----------------------------
    # INTERFAZ
    # -----------------------------
    def crear_interfaz(self):
        # LOGO: se muestra centrado en la parte superior de la ventana.
        # Coloca logo_reco_pet.png en la misma carpeta que este archivo .py.
        ruta_logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_reco_pet.png")
        try:
            self.logo_img = tk.PhotoImage(file=ruta_logo)
            tk.Label(self.root, image=self.logo_img, bg=GRIS_FONDO).pack(pady=(8, 2))
        except tk.TclError:
            messagebox.showwarning(
                "Logo no encontrado",
                "No se pudo cargar logo_reco_pet.png. Coloca la imagen en la misma carpeta del programa."
            )

        titulo = tk.Label(
            self.root,
            text="RECO-PET - Reciclando y Construyendo un Planeta Ecológico y Tecnológico",
            font=("Arial", 19, "bold"), bg=GRIS_FONDO, fg=AZUL_OSCURO
        )
        titulo.pack(pady=(2, 4))

        subtitulo = tk.Label(
            self.root, text=f"Meta individual: {META_BOTELLAS} botellas PET",
            font=("Arial", 11, "bold"), bg=GRIS_FONDO, fg=AZUL
        )
        subtitulo.pack(pady=(0, 8))

        contenedor = tk.Frame(self.root, bg=GRIS_FONDO)
        contenedor.pack(fill="both", expand=True, padx=12, pady=8)

        self.panel_izq = tk.Frame(contenedor, bg=GRIS_PANEL, bd=1, relief="solid")
        self.panel_izq.pack(side="left", fill="y", padx=(0, 10))

        self.panel_der = tk.Frame(contenedor, bg=BLANCO, bd=1, relief="solid")
        self.panel_der.pack(side="right", fill="both", expand=True)

        self.seccion_alumnos()
        self.seccion_busqueda()
        self.seccion_reporte()
        self.seccion_tabla_entregas()

    def seccion_alumnos(self):
        tk.Label(self.panel_izq, text="Registro de alumno",
                 font=("Arial", 14, "bold"), bg=GRIS_PANEL, fg=AZUL_OSCURO).pack(pady=(12, 8))

        frm = tk.Frame(self.panel_izq, bg=GRIS_PANEL)
        frm.pack(padx=12, pady=4, fill="x")

        tk.Label(frm, text="Matrícula:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=0, column=0, sticky="w", pady=5)
        validar_matricula = (self.root.register(lambda texto: texto.isdigit() or texto == ""), "%P")
        self.entry_matricula = tk.Entry(frm, width=23, validate="key",
                                        validatecommand=validar_matricula)
        self.entry_matricula.grid(row=0, column=1, pady=5)

        tk.Label(frm, text="Nombre:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=1, column=0, sticky="w", pady=5)
        validar_nombre = (self.root.register(
            lambda texto: all(caracter.isalpha() or caracter.isspace() for caracter in texto)
            or texto == ""), "%P")
        self.entry_nombre = tk.Entry(frm, width=23, validate="key",
                                     validatecommand=validar_nombre)
        self.entry_nombre.grid(row=1, column=1, pady=5)

        # NUEVO: grado y grupo son dos listas independientes.
        tk.Label(frm, text="Grado:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=2, column=0, sticky="w", pady=5)
        self.combo_grado = ttk.Combobox(frm, state="readonly", width=20, values=self.grados)
        self.combo_grado.grid(row=2, column=1, pady=5)
        self.combo_grado.set("1")

        tk.Label(frm, text="Grupo:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=3, column=0, sticky="w", pady=5)
        self.combo_grupo_letra = ttk.Combobox(frm, state="readonly", width=20, values=self.grupos)
        self.combo_grupo_letra.grid(row=3, column=1, pady=5)
        self.combo_grupo_letra.set("A")

        # NUEVO: cantidad inicial de botellas al registrar la matrícula.
        tk.Label(frm, text="Botellas iniciales:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=4, column=0, sticky="w", pady=5)
        self.entry_botellas_iniciales = tk.Entry(frm, width=23)
        self.entry_botellas_iniciales.grid(row=4, column=1, pady=5)
        self.entry_botellas_iniciales.insert(0, "0")

        tk.Button(frm, text="Registrar alumno", width=20, bg=AZUL, fg=BLANCO,
                  activebackground=AZUL_OSCURO, command=self.registrar_alumno).grid(
                      row=5, column=0, columnspan=2, pady=10)

        ttk.Separator(self.panel_izq, orient="horizontal").pack(fill="x", padx=10, pady=7)

    def seccion_busqueda(self):
        tk.Label(self.panel_izq, text="Registro de entrega",
                 font=("Arial", 14, "bold"), bg=GRIS_PANEL, fg=AZUL_OSCURO).pack(pady=(4, 8))

        frm = tk.Frame(self.panel_izq, bg=GRIS_PANEL)
        frm.pack(padx=12, pady=4, fill="x")

        tk.Label(frm, text="Buscar matrícula:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=0, column=0, sticky="w", pady=5)
        self.entry_buscar = tk.Entry(frm, width=18)
        self.entry_buscar.grid(row=0, column=1, pady=5)

        tk.Button(frm, text="Buscar", width=10, bg=AZUL, fg=BLANCO,
                  command=self.buscar_alumno).grid(row=0, column=2, padx=4)

        self.lbl_info_alumno = tk.Label(frm, text="Alumno: ---", bg=GRIS_PANEL,
                                        font=("Arial", 10), fg=GRIS_TEXTO, justify="left")
        self.lbl_info_alumno.grid(row=1, column=0, columnspan=3, sticky="w", pady=7)

        self.lbl_avance = tk.Label(frm, text=f"Entregadas: 0 | Pendientes: {META_BOTELLAS} | Avance: 0%",
                                   bg=GRIS_PANEL, font=("Arial", 9, "bold"), fg=AZUL)
        self.lbl_avance.grid(row=2, column=0, columnspan=3, sticky="w", pady=5)

        tk.Label(frm, text="Botellas entregadas:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=3, column=0, sticky="w", pady=5)
        self.entry_botellas = tk.Entry(frm, width=18)
        self.entry_botellas.grid(row=3, column=1, pady=5)

        tk.Button(frm, text="Registrar entrega", width=18, bg=AZUL_OSCURO, fg=BLANCO,
                  command=self.registrar_entrega).grid(row=4, column=0, columnspan=3, pady=(9, 3))
        tk.Button(frm, text="Eliminar botellas", width=18, bg="#526579", fg=BLANCO,
                  command=self.eliminar_botellas).grid(row=5, column=0, columnspan=3, pady=(3, 9))

        ttk.Separator(self.panel_izq, orient="horizontal").pack(fill="x", padx=10, pady=7)

    def seccion_reporte(self):
        tk.Label(self.panel_izq, text="Reporte por grupo",
                 font=("Arial", 14, "bold"), bg=GRIS_PANEL, fg=AZUL_OSCURO).pack(pady=(4, 8))

        frm = tk.Frame(self.panel_izq, bg=GRIS_PANEL)
        frm.pack(padx=12, pady=4, fill="x")

        tk.Label(frm, text="Selecciona grupo:", bg=GRIS_PANEL, fg=GRIS_TEXTO).grid(row=0, column=0, sticky="w", pady=5)
        self.combo_grupo = ttk.Combobox(frm, state="readonly", width=22)
        self.combo_grupo.grid(row=0, column=1, pady=5)

        tk.Button(frm, text="Buscar", width=12, bg=AZUL, fg=BLANCO,
                  command=self.cargar_tabla_reporte).grid(row=1, column=0, pady=7)

        tk.Button(frm, text="Exportar CSV", width=12, bg="#526579", fg=BLANCO,
                  command=self.exportar_reporte_csv).grid(row=1, column=1, pady=7)

        # NUEVO: botón para exportar el reporte actual a PDF.
        tk.Button(frm, text="Exportar PDF", width=26, bg=AZUL_OSCURO, fg=BLANCO,
                  font=("Arial", 10, "bold"), command=self.exportar_reporte_pdf).grid(
                      row=2, column=0, columnspan=2, pady=(2, 8))

    def seccion_tabla_entregas(self):
        arriba = tk.Frame(self.panel_der, bg=BLANCO)
        arriba.pack(fill="both", expand=True, padx=10, pady=8)

        tk.Label(arriba, text="Historial de entregas", font=("Arial", 14, "bold"),
                 bg=BLANCO, fg=AZUL_OSCURO).pack(anchor="w")

        columnas = ("ID", "Matrícula", "Nombre", "Grado", "Grupo", "Botellas", "Fecha")
        self.tree_entregas = ttk.Treeview(arriba, columns=columnas, show="headings", height=9)

        for col in columnas:
            self.tree_entregas.heading(col, text=col)
            self.tree_entregas.column(col, anchor="center", width=105)
        self.tree_entregas.column("Nombre", width=175)
        self.tree_entregas.column("Fecha", width=145)
        self.tree_entregas.pack(fill="both", expand=True, pady=7)

        btns = tk.Frame(arriba, bg=BLANCO)
        btns.pack(fill="x")
        tk.Button(btns, text="Eliminar entrega seleccionada", bg="#526579", fg=BLANCO,
                  command=self.eliminar_entrega).pack(side="left", padx=4)

        reporte_frame = tk.Frame(self.panel_der, bg=BLANCO)
        reporte_frame.pack(fill="both", expand=True, padx=10, pady=(0, 9))

        tk.Label(reporte_frame, text="Reporte por grupo", font=("Arial", 14, "bold"),
                 bg=BLANCO, fg=AZUL_OSCURO).pack(anchor="w")

        # MODIFICADO: el reporte muestra grado y grupo por separado.
        cols_rep = ("Matrícula", "Nombre", "Grado", "Grupo", "Total", "Pendientes", "Avance", "Estado")
        self.tree_reporte = ttk.Treeview(reporte_frame, columns=cols_rep, show="headings", height=8)
        # Colores de estado: Pendiente rojo, A medias amarillo y Cumplido rojo.
        self.tree_reporte.tag_configure("Pendiente", background="#F8D7DA", foreground="#842029")
        self.tree_reporte.tag_configure("Cumplido", background="#F5C2C7", foreground="#23BB7C")
        for col in cols_rep:
            self.tree_reporte.heading(col, text=col)
            self.tree_reporte.column(col, anchor="center", width=92)
        self.tree_reporte.column("Nombre", width=160)
        self.tree_reporte.pack(fill="both", expand=True, pady=7)

    # -----------------------------
    # FUNCIONES DE ALUMNOS
    # -----------------------------
    def registrar_alumno(self):
        matricula = self.entry_matricula.get().strip()
        nombre = self.entry_nombre.get().strip()
        grado = self.combo_grado.get().strip()
        grupo = self.combo_grupo_letra.get().strip()
        botellas_txt = self.entry_botellas_iniciales.get().strip()

        if not matricula or not nombre or not grado or not grupo or not botellas_txt:
            messagebox.showwarning("Campos vacíos", "Completa todos los campos del registro.")
            return
        if grado not in self.grados or grupo not in self.grupos:
            messagebox.showerror("Datos incorrectos", "Selecciona un grado del 1 al 6 y un grupo A, B o C.")
            return
        if not botellas_txt.isdigit():
            messagebox.showerror("Cantidad incorrecta", "Las botellas iniciales deben ser un número entero igual o mayor que cero.")
            return

        botellas_iniciales = int(botellas_txt)
        conn = self.conectar()
        cursor = conn.cursor()
        try:
            # MODIFICADO: guarda grado, letra de grupo y botellas iniciales.
            cursor.execute("""
                INSERT INTO alumnos (matricula, nombre, grupo, grado, grupo_letra, botellas_iniciales)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (matricula, nombre, f"{grado}-{grupo}", grado, grupo, botellas_iniciales))
            conn.commit()
            messagebox.showinfo("Éxito", "Alumno registrado correctamente.")
            self.entry_matricula.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_botellas_iniciales.delete(0, tk.END)
            self.entry_botellas_iniciales.insert(0, "0")
            self.combo_grado.set("1")
            self.combo_grupo_letra.set("A")
            self.cargar_grupos_combobox()
            self.cargar_tabla_reporte()
            self.cargar_tabla_entregas()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "La matrícula ya existe.")
        finally:
            conn.close()

    def buscar_alumno(self):
        matricula = self.entry_buscar.get().strip()
        if not matricula:
            messagebox.showwarning("Campo vacío", "Ingresa una matrícula para buscar.")
            return

        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT matricula, nombre, grado, grupo_letra
            FROM alumnos WHERE matricula = ?
        """, (matricula,))
        alumno = cursor.fetchone()
        conn.close()

        if alumno:
            total = self.obtener_total_botellas(matricula)
            pendientes = max(META_BOTELLAS - total, 0)
            avance = min((total / META_BOTELLAS) * 100, 100)
            self.lbl_info_alumno.config(
                text=f"Alumno: {alumno[1]}\nGrado: {alumno[2]} | Grupo: {alumno[3]}\nMatrícula: {alumno[0]}"
            )
            self.lbl_avance.config(text=f"Entregadas: {total} | Pendientes: {pendientes} | Avance: {avance:.1f}%")
        else:
            self.lbl_info_alumno.config(text="Alumno: no encontrado")
            self.lbl_avance.config(text=f"Entregadas: 0 | Pendientes: {META_BOTELLAS} | Avance: 0%")
            messagebox.showinfo("Resultado", "No se encontró la matrícula.")

    def obtener_total_botellas(self, matricula):
        conn = self.conectar()
        cursor = conn.cursor()
        # MODIFICADO: suma botellas iniciales más las entregas posteriores.
        cursor.execute("""
            SELECT a.botellas_iniciales + COALESCE(SUM(e.botellas), 0)
            FROM alumnos a
            LEFT JOIN entregas e ON a.matricula = e.matricula
            WHERE a.matricula = ?
            GROUP BY a.matricula, a.botellas_iniciales
        """, (matricula,))
        fila = cursor.fetchone()
        conn.close()
        return fila[0] if fila else 0

    # -----------------------------
    # FUNCIONES DE ENTREGAS
    # -----------------------------
    def registrar_entrega(self):
        matricula = self.entry_buscar.get().strip()
        botellas = self.entry_botellas.get().strip()

        if not matricula or not botellas:
            messagebox.showwarning("Campos vacíos", "Busca una matrícula e ingresa el número de botellas.")
            return
        if not botellas.isdigit() or int(botellas) <= 0:
            messagebox.showerror("Error", "El número de botellas debe ser un entero mayor a 0.")
            return

        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT matricula FROM alumnos WHERE matricula = ?", (matricula,))
        existe = cursor.fetchone()
        if not existe:
            conn.close()
            messagebox.showerror("Error", "La matrícula no está registrada.")
            return

        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO entregas (matricula, botellas, fecha) VALUES (?, ?, ?)",
                       (matricula, int(botellas), fecha))
        conn.commit()
        conn.close()

        messagebox.showinfo("Éxito", "Entrega registrada correctamente.")
        self.entry_botellas.delete(0, tk.END)
        self.buscar_alumno()
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()

    def eliminar_botellas(self):
        """Resta una cantidad del total del alumno, empezando por sus entregas más recientes."""
        matricula = self.entry_buscar.get().strip()
        cantidad_txt = self.entry_botellas.get().strip()

        if not matricula or not cantidad_txt:
            messagebox.showwarning(
                "Datos incompletos",
                "Busca primero una matrícula e indica cuántas botellas deseas eliminar."
            )
            return
        if not cantidad_txt.isdigit() or int(cantidad_txt) <= 0:
            messagebox.showerror("Cantidad incorrecta", "Ingresa un número entero mayor que cero.")
            return

        cantidad = int(cantidad_txt)
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT botellas_iniciales FROM alumnos WHERE matricula = ?",
            (matricula,)
        )
        alumno = cursor.fetchone()
        if not alumno:
            conn.close()
            messagebox.showerror("Alumno no encontrado", "La matrícula no está registrada.")
            return

        total_actual = self.obtener_total_botellas(matricula)
        if cantidad > total_actual:
            conn.close()
            messagebox.showerror(
                "Cantidad no disponible",
                f"El alumno tiene {total_actual} botellas registradas. No puedes eliminar {cantidad}."
            )
            return

        if not messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Deseas eliminar {cantidad} botella(s) del registro de {matricula}?"
        ):
            conn.close()
            return

        restante = cantidad
        # Primero descuenta de las entregas más recientes.
        cursor.execute(
            "SELECT id, botellas FROM entregas WHERE matricula = ? ORDER BY id DESC",
            (matricula,)
        )
        entregas = cursor.fetchall()
        for entrega_id, botellas_entrega in entregas:
            if restante <= 0:
                break
            quitar = min(restante, botellas_entrega)
            nuevo_valor = botellas_entrega - quitar
            if nuevo_valor == 0:
                cursor.execute("DELETE FROM entregas WHERE id = ?", (entrega_id,))
            else:
                cursor.execute(
                    "UPDATE entregas SET botellas = ? WHERE id = ?",
                    (nuevo_valor, entrega_id)
                )
            restante -= quitar

        # Si todavía falta descontar, resta de las botellas iniciales.
        if restante > 0:
            cursor.execute(
                "UPDATE alumnos SET botellas_iniciales = botellas_iniciales - ? WHERE matricula = ?",
                (restante, matricula)
            )

        conn.commit()
        conn.close()

        messagebox.showinfo("Botellas eliminadas", f"Se eliminaron {cantidad} botella(s) correctamente.")
        self.entry_botellas.delete(0, tk.END)
        self.buscar_alumno()
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()

    def cargar_tabla_entregas(self):
        for item in self.tree_entregas.get_children():
            self.tree_entregas.delete(item)

        conn = self.conectar()
        cursor = conn.cursor()
        # MODIFICADO: muestra grado y grupo separados en el historial.
        cursor.execute("""
            SELECT e.id, a.matricula, a.nombre, a.grado, a.grupo_letra, e.botellas, e.fecha
            FROM entregas e
            INNER JOIN alumnos a ON e.matricula = a.matricula
            ORDER BY e.id DESC
        """)
        for fila in cursor.fetchall():
            self.tree_entregas.insert("", tk.END, values=fila)
        conn.close()

    def eliminar_entrega(self):
        seleccionado = self.tree_entregas.selection()
        if not seleccionado:
            messagebox.showwarning("Selecciona", "Selecciona una entrega para eliminar.")
            return
        item = self.tree_entregas.item(seleccionado[0])
        entrega_id = item["values"][0]
        if not messagebox.askyesno("Confirmar", "¿Deseas eliminar la entrega seleccionada?"):
            return

        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM entregas WHERE id = ?", (entrega_id,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Eliminado", "Entrega eliminada correctamente.")
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()
        if self.entry_buscar.get().strip():
            self.buscar_alumno()

    # -----------------------------
    # REPORTE POR GRUPO
    # -----------------------------
    def cargar_grupos_combobox(self):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT grado, grupo_letra FROM alumnos ORDER BY CAST(grado AS INTEGER), grupo_letra")
        grupos = [f"{fila[0]}-{fila[1]}" for fila in cursor.fetchall()]
        conn.close()
        self.combo_grupo["values"] = ["Todos"] + grupos
        if not self.combo_grupo.get():
            self.combo_grupo.set("Todos")

    def obtener_datos_reporte(self):
        grupo_seleccionado = self.combo_grupo.get().strip()
        conn = self.conectar()
        cursor = conn.cursor()

        consulta = """
            SELECT a.matricula, a.nombre, a.grado, a.grupo_letra,
                   a.botellas_iniciales + COALESCE(SUM(e.botellas), 0) AS total
            FROM alumnos a
            LEFT JOIN entregas e ON a.matricula = e.matricula
        """
        parametros = ()
        if grupo_seleccionado and grupo_seleccionado != "Todos":
            grado, letra = grupo_seleccionado.split("-", 1)
            consulta += " WHERE a.grado = ? AND a.grupo_letra = ?"
            parametros = (grado, letra)
        consulta += """
            GROUP BY a.matricula, a.nombre, a.grado, a.grupo_letra, a.botellas_iniciales
            ORDER BY CAST(a.grado AS INTEGER), a.grupo_letra, a.nombre
        """
        cursor.execute(consulta, parametros)
        resultados = cursor.fetchall()
        conn.close()
        return resultados

    def preparar_filas_reporte(self):
        filas = []
        for matricula, nombre, grado, grupo, total in self.obtener_datos_reporte():
            pendientes = max(META_BOTELLAS - total, 0)
            avance = min((total / META_BOTELLAS) * 100, 100)
            if total >= META_BOTELLAS:
                estado = "Cumplido"
            elif total > 0:
                estado = "A medias"
            else:
                estado = "Pendiente"
            filas.append((matricula, nombre, grado, grupo, total, pendientes, f"{avance:.1f}%", estado))
        return filas

    def cargar_tabla_reporte(self):
        if not hasattr(self, "tree_reporte"):
            return
        for item in self.tree_reporte.get_children():
            self.tree_reporte.delete(item)
        for fila in self.preparar_filas_reporte():
            self.tree_reporte.insert("", tk.END, values=fila, tags=(fila[-1],))

    def exportar_reporte_csv(self):
        grupo = self.combo_grupo.get().strip() or "Todos"
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("Archivo CSV", "*.csv")],
            initialfile=f"reporte_{grupo.replace('-', '_')}.csv"
        )
        if not ruta:
            return

        with open(ruta, mode="w", newline="", encoding="utf-8-sig") as archivo:
            writer = csv.writer(archivo)
            writer.writerow(["Matrícula", "Nombre", "Grado", "Grupo", "Total Botellas",
                             "Pendientes", "Avance", "Estado"])
            writer.writerows(self.preparar_filas_reporte())
        messagebox.showinfo("Exportación", "Reporte exportado correctamente a CSV.")

    # NUEVO: exporta el reporte a PDF usando una tabla con encabezados y cuadrícula.
    # Requiere instalar ReportLab una sola vez: python -m pip install reportlab
    def exportar_reporte_pdf(self):
        filas = self.preparar_filas_reporte()
        if not filas:
            messagebox.showwarning("Reporte vacío", "No hay alumnos para exportar con ese filtro.")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf")],
            initialfile="reporte_RECO_PET.pdf"
        )
        if not ruta:
            return

        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import landscape, letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.units import cm
        except ImportError:
            messagebox.showerror(
                "Falta una librería",
                "Para crear PDF instala ReportLab con este comando:\n\npython -m pip install reportlab"
            )
            return

        try:
            documento = SimpleDocTemplate(
                ruta, pagesize=landscape(letter),
                rightMargin=1.2 * cm, leftMargin=1.2 * cm,
                topMargin=1.2 * cm, bottomMargin=1.2 * cm
            )
            estilos = getSampleStyleSheet()
            contenido = [
                Paragraph("RECO-PET - Reporte de recolección de botellas PET", estilos["Title"]),
                Spacer(1, 12),
                Paragraph(f"Grupo seleccionado: {self.combo_grupo.get() or 'Todos'}", estilos["Normal"]),
                Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}", estilos["Normal"]),
                Spacer(1, 12)
            ]

            # MODIFICADO: misma estructura de columnas del reporte mostrado en pantalla.
            datos = [["Matrícula", "Nombre", "Grado", "Grupo", "Total", "Pendientes", "Avance", "Estado"]]
            datos.extend([list(map(str, fila)) for fila in filas])

            tabla = Table(datos, repeatRows=1, colWidths=[2.5*cm, 5.0*cm, 1.5*cm, 1.5*cm,
                                                           2.0*cm, 2.2*cm, 2.0*cm, 2.5*cm])
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(AZUL_OSCURO)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#8796A5")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#E8EEF5")]),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]))
            contenido.append(tabla)
            documento.build(contenido)
            messagebox.showinfo("PDF creado", "El reporte PDF se guardó correctamente.")
        except Exception as error:
            messagebox.showerror("Error al crear PDF", f"No se pudo crear el PDF:\n{error}")


if __name__ == "__main__":
    root = tk.Tk()
    app = EcoPETApp(root)
    root.mainloop()
