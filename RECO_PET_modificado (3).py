import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import sqlite3
import csv
import zlib
from datetime import datetime

DB_NAME = "ecopet.db"
META_BOTELLAS = 120


# Paleta clara: verde, gris y rojo
VERDE_CLARO = "#CDEBD5"  # Usado como fondo principal
VERDE = "#A7D7A7"        # Verde principal
VERDE_OSCURO = "#2E7D32" # Verde oscuro para botones y encabezados
GRIS = "#EEF1F4"
GRIS_OSCURO = "#56616B"
ROJO = "#F6CACA"
ROJO_OSCURO = "#A83232"
BLANCO = "#FFFFFF"
GRIS_FONDO = "#E9EDF2"


class EcoPETApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RECO-PET - Sistema de Recolección de Botellas PET")
        self.root.geometry("1450x850")
        self.root.minsize(1100, 700)
        self.root.configure(bg=VERDE_CLARO)

        self.crear_bd()
        self.configurar_estilos()
        self.crear_interfaz()
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()

    # ---------------- BASE DE DATOS ----------------
    def conectar(self):
        return sqlite3.connect(DB_NAME)

    def crear_bd(self):
        conn = self.conectar()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS alumnos (
                matricula TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                grupo TEXT NOT NULL DEFAULT 'A',
                grado INTEGER NOT NULL DEFAULT 1,
                botellas_iniciales INTEGER NOT NULL DEFAULT 0
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS entregas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricula TEXT NOT NULL,
                botellas INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                FOREIGN KEY (matricula) REFERENCES alumnos(matricula)
            )
        """)

        # Actualiza bases de datos creadas con versiones anteriores del programa.
        cur.execute("PRAGMA table_info(alumnos)")
        columnas = [fila[1] for fila in cur.fetchall()]
        if "grado" not in columnas:
            cur.execute("ALTER TABLE alumnos ADD COLUMN grado INTEGER NOT NULL DEFAULT 1")
        if "botellas_iniciales" not in columnas:
            cur.execute("ALTER TABLE alumnos ADD COLUMN botellas_iniciales INTEGER NOT NULL DEFAULT 0")

        conn.commit()
        conn.close()

    def configurar_estilos(self):
        estilo = ttk.Style()
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure("Treeview", background=BLANCO, fieldbackground=BLANCO,
                         foreground="#263238", rowheight=27, font=("Arial", 9))
        estilo.configure("Treeview.Heading", background=VERDE, foreground=VERDE_OSCURO,
                         font=("Arial", 9, "bold"))
        estilo.map("Treeview", background=[("selected", "#B6E2C1")])
        estilo.configure("TCombobox", padding=4)

    def crear_boton(self, padre, texto, comando, color=VERDE_OSCURO, ancho=18):
        return tk.Button(
            padre, text=texto, command=comando, width=ancho,
            bg=color, fg=BLANCO, activebackground=VERDE,
            activeforeground=VERDE_OSCURO, relief="flat",
            font=("Arial", 9, "bold"), cursor="hand2", padx=5, pady=6
        )

    def crear_interfaz(self):
        encabezado = tk.Frame(self.root, bg=VERDE, padx=12, pady=12)
        encabezado.pack(fill="x")
        tk.Label(
            encabezado,
            text="RECO-PET",
            font=("Arial", 23, "bold"),
            bg=VERDE, fg=VERDE_OSCURO
        ).pack()
        tk.Label(
            encabezado,
            text="Reciclando y Construyendo un Planeta Ecológico y Tecnológico",
            font=("Arial", 11),
            bg=VERDE, fg=VERDE_OSCURO
        ).pack(pady=(2, 0))
        tk.Label(
            self.root, text=f"Meta individual: {META_BOTELLAS} botellas PET",
            font=("Arial", 10, "bold"), bg=VERDE_CLARO, fg=GRIS_OSCURO
        ).pack(pady=7)

        principal = tk.Frame(self.root, bg=GRIS)
        principal.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        izquierda = tk.Frame(principal, bg=BLANCO, bd=1, relief="solid")
        izquierda.pack(side="left", fill="y", padx=(0, 10))
        derecha = tk.Frame(principal, bg=BLANCO, bd=1, relief="solid")
        derecha.pack(side="right", fill="both", expand=True)

        self.seccion_alumnos(izquierda)
        self.seccion_busqueda(izquierda)
        self.seccion_reporte(izquierda)
        self.seccion_tablas(derecha)

        ruta_logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_reco_pet.png")
        try:
            self.logo_img = tk.PhotoImage(file=ruta_logo)
            tk.Label(encabezado, image=self.logo_img, bg=VERDE).place(relx=0.98, rely=0.5, anchor="e")
        except tk.TclError:
            messagebox.showwarning(
                "Logo no encontrado",
                "No se pudo cargar logo_reco_pet.png. Coloca la imagen en la misma carpeta del programa."
            )

    def crear_seccion(self, padre, titulo):
        marco = tk.LabelFrame(
            padre, text=titulo, bg=BLANCO, fg=VERDE_OSCURO,
            font=("Arial", 11, "bold"), padx=10, pady=8
        )
        marco.pack(fill="x", padx=10, pady=8)
        return marco

    def seccion_alumnos(self, padre):
        frm = self.crear_seccion(padre, "Registro de alumno")
        tk.Label(frm, text="Matrícula (solo números):", bg=BLANCO).grid(row=0, column=0, sticky="w", pady=4)
        validar_numero = (self.root.register(self.validar_matricula), "%P")
        self.entry_matricula = tk.Entry(frm, width=25, validate="key",
                                        validatecommand=validar_numero)
        self.entry_matricula.grid(row=0, column=1, pady=4)

        tk.Label(frm, text="Nombre (solo letras):", bg=BLANCO).grid(row=1, column=0, sticky="w", pady=4)
        validar_nombre = (self.root.register(self.validar_nombre), "%P")
        self.entry_nombre = tk.Entry(frm, width=25, validate="key",
                                     validatecommand=validar_nombre)
        self.entry_nombre.grid(row=1, column=1, pady=4)

        tk.Label(frm, text="Grado:", bg=BLANCO).grid(row=2, column=0, sticky="w", pady=4)
        self.combo_grado_registro = ttk.Combobox(frm, state="readonly", width=22,
                                                  values=[str(i) for i in range(1, 7)])
        self.combo_grado_registro.grid(row=2, column=1, pady=4)
        self.combo_grado_registro.set("1")

        tk.Label(frm, text="Grupo:", bg=BLANCO).grid(row=3, column=0, sticky="w", pady=4)
        self.combo_grupo_registro = ttk.Combobox(frm, state="readonly", width=22,
                                                  values=["A", "B", "C"])
        self.combo_grupo_registro.grid(row=3, column=1, pady=4)
        self.combo_grupo_registro.set("A")

        tk.Label(frm, text="Botellas iniciales:", bg=BLANCO).grid(row=4, column=0, sticky="w", pady=4)
        self.entry_iniciales = tk.Entry(frm, width=25)
        self.entry_iniciales.grid(row=4, column=1, pady=4)
        self.entry_iniciales.insert(0, "0")

        self.crear_boton(frm, "Registrar alumno", self.registrar_alumno, VERDE_OSCURO, 20).grid(
            row=5, column=0, columnspan=2, pady=9
        )

    def seccion_busqueda(self, padre):
        frm = self.crear_seccion(padre, "Registro y eliminación de botellas")
        tk.Label(frm, text="Matrícula:", bg=BLANCO).grid(row=0, column=0, sticky="w", pady=4)
        self.entry_buscar = tk.Entry(frm, width=20)
        self.entry_buscar.grid(row=0, column=1, pady=4)
        self.crear_boton(frm, "Buscar", self.buscar_alumno, VERDE_OSCURO, 10).grid(
            row=0, column=2, padx=4
        )

        self.lbl_info_alumno = tk.Label(frm, text="Alumno: ---", bg=BLANCO,
                                        fg=GRIS_OSCURO, justify="left", anchor="w")
        self.lbl_info_alumno.grid(row=1, column=0, columnspan=3, sticky="w", pady=5)
        self.lbl_avance = tk.Label(frm, text=f"Entregadas: 0 | Pendientes: {META_BOTELLAS} | Avance: 0%",
                       bg=BLANCO, fg=VERDE_OSCURO, font=("Arial", 9, "bold"))
        self.lbl_avance.grid(row=2, column=0, columnspan=3, sticky="w", pady=4)

        tk.Label(frm, text="Cantidad de botellas:", bg=BLANCO).grid(row=3, column=0, sticky="w", pady=4)
        self.entry_botellas = tk.Entry(frm, width=20)
        self.entry_botellas.grid(row=3, column=1, pady=4)

        self.crear_boton(frm, "Agregar botellas", self.registrar_entrega, VERDE_OSCURO, 20).grid(
            row=4, column=0, columnspan=3, pady=5
        )
        self.crear_boton(frm, "Eliminar botellas", self.eliminar_botellas, ROJO_OSCURO, 20).grid(
            row=5, column=0, columnspan=3, pady=5
        )

    def seccion_reporte(self, padre):
        frm = self.crear_seccion(padre, "Consultar y exportar reporte")
        tk.Label(frm, text="Filtrar por grado:", bg=BLANCO).grid(row=0, column=0, sticky="w", pady=5)
        self.combo_grado_reporte = ttk.Combobox(
            frm, state="readonly", width=22,
            values=["Todos"] + [str(i) for i in range(1, 7)]
        )
        self.combo_grado_reporte.grid(row=0, column=1, pady=5)
        self.combo_grado_reporte.set("Todos")

        tk.Label(frm, text="Filtrar por grupo:", bg=BLANCO).grid(row=1, column=0, sticky="w", pady=5)
        self.combo_grupo_reporte = ttk.Combobox(
            frm, state="readonly", width=22, values=["Todos", "A", "B", "C"]
        )
        self.combo_grupo_reporte.grid(row=1, column=1, pady=5)
        self.combo_grupo_reporte.set("Todos")

        self.crear_boton(frm, "Buscar", self.cargar_tabla_reporte, VERDE_OSCURO, 20).grid(
            row=2, column=0, columnspan=2, pady=5
        )
        self.crear_boton(frm, "Exportar reporte PDF", self.exportar_reporte_pdf, VERDE_OSCURO, 20).grid(
            row=3, column=0, columnspan=2, pady=5
        )
        self.crear_boton(frm, "Exportar reporte CSV", self.exportar_reporte_csv, GRIS_OSCURO, 20).grid(
            row=4, column=0, columnspan=2, pady=5
        )

    def seccion_tablas(self, padre):
        historial = tk.LabelFrame(padre, text="Historial de movimientos de botellas",
                      bg=BLANCO, fg=VERDE_OSCURO, font=("Arial", 11, "bold"))
        historial.pack(fill="both", expand=True, padx=10, pady=8)
        cols = ("ID", "Matrícula", "Nombre", "Grado", "Grupo", "Botellas", "Fecha")
        self.tree_entregas = ttk.Treeview(historial, columns=cols, show="headings", height=8)
        for col in cols:
            self.tree_entregas.heading(col, text=col)
            self.tree_entregas.column(col, anchor="center", width=105)
        self.tree_entregas.column("Nombre", width=190)
        self.tree_entregas.pack(fill="both", expand=True, padx=5, pady=5)
        self.crear_boton(historial, "Eliminar movimiento seleccionado",
                         self.eliminar_entrega, ROJO_OSCURO, 28).pack(anchor="w", padx=5, pady=5)

        reporte = tk.LabelFrame(padre, text="Reporte de alumnos",
                    bg=BLANCO, fg=VERDE_OSCURO, font=("Arial", 11, "bold"))
        reporte.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        cols_rep = ("Matrícula", "Nombre", "Grado", "Grupo", "Total", "Pendientes", "Avance", "Estado")
        self.tree_reporte = ttk.Treeview(reporte, columns=cols_rep, show="headings", height=10)
        for col in cols_rep:
            self.tree_reporte.heading(col, text=col)
            self.tree_reporte.column(col, anchor="center", width=95)
        self.tree_reporte.column("Nombre", width=175)
        self.tree_reporte.pack(fill="both", expand=True, padx=5, pady=5)
        self.tree_reporte.tag_configure("pendiente", background=ROJO)
        self.tree_reporte.tag_configure("cumplido", background=VERDE)

    # ---------------- VALIDACIONES ----------------
    @staticmethod
    def validar_matricula(valor):
        return valor.isdigit() or valor == ""

    @staticmethod
    def validar_nombre(valor):
        return all(caracter.isalpha() or caracter.isspace() or caracter in "áéíóúÁÉÍÓÚüÜñÑ" for caracter in valor)

    # ---------------- ALUMNOS ----------------
    def registrar_alumno(self):
        matricula = self.entry_matricula.get().strip()
        nombre = self.entry_nombre.get().strip()
        grado = self.combo_grado_registro.get()
        grupo = self.combo_grupo_registro.get()
        iniciales_txt = self.entry_iniciales.get().strip()

        if not matricula or not nombre or not grado or not grupo or not iniciales_txt:
            messagebox.showwarning("Campos vacíos", "Completa todos los campos del registro.")
            return
        if not matricula.isdigit():
            messagebox.showerror("Matrícula inválida", "La matrícula solo debe contener números.")
            return
        if not self.validar_nombre(nombre) or not any(c.isalpha() for c in nombre):
            messagebox.showerror("Nombre inválido", "El nombre solo debe contener letras y espacios.")
            return
        if not iniciales_txt.isdigit():
            messagebox.showerror("Cantidad inválida", "Las botellas iniciales deben ser un número entero.")
            return
        iniciales = int(iniciales_txt)
        if iniciales < 0:
            messagebox.showerror("Cantidad inválida", "Las botellas iniciales no pueden ser negativas.")
            return

        conn = self.conectar()
        try:
            conn.execute("""
                INSERT INTO alumnos (matricula, nombre, grupo, grado, botellas_iniciales)
                VALUES (?, ?, ?, ?, ?)
            """, (matricula, nombre, grupo, int(grado), iniciales))
            conn.commit()
            messagebox.showinfo("Registro", "Alumno registrado correctamente.")
            for entrada in (self.entry_matricula, self.entry_nombre, self.entry_iniciales):
                entrada.delete(0, tk.END)
            self.entry_iniciales.insert(0, "0")
            self.cargar_tabla_reporte()
            self.cargar_tabla_entregas()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Esa matrícula ya está registrada.")
        finally:
            conn.close()
    def buscar_alumno(self):
        matricula = self.entry_buscar.get().strip()
        if not matricula:
            messagebox.showwarning("Dato faltante", "Escribe una matrícula para buscar.")
            return
        conn = self.conectar()
        alumno = conn.execute(
            "SELECT matricula, nombre, grado, grupo, botellas_iniciales FROM alumnos WHERE matricula=?",
            (matricula,)
        ).fetchone()
        conn.close()
        if not alumno:
            self.lbl_info_alumno.config(text="Alumno: no encontrado")
            self.lbl_avance.config(text=f"Entregadas: 0 | Pendientes: {META_BOTELLAS} | Avance: 0%")
            messagebox.showinfo("Búsqueda", "No se encontró esa matrícula.")
            return
        total = self.obtener_total_botellas(matricula)
        pendientes = max(META_BOTELLAS - total, 0)
        avance = min(total / META_BOTELLAS * 100, 100)
        self.lbl_info_alumno.config(
            text=f"Alumno: {alumno[1]}\nGrado y grupo: {alumno[2]}° {alumno[3]}\nMatrícula: {alumno[0]}"
        )
        self.lbl_avance.config(
            text=f"Entregadas: {total} | Pendientes: {pendientes} | Avance: {avance:.1f}%"
        )

    def obtener_total_botellas(self, matricula):
        conn = self.conectar()
        total = conn.execute("""
            SELECT a.botellas_iniciales + COALESCE(
                (SELECT SUM(e.botellas) FROM entregas e WHERE e.matricula=a.matricula), 0
            )
            FROM alumnos a WHERE a.matricula=?
        """, (matricula,)).fetchone()
        conn.close()
        return max(0, total[0]) if total else 0

    # ---------------- MOVIMIENTOS ----------------
    def registrar_entrega(self):
        matricula = self.entry_buscar.get().strip()
        cantidad_txt = self.entry_botellas.get().strip()
        if not matricula or not cantidad_txt:
            messagebox.showwarning("Datos faltantes", "Busca al alumno e indica la cantidad de botellas.")
            return
        if not cantidad_txt.isdigit() or int(cantidad_txt) <= 0:
            messagebox.showerror("Cantidad inválida", "Escribe un número entero mayor que cero.")
            return
        conn = self.conectar()
        existe = conn.execute("SELECT 1 FROM alumnos WHERE matricula=?", (matricula,)).fetchone()
        if not existe:
            conn.close()
            messagebox.showerror("Error", "Primero busca una matrícula registrada.")
            return
        conn.execute("INSERT INTO entregas (matricula, botellas, fecha) VALUES (?, ?, ?)",
                     (matricula, int(cantidad_txt), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        self.entry_botellas.delete(0, tk.END)
        self.actualizar_vistas(matricula)
        messagebox.showinfo("Registro", "Botellas agregadas correctamente.")

    def eliminar_botellas(self):
        matricula = self.entry_buscar.get().strip()
        if not matricula:
            messagebox.showwarning("Dato faltante", "Busca primero al alumno por matrícula.")
            return
        total = self.obtener_total_botellas(matricula)
        if total <= 0:
            messagebox.showinfo("Sin botellas", "Este alumno no tiene botellas registradas.")
            return
        cantidad = simpledialog.askinteger(
            "Eliminar botellas", f"Total actual: {total}\n¿Cuántas botellas deseas descontar?",
            parent=self.root, minvalue=1, maxvalue=total
        )
        if cantidad is None:
            return
        conn = self.conectar()
        conn.execute("INSERT INTO entregas (matricula, botellas, fecha) VALUES (?, ?, ?)",
                     (matricula, -cantidad, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        self.actualizar_vistas(matricula)
        messagebox.showinfo("Actualización", f"Se descontaron {cantidad} botellas.")

    def actualizar_vistas(self, matricula=None):
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()
        if matricula:
            self.buscar_alumno()

    def cargar_tabla_entregas(self):
        for item in self.tree_entregas.get_children():
            self.tree_entregas.delete(item)
        conn = self.conectar()
        filas = conn.execute("""
            SELECT e.id, a.matricula, a.nombre, a.grado, a.grupo, e.botellas, e.fecha
            FROM entregas e JOIN alumnos a ON a.matricula=e.matricula
            ORDER BY e.id DESC
        """).fetchall()
        conn.close()
        for fila in filas:
            self.tree_entregas.insert("", tk.END, values=fila)

    def eliminar_entrega(self):
        seleccionado = self.tree_entregas.selection()
        if not seleccionado:
            messagebox.showwarning("Selecciona un movimiento", "Selecciona un movimiento del historial.")
            return
        valores = self.tree_entregas.item(seleccionado[0], "values")
        conn = self.conectar()
        conn.execute("DELETE FROM entregas WHERE id=?", (valores[0],))
        conn.commit()
        conn.close()
        self.actualizar_vistas(valores[1])

    # ---------------- REPORTES ----------------
    def obtener_datos_reporte(self):
        grado = self.combo_grado_reporte.get()
        grupo = self.combo_grupo_reporte.get()
        sql = """
            SELECT a.matricula, a.nombre, a.grado, a.grupo,
                   a.botellas_iniciales + COALESCE(SUM(e.botellas), 0) AS total
            FROM alumnos a
            LEFT JOIN entregas e ON e.matricula=a.matricula
        """
        condiciones = []
        parametros = []
        if grado and grado != "Todos":
            condiciones.append("a.grado=?")
            parametros.append(int(grado))
        if grupo and grupo != "Todos":
            condiciones.append("a.grupo=?")
            parametros.append(grupo)
        if condiciones:
            sql += " WHERE " + " AND ".join(condiciones)
        sql += """
            GROUP BY a.matricula, a.nombre, a.grado, a.grupo, a.botellas_iniciales
            ORDER BY a.grado, a.grupo, a.nombre
        """
        conn = self.conectar()
        filas = conn.execute(sql, parametros).fetchall()
        conn.close()
        datos = []
        for matricula, nombre, grado, grupo, total in filas:
            total = max(0, total)
            pendientes = max(META_BOTELLAS - total, 0)
            avance = min(total / META_BOTELLAS * 100, 100)
            estado = "Cumplido" if total >= META_BOTELLAS else "Pendiente"
            datos.append((matricula, nombre, grado, grupo, total, pendientes, f"{avance:.1f}%", estado))
        return datos

    def cargar_tabla_reporte(self):
        if not hasattr(self, "tree_reporte"):
            return
        for item in self.tree_reporte.get_children():
            self.tree_reporte.delete(item)
        for fila in self.obtener_datos_reporte():
            etiqueta = "cumplido" if fila[-1] == "Cumplido" else "pendiente"
            self.tree_reporte.insert("", tk.END, values=fila, tags=(etiqueta,))

    def exportar_reporte_pdf(self):
        datos = self.obtener_datos_reporte()
        if not datos:
            messagebox.showwarning("Sin datos", "No hay alumnos para generar el reporte.")
            return

        grado = self.combo_grado_reporte.get()
        grupo = self.combo_grupo_reporte.get()
        nombre_archivo = f"reporte_RECO_PET_grado_{grado}_grupo_{grupo}.pdf"
        ruta = filedialog.asksaveasfilename(
            defaultextension=".pdf", initialfile=nombre_archivo,
            filetypes=[("Documento PDF", "*.pdf")]
        )
        if not ruta:
            return

        try:
            alto = 612  # Tamaño carta apaisado en puntos PDF
            margen = 36
            imagen_logo = None
            ancho_logo = alto_logo = 0

            if hasattr(self, "logo_img"):
                try:
                    ancho_logo = self.logo_img.width()
                    alto_logo = self.logo_img.height()
                    pixeles = bytearray()
                    for y_logo in range(alto_logo):
                        for x_logo in range(ancho_logo):
                            pixel = self.logo_img.get(x_logo, y_logo)
                            if isinstance(pixel, str):
                                pixel = pixel.lstrip("#")
                                if len(pixel) == 6:
                                    rgb = bytes.fromhex(pixel)
                                else:
                                    rgb = bytes(int(c) for c in pixel.split()[:3])
                            else:
                                rgb = bytes(pixel[:3])
                            # Aclara el logo para que funcione como marca de agua
                            # sin competir con el texto del reporte.
                            pixeles.extend(bytes(min(255, int(c * 0.12 + 255 * 0.88)) for c in rgb))
                    imagen_logo = zlib.compress(bytes(pixeles))
                except (tk.TclError, ValueError, TypeError):
                    imagen_logo = None

            # Escape mínimo para texto dentro de una cadena PDF.
            def pdf_text(texto):
                texto = str(texto).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                return texto.encode("latin-1", "replace").decode("latin-1")

            encabezados = ["Matricula", "Nombre", "Grado", "Grupo", "Total", "Pend", "Avance", "Estado"]
            filas = [encabezados] + [[str(valor) for valor in fila] for fila in datos]

            # Anchos para que todas las columnas puedan mostrarse en una página.
            anchos = [75, 190, 48, 48, 58, 58, 58, 75]
            y_encabezados = alto - 115

            comandos = ["q"]
            if imagen_logo:
                escala_logo = min(500 / ancho_logo, 400 / alto_logo)
                ancho_fondo = ancho_logo * escala_logo
                alto_fondo = alto_logo * escala_logo
                x_fondo = (792 - ancho_fondo) / 2
                y_fondo = (612 - alto_fondo) / 2
                comandos.extend([
                    "q", f"{ancho_fondo:.2f} 0 0 {alto_fondo:.2f} {x_fondo:.2f} {y_fondo:.2f} cm",
                    "/Im1 Do", "Q"
                ])
            comandos.extend(["0.724 0.867 0.961 rg", "36 535 720 60 re", "f", "0 0 0 rg"])
            comandos.extend(["BT", "/F1 15 Tf", "36 558 Td"])
            comandos.append(f"({pdf_text('RECO-PET - Reporte de recoleccion de botellas PET')}) Tj")
            comandos.extend(["ET", "0 0 0 rg"])
            comandos.extend([
                "BT", "/F1 10 Tf", f"36 {alto - 95} Td",
                f"({pdf_text(f'Grado: {grado} | Grupo: {grupo} | Meta: {META_BOTELLAS} botellas')}) Tj",
                "ET"
            ])

            y = y_encabezados
            for fila in filas:
                x = margen
                for valor, ancho_col in zip(fila, anchos):
                    texto = pdf_text(valor)
                    if len(texto) > 29:
                        texto = texto[:26] + "..."
                    comandos.extend([
                        "0.5 w", "0.65 0.69 0.72 RG", "0.95 0.95 0.95 rg",
                        f"{x} {y - 18} {ancho_col} 18 re", "S"
                    ])
                    comandos.extend([
                        "BT", "/F1 8 Tf", f"{x + 3} {y - 13} Td",
                        f"({texto}) Tj", "ET"
                    ])
                    x += ancho_col
                y -= 18
                if y < 45:
                    break

            comandos.append("Q")
            contenido = "\n".join(comandos).encode("latin-1", "replace")

            objetos = []
            objetos.append(b"<< /Type /Catalog /Pages 2 0 R >>")
            objetos.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
            referencia_contenido = 6 if imagen_logo else 5
            recursos = b"/Font << /F1 4 0 R >>"
            if imagen_logo:
                recursos += b" /XObject << /Im1 5 0 R >>"
            objetos.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 792 612] "
                           + b"/Resources << " + recursos + b" >> /Contents "
                           + str(referencia_contenido).encode("ascii") + b" 0 R >>")
            objetos.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
            if imagen_logo:
                objetos.append(
                    b"<< /Type /XObject /Subtype /Image /Width "
                    + str(ancho_logo).encode("ascii") + b" /Height "
                    + str(alto_logo).encode("ascii")
                    + b" /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode /Length "
                    + str(len(imagen_logo)).encode("ascii") + b" >>\nstream\n"
                    + imagen_logo + b"\nendstream"
                )
            objetos.append(b"<< /Length " + str(len(contenido)).encode("ascii") + b" >>\nstream\n" + contenido + b"\nendstream")

            pdf = bytearray(b"%PDF-1.4\n")
            offsets = [0]
            for indice, objeto in enumerate(objetos, start=1):
                offsets.append(len(pdf))
                pdf.extend(f"{indice} 0 obj\n".encode("ascii") + objeto + b"\nendobj\n")

            xref = len(pdf)
            pdf.extend(f"xref\n0 {len(objetos) + 1}\n".encode("ascii"))
            pdf.extend(b"0000000000 65535 f \n")
            for offset in offsets[1:]:
                pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
            pdf.extend(
                f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
                f"startxref\n{xref}\n%%EOF\n".encode("ascii")
            )

            with open(ruta, "wb") as archivo:
                archivo.write(pdf)
            messagebox.showinfo("PDF generado", f"El reporte se guardó correctamente:\n{ruta}")
        except Exception as error:
            messagebox.showerror("Error al crear PDF", str(error))

    def exportar_reporte_csv(self):
        datos = self.obtener_datos_reporte()
        if not datos:
            messagebox.showwarning("Sin datos", "No hay alumnos para exportar.")
            return
        grado = self.combo_grado_reporte.get()
        grupo = self.combo_grupo_reporte.get()
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=f"reporte_RECO_PET_grado_{grado}_grupo_{grupo}.csv",
            filetypes=[("Archivo CSV", "*.csv")]
        )
        if not ruta:
            return
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["Matrícula", "Nombre", "Grado", "Grupo",
                               "Total botellas", "Pendientes", "Avance", "Estado"])
            escritor.writerows(datos)
        messagebox.showinfo("CSV generado", "El reporte CSV se guardó correctamente.")


if __name__ == "__main__":
    root = tk.Tk()
    app = EcoPETApp(root)
    root.mainloop()