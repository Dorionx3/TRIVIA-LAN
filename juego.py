"""TRIVIA LAN - Interfaz vibrante animada en Tkinter + Conexión LAN (Sockets)."""

import math
import socket
import threading
import tkinter as tk

HOST = "0.0.0.0"
PUERTO = 5000
SEP = "|"

# Paleta inspirada en el diseño verde lima/esmeralda con burbuja blanca y acento amarillo
BG_VERDE_CLARO = "#A3E635"
BG_VERDE_MEDIO = "#22C55E"
BG_VERDE_OSCURO = "#15803D"
BURBUJA_BLANCA = "#FFFFFF"
BORDE_NEGRO = "#0F172A"
AMARILLO_BADGE = "#D9F99D"
AMARILLO_ACTIVO = "#EAB308"
COLOR_ACENTO = "#065F46"
COLOR_VERDE = "#16A34A"
COLOR_ROJO = "#DC2626"

VENTANA = tk.Tk()
VENTANA.title("TRIVIA LAN")
VENTANA.geometry("820x560")
VENTANA.minsize(640, 480)
VENTANA.configure(bg=BG_VERDE_MEDIO)

# 4 preguntas originales + 4 preguntas de conocimiento general = 8 preguntas
PREGUNTAS = [
    ("¿Capital de Ecuador?", ["1. Lima", "2. Quito", "3. Bogotá", "4. Cali"], "2"),
    ("¿2 + 2 * 2?", ["1. 8", "2. 4", "3. 6", "4. 2"], "3"),
    ("¿Planeta rojo?", ["1. Marte", "2. Venus", "3. Júpiter", "4. Saturno"], "1"),
    ("¿Protocolo con conexión?", ["1. UDP", "2. IP", "3. ICMP", "4. TCP"], "4"),
    (
        "¿Océano que baña las costas de Ecuador?",
        ["1. Atlántico", "2. Pacífico", "3. Índico", "4. Ártico"],
        "2",
    ),
    (
        "¿Quién escribió 'Cien años de soledad'?",
        ["1. Pablo Neruda", "2. Mario Vargas Llosa", "3. Gabriel García Márquez", "4. Jorge Luis Borges"],
        "3",
    ),
    (
        "¿Cuál es el símbolo químico del oro?",
        ["1. Au", "2. Ag", "3. Fe", "4. Go"],
        "1",
    ),
    (
        "¿Cuántos lados tiene un hexágono?",
        ["1. Cinco", "2. Siete", "3. Ocho", "4. Seis"],
        "4",
    ),
]

ESTADO = {
    "modo": "SINGLEPLAYER",  # SINGLEPLAYER, J1 o J2
    "indice": 0,
    "turno": 1,
    "j1": 0,
    "j2": 0,
    "bloqueado": False,
    "tiempo": 10,
    "id_timer": None,
    "id_anim": None,
    "fase_anim": 0.0,
    "conexion": None,
    "lbl_marcador": None,
    "lbl_timer": None,
    "lbl_pregunta": None,
    "lbl_estado": None,
    "barra_canvas": None,
    "barra_rect": None,
    "ui_frame": None,
}

# Canvas de fondo animado que ocupa toda la ventana
FONDO = tk.Canvas(VENTANA, highlightthickness=0, bg=BG_VERDE_MEDIO)
FONDO.pack(fill="both", expand=True)

BOTONES_OPCION = []
CIRCULOS_OPCION = []


def limpiar_interfaz():
    """Cancela temporizadores y limpia los widgets sobre el fondo animado."""
    if ESTADO["id_timer"] is not None:
        VENTANA.after_cancel(ESTADO["id_timer"])
        ESTADO["id_timer"] = None

    BOTONES_OPCION.clear()
    CIRCULOS_OPCION.clear()

    if ESTADO["ui_frame"] is not None and ESTADO["ui_frame"].winfo_exists():
        ESTADO["ui_frame"].destroy()

    marco = tk.Frame(FONDO, bg=BURBUJA_BLANCA, padx=24, pady=18)
    ventana_id = FONDO.create_window(
        FONDO.winfo_width() // 2 if FONDO.winfo_width() > 50 else 410,
        FONDO.winfo_height() // 2 if FONDO.winfo_height() > 50 else 280,
        window=marco,
        tags="ui_panel",
    )
    ESTADO["ui_frame"] = marco
    ESTADO["ui_win_id"] = ventana_id
    return marco


