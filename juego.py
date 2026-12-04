#MENU DEL JUEGO 
#AUTOR: JOHAN DARIO AVALOS GUILCAPI
import tkinter as tk

VENTANA = tk.Tk()
VENTANA.title("TRIVIA LAN")
VENTANA.geometry("520x350")
VENTANA.configure(bg="#1E293B")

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
    "lbl_marcador": None,
    "lbl_pregunta": None,
    "lbl_estado": None,
}

CONTENEDOR = tk.Frame(VENTANA, bg="#1E293B", padx=20, pady=15)
CONTENEDOR.pack(fill="both", expand=True)

BOTONES_OPCION = []

def limpiar_pantalla():
    
    for widget in CONTENEDOR.winfo_children():
        widget.destroy()


def mostrar_menu():

    limpiar_pantalla()

    tk.Label(
        CONTENEDOR,
        text="TRIVIA LAN",
        font=("Arial", 20, "bold"),
        bg="#1E293B",
        fg="#38BDF8",
    ).pack(pady=(10, 5))

    tk.Label(
        CONTENEDOR,
        text="Selecciona un modo para iniciar",
        font=("Arial", 11),
        bg="#1E293B",
        fg="#94A3B8",
    ).pack(pady=(0, 20))

    tk.Button(
        CONTENEDOR,
        text="1. MULTIPLAYER (J1 vs J2)",
        font=("Arial", 11, "bold"),
        width=26,
        pady=8,
        command=lambda: iniciar_juego("MULTIPLAYER"),
    ).pack(pady=6)

    tk.Button(
        CONTENEDOR,
        text="2. SINGLEPLAYER",
        font=("Arial", 11, "bold"),
        width=26,
        pady=8,
        command=lambda: iniciar_juego("SINGLEPLAYER"),
    ).pack(pady=6)

    tk.Button(
        CONTENEDOR,
        text="3. Salir",
        font=("Arial", 11, "bold"),
        width=26,
        pady=8,
        command=VENTANA.quit,
    ).pack(pady=(14, 0))


def iniciar_juego(modo_elegido):
   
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
        bg="#1E293B",
        fg="#38BDF8",
    )
    lbl_marcador.pack(pady=(0, 8))
    ESTADO["lbl_marcador"] = lbl_marcador

    lbl_pregunta = tk.Label(
        CONTENEDOR,
        text="",
        font=("Arial", 13, "bold"),
        bg="#1E293B",
        fg="#F8FAFC",
        wraplength=460,
    )
    lbl_pregunta.pack(pady=10)
    ESTADO["lbl_pregunta"] = lbl_pregunta

    frame_ops = tk.Frame(CONTENEDOR, bg="#1E293B")
    frame_ops.pack(pady=10)

    for idx in range(4):
        num_texto = str(idx + 1)
        btn = tk.Button(
            frame_ops,
            text="",
            width=18,
            font=("Arial", 11),
            command=lambda n=num_texto: responder(n),
        )
        btn.grid(row=idx // 2, column=idx % 2, padx=6, pady=6)
        BOTONES_OPCION.append(btn)

    lbl_estado = tk.Label(
        CONTENEDOR,
        text="",
        font=("Arial", 11),
        bg="#1E293B",
        fg="#94A3B8",
    )
    lbl_estado.pack(pady=10)
    ESTADO["lbl_estado"] = lbl_estado


def actualizar_marcador():
    
    lbl_marcador = ESTADO["lbl_marcador"]
    if lbl_marcador is None:
        return
    if ESTADO["modo"] == "MULTIPLAYER":
        lbl_marcador.config(
            text=f"J1: {ESTADO['j1']} pts  |  J2: {ESTADO['j2']} pts  |  Turno: J{ESTADO['turno']}"
        )
    else:
        lbl_marcador.config(text=f"Puntaje: {ESTADO['j1']} pts")


def cargar_pregunta():
    
    idx_actual = ESTADO["indice"]
    if idx_actual >= len(PREGUNTAS):
        mostrar_resultado()
        return

    ESTADO["bloqueado"] = False
    if ESTADO["modo"] == "MULTIPLAYER":
        ESTADO["turno"] = 1 if idx_actual % 2 == 0 else 2

    actualizar_marcador()
    texto_p, opciones, _ = PREGUNTAS[idx_actual]

    lbl_pregunta = ESTADO["lbl_pregunta"]
    if lbl_pregunta is not None:
        lbl_pregunta.config(text=f"Pregunta {idx_actual + 1}: {texto_p}")

    lbl_estado = ESTADO["lbl_estado"]
    if lbl_estado is not None:
        lbl_estado.config(text="Elige una opción (1-4)", fg="#94A3B8")

    for pos, btn in enumerate(BOTONES_OPCION):
        btn.config(text=opciones[pos], state="normal")


def responder(opcion_elegida):
    
    if ESTADO["bloqueado"]:
        return
    ESTADO["bloqueado"] = True

    for btn in BOTONES_OPCION:
        btn.config(state="disabled")

    _, _, correcta = PREGUNTAS[ESTADO["indice"]]
    lbl_estado = ESTADO["lbl_estado"]

    if opcion_elegida == correcta:
        if ESTADO["modo"] == "MULTIPLAYER" and ESTADO["turno"] == 2:
            ESTADO["j2"] += 10
        else:
            ESTADO["j1"] += 10
        actualizar_marcador()
        if lbl_estado is not None:
            lbl_estado.config(text="¡Correcto! +10 puntos", fg="#22C55E")
    else:
        if lbl_estado is not None:
            lbl_estado.config(
                text=f"Incorrecto (Correcta: {correcta})",
                fg="#EF4444",
            )

    ESTADO["indice"] += 1
    VENTANA.after(1000, cargar_pregunta)


def mostrar_resultado():
    limpiar_pantalla()

    tk.Label(
        CONTENEDOR,
        text="=== RESULTADO FINAL ===",
        font=("Arial", 16, "bold"),
        bg="#1E293B",
        fg="#38BDF8",
    ).pack(pady=(15, 10))

    if ESTADO["modo"] == "MULTIPLAYER":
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
        bg="#1E293B",
        fg="#22C55E",
    ).pack(pady=5)

    tk.Label(
        CONTENEDOR,
        text=detalle,
        font=("Arial", 11),
        bg="#1E293B",
        fg="#F8FAFC",
    ).pack(pady=(0, 20))

    tk.Button(
        CONTENEDOR,
        text="Volver al menú",
        font=("Arial", 11, "bold"),
        width=22,
        pady=8,
        command=mostrar_menu,
    ).pack(pady=5)

    tk.Button(
        CONTENEDOR,
        text="Salir",
        font=("Arial", 11, "bold"),
        width=22,
        pady=8,
        command=VENTANA.quit,
    ).pack(pady=5)


mostrar_menu()
VENTANA.mainloop()



