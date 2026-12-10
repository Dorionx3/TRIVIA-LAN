#MENU DEL JUEGO 
#AUTOR: JOHAN DARIO AVALOS GUILCAPI
# TRIVIA LAN - INTERFAZ GRÁFICA + RED LAN (SOCKETS)
import os
import socket
import threading
import tkinter as tk

HOST = "0.0.0.0"
PUERTO = 5000
SEP = "|"

COLOR_FONDO = "#1E1B4B"        # morado índigo oscuro
COLOR_TITULO = "#C4B5FD"       # morado claro
COLOR_TEXTO = "#F5F3FF"        # casi blanco con tinte lila
COLOR_SUBTEXTO = "#A5B4FC"     # azul lavanda
COLOR_ACENTO = "#60A5FA"       # azul claro
COLOR_TIMER = "#38BDF8"        # celeste
COLOR_BOTON = "#7C3AED"        # morado vivo
COLOR_BOTON_HOVER = "#6D28D9"  # morado más oscuro
COLOR_BOTON_AZUL = "#2563EB"   # azul (Salir)
COLOR_BOTON_AZUL_HOVER = "#1D4ED8"


COLOR_OPCION = "#FACC15"        # amarillo
COLOR_OPCION_HOVER = "#FDE047"  # amarillo más claro al pasar el mouse
COLOR_OPCION_TEXTO = "#1E1B4B"  # morado oscuro para el texto
COLOR_CORRECTO = "#22C55E"      # verde
COLOR_INCORRECTO = "#F472B6"    # rosado


FONDO_DEGRADADO = False              # True = degradado, False = color plano
COLOR_FONDO_VENTANA = "#312E81"      # color plano del fondo (cuando no hay degradado)
COLOR_DEGRADADO_ARRIBA = "#5B21B6"   # morado
COLOR_DEGRADADO_ABAJO = "#1E40AF"    # azul


ESTILO_MORADO = dict(
    bg=COLOR_BOTON, fg="white",
    activebackground=COLOR_BOTON_HOVER, activeforeground="white",
    relief="flat", cursor="hand2",
)
ESTILO_AZUL = dict(
    bg=COLOR_BOTON_AZUL, fg="white",
    activebackground=COLOR_BOTON_AZUL_HOVER, activeforeground="white",
    relief="flat", cursor="hand2",
)

VENTANA = tk.Tk()
VENTANA.title("TRIVIA LAN")
ANCHO_VENTANA, ALTO_VENTANA = 620, 620
VENTANA.geometry(f"{ANCHO_VENTANA}x{ALTO_VENTANA}")
ANCHO_PANEL, ALTO_PANEL = 520, 540   # tamaño del panel central del juego
VENTANA.minsize(ANCHO_VENTANA, ALTO_VENTANA)
VENTANA.configure(bg=COLOR_FONDO)

PREGUNTAS = [
    ("¿Capital de Ecuador?", ["1. Lima", "2. Quito", "3. Bogotá", "4. Cali"], "2"),
    ("¿2 + 2 * 2?", ["1. 8", "2. 4", "3. 6", "4. 2"], "3"),
    ("¿Planeta rojo?", ["1. Marte", "2. Venus", "3. Júpiter", "4. Saturno"], "1"),
    ("¿Protocolo con conexión?", ["1. UDP", "2. IP", "3. ICMP", "4. TCP"], "4"),
]

ESTADO = {
    "modo": "SINGLEPLAYER",
    "indice": 0,
    "turno": 1,
    "j1": 0,
    "j2": 0,
    "bloqueado": False,
    "tiempo": 10,
    "id_timer": None,
    "conexion": None,
    "lbl_marcador": None,
    "lbl_timer": None,
    "lbl_pregunta": None,
    "lbl_estado": None,
}