def dibujar_fondo_animado():
    """Dibuja ondas/manchas verdes en movimiento, cruces, puntos y nodos LAN."""
    if not FONDO.winfo_exists():
        return

    w = max(FONDO.winfo_width(), 600)
    h = max(FONDO.winfo_height(), 450)
    fase = ESTADO["fase_anim"]
    ESTADO["fase_anim"] += 0.045

    FONDO.delete("bg_decor")

    # Mantener el panel central centrado al redimensionar la ventana
    if ESTADO.get("ui_win_id") is not None:
        FONDO.coords(ESTADO["ui_win_id"], w // 2, h // 2)

    # Manchas orgánicas en movimiento (estilo ilustración vectorial)
    b1_x = int(w * 0.12 + math.sin(fase) * 28)
    b1_y = int(h * 0.18 + math.cos(fase * 0.8) * 20)
    FONDO.create_oval(
        b1_x - 140, b1_y - 120, b1_x + 140, b1_y + 120,
        fill=BG_VERDE_CLARO, outline="", tags="bg_decor"
    )

    b2_x = int(w * 0.86 + math.cos(fase * 0.9) * 30)
    b2_y = int(h * 0.24 + math.sin(fase) * 22)
    FONDO.create_oval(
        b2_x - 160, b2_y - 130, b2_x + 160, b2_y + 130,
        fill="#4ADE80", outline="", tags="bg_decor"
    )

    b3_x = int(w * 0.22 + math.cos(fase * 0.7) * 25)
    b3_y = int(h * 0.85 + math.sin(fase * 1.1) * 18)
    FONDO.create_oval(
        b3_x - 180, b3_y - 110, b3_x + 180, b3_y + 110,
        fill="#16A34A", outline="", tags="bg_decor"
    )

    b4_x = int(w * 0.82 + math.sin(fase * 0.85) * 26)
    b4_y = int(h * 0.82 + math.cos(fase) * 20)
    FONDO.create_oval(
        b4_x - 150, b4_y - 120, b4_x + 150, b4_y + 120,
        fill=BG_VERDE_OSCURO, outline="", tags="bg_decor"
    )

    # Líneas de red LAN animadas en esquinas superiores
    n1 = (int(w * 0.08), int(h * 0.55 + math.sin(fase * 1.4) * 14))
    n2 = (int(w * 0.16), int(h * 0.42 + math.cos(fase * 1.4) * 14))
    n3 = (int(w * 0.92), int(h * 0.52 + math.cos(fase * 1.3) * 14))
    n4 = (int(w * 0.84), int(h * 0.66 + math.sin(fase * 1.3) * 14))

    FONDO.create_line(n1[0], n1[1], n2[0], n2[1], fill="#ECFCCB", width=2, dash=(5, 4), tags="bg_decor")
    FONDO.create_line(n3[0], n3[1], n4[0], n4[1], fill="#ECFCCB", width=2, dash=(5, 4), tags="bg_decor")

    for px, py in (n1, n2, n3, n4):
        FONDO.create_oval(px - 5, py - 5, px + 5, py + 5, fill=AMARILLO_BADGE, outline=BORDE_NEGRO, width=1, tags="bg_decor")

    # Pequeñas cruces 'x' flotantes a la derecha (como en la imagen)
    for idx in range(3):
        cx = w - 36
        cy = 55 + idx * 24 + int(math.sin(fase + idx) * 5)
        FONDO.create_text(
            cx, cy, text="×", font=("Arial", 15, "bold"), fill="#ECFCCB", tags="bg_decor"
        )

    # Cuadrícula de puntos decorativos en esquina inferior derecha
    base_dx = w - 125
    base_dy = h - 75
    for fila in range(4):
        for col in range(6):
            pulso = 2 + (1 if (fila + col + int(fase * 3)) % 4 == 0 else 0)
            px = base_dx + col * 16
            py = base_dy + fila * 14
            FONDO.create_oval(px - pulso, py - pulso, px + pulso, py + pulso, fill="#DCFCE7", outline="", tags="bg_decor")

    # Signos de interrogación '?' flotando suavemente
    for idx, pos_x in enumerate([0.10, 0.90]):
        qy = int((h * (0.28 + idx * 0.42)) + math.sin(fase * 1.6 + idx * 2) * 12)
        FONDO.create_text(
            int(w * pos_x), qy, text="?", font=("Arial", 22, "bold"), fill="#FEF08A", tags="bg_decor"
        )

    FONDO.tag_lower("bg_decor")
    ESTADO["id_anim"] = VENTANA.after(45, dibujar_fondo_animado)


def crear_tarjeta_pregunta(padre, titulo_arriba, texto_principal):
    """Crea la burbuja blanca con insignia amarilla '?' arriba al estilo de la imagen."""
    envoltura = tk.Frame(padre, bg=BURBUJA_BLANCA)
    envoltura.pack(fill="x", pady=(0, 12))

    # Insignia circular amarilla con '?'
    badge_canvas = tk.Canvas(envoltura, width=64, height=44, bg=BURBUJA_BLANCA, highlightthickness=0)
    badge_canvas.pack()
    badge_canvas.create_oval(10, 2, 54, 42, fill=AMARILLO_ACTIVO, outline=BORDE_NEGRO, width=2)
    badge_canvas.create_text(32, 22, text="?", font=("Arial", 18, "bold"), fill=BORDE_NEGRO)

    # Caja principal con borde oscuro marcado
    caja = tk.Frame(
        envoltura,
        bg=BURBUJA_BLANCA,
        highlightbackground=BORDE_NEGRO,
        highlightthickness=2,
        padx=18,
        pady=12,
    )
    caja.pack(fill="x")

    if titulo_arriba:
        tk.Label(
            caja,
            text=titulo_arriba,
            font=("Arial", 10, "bold"),
            bg=BURBUJA_BLANCA,
            fg=COLOR_ACENTO,
        ).pack(pady=(0, 4))

    lbl = tk.Label(
        caja,
        text=texto_principal,
        font=("Arial", 14, "bold"),
        bg=BURBUJA_BLANCA,
        fg=BORDE_NEGRO,
        wraplength=520,
    )
    lbl.pack()
    return lbl


def crear_fila_pildora(padre, insignia, texto, comando, ancho_texto=26, resaltado=False):
    """Crea un botón tipo píldora con círculo a la izquierda (estilo a/b/c/d de la imagen)."""
    fila = tk.Frame(padre, bg=BURBUJA_BLANCA, cursor="hand2")

    bg_circulo = AMARILLO_ACTIVO if resaltado else AMARILLO_BADGE
    bg_cuerpo = "#ECFCCB" if resaltado else BURBUJA_BLANCA

    circulo = tk.Label(
        fila,
        text=insignia,
        font=("Arial", 11, "bold"),
        width=3,
        bg=bg_circulo,
        fg=BORDE_NEGRO,
        relief="solid",
        bd=2,
        pady=6,
    )
    circulo.pack(side="left")

    cuerpo = tk.Button(
        fila,
        text=texto,
        font=("Arial", 11, "bold"),
        width=ancho_texto,
        bg=bg_cuerpo,
        fg=BORDE_NEGRO,
        activebackground="#FEF08A",
        activeforeground=BORDE_NEGRO,
        relief="solid",
        bd=2,
        pady=6,
        anchor="w",
        padx=12,
        cursor="hand2",
        command=comando,
    )
    cuerpo.pack(side="left", padx=(4, 0))

    def al_entrar(_e):
        if str(cuerpo["state"]) == "normal":
            cuerpo.config(bg="#FEF08A")
            circulo.config(bg=AMARILLO_ACTIVO)

    def al_salir(_e):
        if str(cuerpo["state"]) == "normal":
            cuerpo.config(bg=bg_cuerpo)
            circulo.config(bg=bg_circulo)

    cuerpo.bind("<Enter>", al_entrar)
    cuerpo.bind("<Leave>", al_salir)
    circulo.bind("<Button-1>", lambda _e: cuerpo.invoke() if str(cuerpo["state"]) == "normal" else None)

    return fila, circulo, cuerpo


# ==========================================
# CONEXIÓN LAN (SOCKETS)
# ==========================================
def ip_local():
    """Obtiene la IP LAN para mostrarla al Jugador 1."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def enviar_mensaje(*campos):
    """Envía campos separados por '|' a través del socket."""
    if ESTADO["conexion"] is not None:
        mensaje = SEP.join(str(c) for c in campos) + "\n"
        try:
            ESTADO["conexion"].sendall(mensaje.encode("utf-8"))
        except OSError:
            pass


def escuchar_red():
    """Escucha en segundo plano las respuestas del rival."""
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
    """Abre el puerto 5000 y espera al Jugador 2."""
    panel = limpiar_interfaz()
    crear_tarjeta_pregunta(
        panel,
        "MODO MULTIJUGADOR LAN",
        f"Esperando al Jugador 2...\nIP: {ip_local()}  |  Puerto: {PUERTO}",
    )

    fila_volver, _, _ = crear_fila_pildora(
        panel, "←", "Volver al menú principal", mostrar_menu, ancho_texto=28, resaltado=True
    )
    fila_volver.pack(pady=6)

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
    """Pantalla para que el Jugador 2 escriba la IP del Servidor."""
    panel = limpiar_interfaz()
    crear_tarjeta_pregunta(
        panel,
        "CONEXIÓN CLIENTE LAN",
        "Ingresa la dirección IP del Jugador 1:",
    )

    entrada_ip = tk.Entry(
        panel,
        font=("Arial", 12, "bold"),
        width=22,
        justify="center",
        bg="#F0FDF4",
        fg=BORDE_NEGRO,
        relief="solid",
        bd=2,
    )
    entrada_ip.insert(0, "192.168.50.10")
    entrada_ip.pack(pady=6, ipady=4)

    lbl_error = tk.Label(
        panel, text="", font=("Arial", 10, "bold"), bg=BURBUJA_BLANCA, fg=COLOR_ROJO
    )
    lbl_error.pack(pady=2)

    def conectar():
        try:
            cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            cliente.connect((entrada_ip.get().strip(), PUERTO))
            ESTADO["conexion"] = cliente
            threading.Thread(target=escuchar_red, daemon=True).start()
            iniciar_juego("J2")
        except OSError:
            lbl_error.config(text="No se pudo conectar. Revisa la IP.")

    fila_conectar, _, _ = crear_fila_pildora(
        panel, "✓", "Conectar a la sala", conectar, ancho_texto=26, resaltado=True
    )
    fila_conectar.pack(pady=4)

    fila_volver, _, _ = crear_fila_pildora(
        panel, "←", "Volver al menú", mostrar_menu, ancho_texto=26
    )
    fila_volver.pack(pady=4)


# ==========================================
# INTERFAZ Y LÓGICA DEL JUEGO
# ==========================================
def mostrar_menu():
    """Menú principal llamativo con estilo de burbuja y píldoras."""
    panel = limpiar_interfaz()
    crear_tarjeta_pregunta(
        panel,
        "BIENVENIDO A TRIVIA LAN",
        "Selecciona un modo de juego para comenzar:",
    )

    opciones_menu = [
        ("1", "CREAR SALA LAN (J1)", crear_sala_j1, True),
        ("2", "UNIRSE A SALA LAN (J2)", pantalla_unirse_j2, False),
        ("3", "SINGLEPLAYER", lambda: iniciar_juego("SINGLEPLAYER"), False),
        ("4", "SALIR", VENTANA.quit, False),
    ]

    for letra, texto, cmd, res in opciones_menu:
        fila, _, _ = crear_fila_pildora(panel, letra, texto, cmd, ancho_texto=28, resaltado=res)
        fila.pack(pady=5)


def iniciar_juego(modo_elegido):
    """Reinicia el estado e inicia la partida."""
    ESTADO["modo"] = modo_elegido
    ESTADO["indice"] = 0
    ESTADO["turno"] = 1
    ESTADO["j1"] = 0
    ESTADO["j2"] = 0
    ESTADO["bloqueado"] = False
    construir_pantalla_juego()
    cargar_pregunta()


def construir_pantalla_juego():
    """Crea marcador, barra de tiempo, burbuja de pregunta y 4 píldoras."""
    panel = limpiar_interfaz()

    barra_superior = tk.Frame(panel, bg=BURBUJA_BLANCA)
    barra_superior.pack(fill="x", pady=(0, 4))

    lbl_marcador = tk.Label(
        barra_superior,
        text="",
        font=("Arial", 10, "bold"),
        bg=BURBUJA_BLANCA,
        fg=COLOR_ACENTO,
    )
    lbl_marcador.pack(side="left")
    ESTADO["lbl_marcador"] = lbl_marcador

    lbl_timer = tk.Label(
        barra_superior,
        text="Tiempo: 10s",
        font=("Arial", 10, "bold"),
        bg=BURBUJA_BLANCA,
        fg="#B45309",
    )
    lbl_timer.pack(side="right")
    ESTADO["lbl_timer"] = lbl_timer

    # Barra de tiempo visual
    barra = tk.Canvas(
        panel,
        width=540,
        height=10,
        bg="#DCFCE7",
        highlightthickness=1,
        highlightbackground=BORDE_NEGRO,
    )
    barra.pack(pady=(0, 6))
    rect = barra.create_rectangle(0, 0, 540, 10, fill=COLOR_VERDE, outline="")
    ESTADO["barra_canvas"] = barra
    ESTADO["barra_rect"] = rect

    lbl_pregunta = crear_tarjeta_pregunta(panel, "", "")
    ESTADO["lbl_pregunta"] = lbl_pregunta

    # Cuadrícula 2x2 de opciones tipo píldora
    grid_ops = tk.Frame(panel, bg=BURBUJA_BLANCA)
    grid_ops.pack(pady=4)

    for idx in range(4):
        num_texto = str(idx + 1)
        fila, circulo, btn = crear_fila_pildora(
            grid_ops,
            num_texto,
            "",
            lambda n=num_texto: responder(n),
            ancho_texto=21,
            resaltado=(idx == 2),
        )
        fila.grid(row=idx // 2, column=idx % 2, padx=7, pady=6)
        BOTONES_OPCION.append(btn)
        CIRCULOS_OPCION.append(circulo)

    lbl_estado = tk.Label(
        panel,
        text="",
        font=("Arial", 11, "bold"),
        bg=BURBUJA_BLANCA,
        fg=COLOR_ACENTO,
    )
    lbl_estado.pack(pady=(6, 0))
    ESTADO["lbl_estado"] = lbl_estado


def actualizar_marcador():
    """Actualiza el marcador según el modo."""
    lbl_marcador = ESTADO["lbl_marcador"]
    if ESTADO["modo"] in ("J1", "J2"):
        lbl_marcador.config(
            text=f"J1: {ESTADO['j1']} pts  |  J2: {ESTADO['j2']} pts  |  Turno: J{ESTADO['turno']}"
        )
    else:
        lbl_marcador.config(text=f"Puntaje: {ESTADO['j1']} pts")


def actualizar_barra_tiempo():
    """Ajusta el ancho y color de la barra de tiempo restante."""
    barra = ESTADO["barra_canvas"]
    rect = ESTADO["barra_rect"]
    if barra and rect:
        ancho_total = barra.winfo_width() if barra.winfo_width() > 20 else 540
        ancho = max(0, int(ancho_total * (ESTADO["tiempo"] / 10)))
        color = (
            COLOR_VERDE
            if ESTADO["tiempo"] > 5
            else (AMARILLO_ACTIVO if ESTADO["tiempo"] > 2 else COLOR_ROJO)
        )
        barra.coords(rect, 0, 0, ancho, 10)
        barra.itemconfig(rect, fill=color)


def contar_tiempo():
    """Temporizador de 10 segundos por pregunta."""
    if ESTADO["bloqueado"]:
        return
    ESTADO["lbl_timer"].config(text=f"Tiempo: {ESTADO['tiempo']}s")
    actualizar_barra_tiempo()
    if ESTADO["tiempo"] <= 0:
        responder("0")
        return
    ESTADO["tiempo"] -= 1
    ESTADO["id_timer"] = VENTANA.after(1000, contar_tiempo)


def cargar_pregunta():
    """Carga la siguiente pregunta o muestra el resultado final."""
    idx_actual = ESTADO["indice"]
    if idx_actual >= len(PREGUNTAS):
        mostrar_resultado()
        return

    ESTADO["bloqueado"] = False
    ESTADO["tiempo"] = 10
    if ESTADO["modo"] in ("J1", "J2"):
        ESTADO["turno"] = 1 if idx_actual % 2 == 0 else 2

    actualizar_marcador()
    actualizar_barra_tiempo()
    texto_p, opciones, _ = PREGUNTAS[idx_actual]

    ESTADO["lbl_pregunta"].config(
        text=f"Pregunta {idx_actual + 1}/{len(PREGUNTAS)}: {texto_p}"
    )
    ESTADO["lbl_estado"].config(
        text="Elige una opción o presiona 1-4", fg=COLOR_ACENTO
    )

    for pos, btn in enumerate(BOTONES_OPCION):
        # Quitar el prefijo "1. " si viene duplicado para que se lea limpio junto al círculo
        texto_op = opciones[pos].split(". ", 1)[-1]
        bg_def = "#ECFCCB" if pos == 2 else BURBUJA_BLANCA
        circ_def = AMARILLO_ACTIVO if pos == 2 else AMARILLO_BADGE
        btn.config(
            text=texto_op,
            state="normal",
            bg=bg_def,
            fg=BORDE_NEGRO,
        )
        CIRCULOS_OPCION[pos].config(bg=circ_def, fg=BORDE_NEGRO)

    contar_tiempo()


def responder(opcion_elegida, vino_de_red=False):
    """Evalúa la respuesta, cambia colores, suma puntos y avanza."""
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
    idx_correcta = int(correcta) - 1

    # Resaltar respuesta correcta en verde
    BOTONES_OPCION[idx_correcta].config(
        bg="#BBF7D0", fg=BORDE_NEGRO, disabledforeground=BORDE_NEGRO
    )
    CIRCULOS_OPCION[idx_correcta].config(bg=COLOR_VERDE, fg="#FFFFFF")

    if opcion_elegida == correcta:
        if ESTADO["modo"] in ("J1", "J2") and ESTADO["turno"] == 2:
            ESTADO["j2"] += 10
        else:
            ESTADO["j1"] += 10
        actualizar_marcador()
        ESTADO["lbl_estado"].config(text="¡Correcto! +10 puntos", fg=COLOR_VERDE)
    else:
        if opcion_elegida in ("1", "2", "3", "4"):
            idx_elegida = int(opcion_elegida) - 1
            BOTONES_OPCION[idx_elegida].config(
                bg="#FECACA", fg=BORDE_NEGRO, disabledforeground=BORDE_NEGRO
            )
            CIRCULOS_OPCION[idx_elegida].config(bg=COLOR_ROJO, fg="#FFFFFF")
            ESTADO["lbl_estado"].config(
                text=f"Incorrecto (Correcta: {correcta})", fg=COLOR_ROJO
            )
        else:
            ESTADO["lbl_estado"].config(
                text=f"¡Tiempo agotado! (Correcta: {correcta})", fg=COLOR_ROJO
            )

    ESTADO["indice"] += 1
    VENTANA.after(1100, cargar_pregunta)


def mostrar_resultado():
    """Muestra el resumen final de las 8 preguntas."""
    panel = limpiar_interfaz()

    if ESTADO["modo"] in ("J1", "J2"):
        if ESTADO["j1"] > ESTADO["j2"]:
            resumen = "Ganador: Jugador 1"
        elif ESTADO["j2"] > ESTADO["j1"]:
            resumen = "Ganador: Jugador 2"
        else:
            resumen = "Empate"
        detalle = f"J1: {ESTADO['j1']} pts  |  J2: {ESTADO['j2']} pts"
    else:
        resumen = f"Puntaje final: {ESTADO['j1']} / {len(PREGUNTAS) * 10} pts"
        detalle = "Modo SINGLEPLAYER completado"

    crear_tarjeta_pregunta(
        panel,
        "RESULTADO FINAL",
        f"{resumen}\n{detalle}",
    )

    fila_menu, _, _ = crear_fila_pildora(
        panel, "↻", "Volver al menú", mostrar_menu, ancho_texto=26, resaltado=True
    )
    fila_menu.pack(pady=5)

    fila_salir, _, _ = crear_fila_pildora(
        panel, "×", "Salir", VENTANA.quit, ancho_texto=26
    )
    fila_salir.pack(pady=5)


# Atajo de teclado para responder con 1, 2, 3 o 4
VENTANA.bind("<Key>", lambda e: responder(e.char) if e.char in "1234" else None)

dibujar_fondo_animado()
mostrar_menu()
VENTANA.mainloop()