CONTENEDOR = tk.Frame(VENTANA, bg=COLOR_FONDO, padx=20, pady=15)
CONTENEDOR.place(relx=0.5, rely=0.5, anchor="center", width=ANCHO_PANEL, height=ALTO_PANEL)

BOTONES_OPCION = []

# ==========================================
# IMÁGENES
# ==========================================
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
IMAGENES = {}  # guarda las imágenes para que Tkinter no las borre de memoria


def cargar_imagen(ruta, ancho_max=None):
    """Carga un PNG/GIF. Si no existe el archivo, devuelve None (no rompe el juego)."""
    try:
        img = tk.PhotoImage(file=os.path.join(RUTA_BASE, ruta))
        if ancho_max and img.width() > ancho_max:
            img = img.subsample(max(1, img.width() // ancho_max))
        IMAGENES[ruta] = img
        return img
    except tk.TclError:
        return None


def poner_imagen_fondo():
    """Pone 'fondo.png' (o fondo.jpg) como imagen de fondo de la ventana.
    Con Pillow acepta PNG/JPG y lo ajusta al tamaño de la ventana.
    Si no existe el archivo, el juego usa el color de fondo normal."""
    img = None
    try:
        from PIL import Image, ImageTk
        for nombre in ("fondo.png", "fondo.jpg", "fondo.jpeg"):
            ruta = os.path.join(RUTA_BASE, nombre)
            if os.path.exists(ruta):
                imagen = Image.open(ruta).resize((ANCHO_VENTANA, ALTO_VENTANA))
                img = ImageTk.PhotoImage(imagen)
                break
    except ImportError:
        img = cargar_imagen("fondo.png")  # sin Pillow: solo PNG/GIF del tamaño exacto

    if img:
        IMAGENES["fondo"] = img
        lbl_fondo = tk.Label(VENTANA, image=img, bd=0)
        lbl_fondo.place(x=0, y=0, relwidth=1, relheight=1)
        lbl_fondo.lower()  # lo manda detrás de todo


def _mezclar_colores(c1, c2, t):
    """Mezcla dos colores hex (#RRGGBB). t=0 -> c1, t=1 -> c2."""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    r, g, bl = (round(x + (y - x) * t) for x, y in zip(a, b))
    return f"#{r:02x}{g:02x}{bl:02x}"


def dibujar_fondo(lienzo):
    """Dibuja el fondo (degradado o plano) y los signos según el tamaño ACTUAL de la ventana."""
    ancho, alto = lienzo.winfo_width(), lienzo.winfo_height()
    if ancho < 2 or alto < 2:
        return
    lienzo.delete("all")

    if FONDO_DEGRADADO:
        for y in range(alto):
            color = _mezclar_colores(COLOR_DEGRADADO_ARRIBA, COLOR_DEGRADADO_ABAJO,
                                     y / max(1, alto - 1))
            lienzo.create_line(0, y, ancho, y, fill=color)

    # Signos de pregunta repartidos en los márgenes a los lados del panel
    img = IMAGENES.get("signo_pregunta.png") or cargar_imagen("signo_pregunta.png")
    if img is None:
        return
    margen = (ancho - ANCHO_PANEL) / 2          # ancho libre a cada lado del panel
    columnas = max(1, int(margen // 110))
    filas = max(3, alto // 190)
    paso = alto / filas
    for lado in (0, 1):                          # 0 = izquierda, 1 = derecha
        for c in range(columnas):
            x = (c + 0.5) * margen / columnas
            if lado == 1:
                x = ancho - x
            desfase = 0.5 if (c + lado) % 2 == 0 else 1.0   # escalonados
            for r in range(filas):
                y = (r + desfase) * paso
                if y <= alto - 40:
                    lienzo.create_image(x, y, image=img)


def poner_fondo():
    """Crea el lienzo de fondo; se vuelve a dibujar solo cuando cambia el tamaño de la ventana."""
    lienzo = tk.Canvas(VENTANA, width=ANCHO_VENTANA, height=ALTO_VENTANA,
                       bg=COLOR_FONDO_VENTANA, highlightthickness=0, bd=0)
    lienzo.place(x=0, y=0, relwidth=1, relheight=1)
    pendiente = {"id": None}

    def al_cambiar_tamano(_evento):
        if pendiente["id"] is not None:
            lienzo.after_cancel(pendiente["id"])
        pendiente["id"] = lienzo.after(40, lambda: dibujar_fondo(lienzo))

    lienzo.bind("<Configure>", al_cambiar_tamano)
    tk.Misc.lower(lienzo)  # Canvas.lower() es otra cosa: se usa la versión de widget


# ==========================================
# BOTÓN OVALADO (hecho con Canvas)
# ==========================================
class BotonOvalado(tk.Canvas):
    """Botón en forma de píldora. Acepta config(text=, state=, bg=, fg=) como un Button normal."""

    def __init__(self, master, text="", width=200, height=46, command=None,
                 font=("Arial", 11, "bold"), bg=COLOR_OPCION, fg=COLOR_OPCION_TEXTO,
                 fondo=COLOR_FONDO):
        super().__init__(master, width=width, height=height, bg=fondo,
                         highlightthickness=0, cursor="hand2")
        self._command = command
        self._state = "normal"
        self._bg = bg
        self._hover = False

        p, r = 2, (height - 4) / 2  # margen y radio de las esquinas
        x1, y1, x2, y2 = p, p, width - p, height - p
        puntos = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
                  x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        self._forma = self.create_polygon(puntos, smooth=True, fill=bg, outline="")
        self._texto = self.create_text(width / 2, height / 2, text=text, font=font, fill=fg)

        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))

    def _click(self, _evento):
        if self._state == "normal" and self._command:
            self._command()

    def _set_hover(self, valor):
        self._hover = valor
        self._pintar()

    def _pintar(self):
        color = self._bg
        if self._hover and self._state == "normal" and self._bg == COLOR_OPCION:
            color = COLOR_OPCION_HOVER
        self.itemconfig(self._forma, fill=color)

    def configure(self, cnf=None, **kw):
        if "text" in kw:
            self.itemconfig(self._texto, text=kw.pop("text"))
        if "fg" in kw:
            self.itemconfig(self._texto, fill=kw.pop("fg"))
        if "bg" in kw:
            self._bg = kw.pop("bg")
        if "state" in kw:
            self._state = kw.pop("state")
            self.config_cursor()
        self._pintar()
        if cnf or kw:
            super().configure(cnf, **kw)

    config = configure

    def config_cursor(self):
        super().configure(cursor="hand2" if self._state == "normal" else "arrow")


# ==========================================
# FUNCIONES DE RED
# ==========================================
def ip_local():
    """Obtiene la IP LAN para mostrarla al otro jugador."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def enviar_mensaje(*campos):
    """Une los campos con '|' y los envía por el socket."""
    if ESTADO["conexion"] is not None:
        mensaje = SEP.join(str(c) for c in campos) + "\n"
        try:
            ESTADO["conexion"].sendall(mensaje.encode("utf-8"))
        except OSError:
            pass


def escuchar_red():
    """Recibe mensajes en segundo plano sin congelar Tkinter."""
    canal = ESTADO["conexion"].makefile("r", encoding="utf-8")
    while True:
        try:
            linea = canal.readline()
            if not linea:
                break
            partes = linea.strip().split(SEP)
            if partes[0] == "JUGADA":
                opcion_rival = partes[1]
                VENTANA.after(0, lambda op=opcion_rival: responder(op, vino_de_red=True))
        except OSError:
            break


def crear_sala_j1():
    """Inicia el servidor en el puerto 5000 y espera al Jugador 2."""
    limpiar_pantalla()
    tk.Label(
        CONTENEDOR,
        text="Esperando al Jugador 2...",
        font=("Arial", 15, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TITULO,
    ).pack(pady=(40, 10))

    tk.Label(
        CONTENEDOR,
        text=f"IP del Servidor: {ip_local()}  |  Puerto: {PUERTO}",
        font=("Arial", 12, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_ACENTO,
    ).pack(pady=10)

    def esperar_cliente():
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, PUERTO))
        servidor.listen(1)
        conexion, _ = servidor.accept()
        ESTADO["conexion"] = conexion
        threading.Thread(target=escuchar_red, daemon=True).start()
        VENTANA.after(0, lambda: iniciar_juego("J1"))

    threading.Thread(target=esperar_cliente, daemon=True).start()


def pantalla_unirse_j2():
    """Permite al Jugador 2 conectarse a la IP del Servidor."""
    limpiar_pantalla()

    tk.Label(
        CONTENEDOR,
        text="Ingresa la IP del Servidor (J1):",
        font=("Arial", 12, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO,
    ).pack(pady=(30, 10))

    entrada_ip = tk.Entry(CONTENEDOR, font=("Arial", 12), width=20, justify="center")
    entrada_ip.insert(0, "127.0.0.1")
    entrada_ip.pack(pady=10)

    lbl_error = tk.Label(CONTENEDOR, text="", font=("Arial", 10), bg=COLOR_FONDO, fg="#EF4444")
    lbl_error.pack()

    def conectar():
        try:
            cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            cliente.connect((entrada_ip.get().strip(), PUERTO))
            ESTADO["conexion"] = cliente
            threading.Thread(target=escuchar_red, daemon=True).start()
            iniciar_juego("J2")
        except OSError:
            lbl_error.config(text="No se pudo conectar. Revisa la IP.")

    tk.Button(
        CONTENEDOR,
        text="Conectar",
        font=("Arial", 11, "bold"),
        width=18,
        pady=6,
        command=conectar,
        **ESTILO_MORADO,
    ).pack(pady=10)


# ==========================================
# INTERFAZ GRÁFICA Y LÓGICA (RF-01 A RF-08)
# ==========================================
def limpiar_pantalla():
    if ESTADO["id_timer"] is not None:
        VENTANA.after_cancel(ESTADO["id_timer"])
        ESTADO["id_timer"] = None
    for widget in CONTENEDOR.winfo_children():
        widget.destroy()


def mostrar_menu():
    """RF-01: Menú principal."""
    limpiar_pantalla()

    # Imagen opcional: pon un archivo "logo.png" junto a este script
    logo = cargar_imagen("logo.png", ancho_max=100)
    if logo:
        tk.Label(CONTENEDOR, image=logo, bg=COLOR_FONDO).pack(pady=(0, 5))

    tk.Label(
        CONTENEDOR,
        text="TRIVIA LAN",
        font=("Arial", 20, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TITULO,
    ).pack(pady=(10, 5))

    tk.Label(
        CONTENEDOR,
        text="Selecciona un modo para iniciar",
        font=("Arial", 11),
        bg=COLOR_FONDO,
        fg=COLOR_SUBTEXTO,
    ).pack(pady=(0, 45))

    BotonOvalado(
        CONTENEDOR,
        text="1. CREAR SALA LAN (J1)",
        width=280,
        height=46,
        command=crear_sala_j1,
    ).pack(pady=6)

    BotonOvalado(
        CONTENEDOR,
        text="2. UNIRSE A SALA LAN (J2)",
        width=280,
        height=46,
        command=pantalla_unirse_j2,
    ).pack(pady=6)

    BotonOvalado(
        CONTENEDOR,
        text="3. SINGLEPLAYER",
        width=280,
        height=46,
        command=lambda: iniciar_juego("SINGLEPLAYER"),
    ).pack(pady=6)

    BotonOvalado(
        CONTENEDOR,
        text="4. SALIR",
        width=280,
        height=46,
        command=VENTANA.quit,
    ).pack(pady=6)


def iniciar_juego(modo_elegido):
    """RF-02: Inicializar estado."""
    ESTADO["modo"] = modo_elegido
    ESTADO["indice"] = 0
    ESTADO["turno"] = 1
    ESTADO["j1"] = 0
    ESTADO["j2"] = 0
    ESTADO["bloqueado"] = False
    construir_pantalla_juego()
    cargar_pregunta()


def construir_pantalla_juego():
    limpiar_pantalla()
    BOTONES_OPCION.clear()

    lbl_marcador = tk.Label(
        CONTENEDOR,
        text="",
        font=("Arial", 11, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_ACENTO,
    )
    lbl_marcador.pack(pady=(0, 4))
    ESTADO["lbl_marcador"] = lbl_marcador

    lbl_timer = tk.Label(
        CONTENEDOR,
        text="Tiempo: 10s",
        font=("Arial", 10, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TIMER,
    )
    lbl_timer.pack(pady=(0, 6))
    ESTADO["lbl_timer"] = lbl_timer

    lbl_pregunta = tk.Label(
        CONTENEDOR,
        text="",
        font=("Arial", 13, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO,
        wraplength=460,
    )
    lbl_pregunta.pack(pady=8)
    ESTADO["lbl_pregunta"] = lbl_pregunta

    frame_ops = tk.Frame(CONTENEDOR, bg=COLOR_FONDO)
    frame_ops.pack(pady=8)

    for idx in range(4):
        num_texto = str(idx + 1)
        btn = BotonOvalado(
            frame_ops,
            text="",
            width=200,
            height=46,
            command=lambda n=num_texto: responder(n),
        )
        btn.grid(row=idx // 2, column=idx % 2, padx=6, pady=6)
        BOTONES_OPCION.append(btn)

    lbl_estado = tk.Label(
        CONTENEDOR,
        text="",
        font=("Arial", 11),
        bg=COLOR_FONDO,
        fg=COLOR_SUBTEXTO,
    )
    lbl_estado.pack(pady=8)
    ESTADO["lbl_estado"] = lbl_estado


def actualizar_marcador():
    lbl_marcador = ESTADO["lbl_marcador"]
    if ESTADO["modo"] in ("J1", "J2"):
        lbl_marcador.config(
            text=f"J1: {ESTADO['j1']} pts  |  J2: {ESTADO['j2']} pts  |  Turno: J{ESTADO['turno']}"
        )
    else:
        lbl_marcador.config(text=f"Puntaje: {ESTADO['j1']} pts")


def contar_tiempo():
    if ESTADO["bloqueado"]:
        return
    ESTADO["lbl_timer"].config(text=f"Tiempo: {ESTADO['tiempo']}s")
    if ESTADO["tiempo"] <= 0:
        responder("0")
        return
    ESTADO["tiempo"] -= 1
    ESTADO["id_timer"] = VENTANA.after(1000, contar_tiempo)


def cargar_pregunta():
    """RF-03 y RF-07: Ciclo de rondas y alternar turno."""
    idx_actual = ESTADO["indice"]
    if idx_actual >= len(PREGUNTAS):
        mostrar_resultado()
        return

    ESTADO["bloqueado"] = False
    ESTADO["tiempo"] = 10
    if ESTADO["modo"] in ("J1", "J2"):
        ESTADO["turno"] = 1 if idx_actual % 2 == 0 else 2

    actualizar_marcador()
    texto_p, opciones, _ = PREGUNTAS[idx_actual]

    ESTADO["lbl_pregunta"].config(text=f"Pregunta {idx_actual + 1}: {texto_p}")
    ESTADO["lbl_estado"].config(text="Elige una opción o presiona 1-4", fg=COLOR_SUBTEXTO)

    for pos, btn in enumerate(BOTONES_OPCION):
        btn.config(text=opciones[pos], state="normal", bg=COLOR_OPCION, fg=COLOR_OPCION_TEXTO)

    contar_tiempo()


def responder(opcion_elegida, vino_de_red=False):
    """RF-04 y RF-06: Validar jugada y actualizar puntaje."""
    if ESTADO["bloqueado"]:
        return

    if not vino_de_red:
        if ESTADO["modo"] == "J1" and ESTADO["turno"] != 1:
            return
        if ESTADO["modo"] == "J2" and ESTADO["turno"] != 2:
            return

    ESTADO["bloqueado"] = True

    if ESTADO["id_timer"] is not None:
        VENTANA.after_cancel(ESTADO["id_timer"])
        ESTADO["id_timer"] = None

    if not vino_de_red and ESTADO["conexion"] is not None:
        enviar_mensaje("JUGADA", opcion_elegida)

    for btn in BOTONES_OPCION:
        btn.config(state="disabled")

    _, _, correcta = PREGUNTAS[ESTADO["indice"]]
    BOTONES_OPCION[int(correcta) - 1].config(bg=COLOR_CORRECTO)

    if opcion_elegida == correcta:
        if ESTADO["modo"] in ("J1", "J2") and ESTADO["turno"] == 2:
            ESTADO["j2"] += 10
        else:
            ESTADO["j1"] += 10
        actualizar_marcador()
        ESTADO["lbl_estado"].config(text="¡Correcto! +10 puntos", fg=COLOR_CORRECTO)
    else:
        if opcion_elegida in ("1", "2", "3", "4"):
            BOTONES_OPCION[int(opcion_elegida) - 1].config(bg=COLOR_INCORRECTO)
            ESTADO["lbl_estado"].config(text=f"Incorrecto (Correcta: {correcta})", fg=COLOR_INCORRECTO)
        else:
            ESTADO["lbl_estado"].config(text=f"¡Tiempo agotado! (Correcta: {correcta})", fg=COLOR_INCORRECTO)

    ESTADO["indice"] += 1
    VENTANA.after(1000, cargar_pregunta)


def mostrar_resultado():
    """RF-08: Decidir ganador o empate."""
    limpiar_pantalla()

    tk.Label(
        CONTENEDOR,
        text="=== RESULTADO FINAL ===",
        font=("Arial", 16, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TITULO,
    ).pack(pady=(15, 10))

    if ESTADO["modo"] in ("J1", "J2"):
        if ESTADO["j1"] > ESTADO["j2"]:
            resumen = "Ganador: Jugador 1"
        elif ESTADO["j2"] > ESTADO["j1"]:
            resumen = "Ganador: Jugador 2"
        else:
            resumen = "Empate"
        detalle = f"J1: {ESTADO['j1']} pts  |  J2: {ESTADO['j2']} pts"
    else:
        resumen = f"Puntaje final: {ESTADO['j1']} pts"
        detalle = "Modo SINGLEPLAYER completado"

    tk.Label(
        CONTENEDOR,
        text=resumen,
        font=("Arial", 13, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_ACENTO,
    ).pack(pady=5)

    tk.Label(
        CONTENEDOR,
        text=detalle,
        font=("Arial", 11),
        bg=COLOR_FONDO,
        fg=COLOR_TEXTO,
    ).pack(pady=(0, 20))

    tk.Button(
        CONTENEDOR,
        text="Volver al menú",
        font=("Arial", 11, "bold"),
        width=22,
        pady=8,
        command=mostrar_menu,
        **ESTILO_MORADO,
    ).pack(pady=5)

    tk.Button(
        CONTENEDOR,
        text="Salir",
        font=("Arial", 11, "bold"),
        width=22,
        pady=8,
        command=VENTANA.quit,
        **ESTILO_AZUL,
    ).pack(pady=5)


VENTANA.bind("<Key>", lambda e: responder(e.char) if e.char in "1234" else None)

poner_fondo()
mostrar_menu()
VENTANA.mainloop()


