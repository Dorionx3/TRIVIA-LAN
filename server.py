

if __name__ == "__main__":
    main()#A LA COMPUTADORA "SERVER" SE UNIRA EL CLIENTE, Y POR EL MOMENTO DECIimport socket

HOST = "0.0.0.0"
PUERTO = 5000
SEP = "|"

# Mismas preguntas y respuestas correctas de logica.py
PREGUNTAS = [
    ("¿Capital de Ecuador?", ["1. Lima", "2. Quito", "3. Bogotá", "4. Cali"], 2),
    ("¿2 + 2 * 2?", ["1. 8", "2. 4", "3. 6", "4. 2"], 3),
    ("¿Planeta rojo?", ["1. Marte", "2. Venus", "3. Júpiter", "4. Saturno"], 1),
    ("¿Protocolo con conexión?", ["1. UDP", "2. IP", "3. ICMP", "4. TCP"], 4),
]


def enviar(stream, *campos):
    """Envía una línea con los campos unidos por '|'."""
    stream.write(SEP.join(str(c) for c in campos) + "\n")
    stream.flush()


def recibir(canal_entrada):
    """Recibe una línea y la devuelve como lista de campos."""
    linea = canal_entrada.readline()
    if not linea:
        raise ConnectionError("El cliente se desconectó")
    return linea.strip().split(SEP)


def ip_local():
    """Obtiene la IP LAN para mostrarla al otro jugador."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def jugar(connection_stream):
    """Una partida completa: J1 = servidor, J2 = cliente."""
    # RF-02: Inicializar estado
    puntaje_j1 = 0
    puntaje_j2 = 0
    turno = 1
    ronda = 1

    # RF-03: Ciclo de turnos (termina cuando ronda > 4)
    while ronda <= 4:
        texto, opciones, correcta = PREGUNTAS[ronda - 1]

        # Se envía la pregunta al cliente (aunque sea turno de J1)
        enviar(connection_stream, "PREGUNTA", ronda, turno, texto, *opciones)
        print(f"\nTurno J{turno} - P{ronda}: {texto}")
        print("  " + "  ".join(opciones))

        # RF-04: Validar jugada
        jugada_valida = 0
        while jugada_valida != 1:
            if turno == 1:
                # Jugada del servidor (J1) por teclado
                try:
                    respuesta = int(input("Respuesta (1-4):\n"))
                except ValueError:
                    respuesta = 0
            else:
                # Jugada del cliente (J2) por el socket
                print("Esperando jugada de J2...")
                mensaje = recibir(connection_stream)
                try:
                    respuesta = int(mensaje[1])
                except (ValueError, IndexError):
                    respuesta = 0

            if respuesta == 1 or respuesta == 2 or respuesta == 3 or respuesta == 4:
                jugada_valida = 1
            else:
                print("Opción inválida, ingrese una alternativa correcta")
                if turno == 2:
                    enviar(connection_stream, "INVALIDA")

        # RF-06: Actualizar puntaje
        acierto = 0
        if respuesta == correcta:
            acierto = 1
            print("¡Correcto! +10 puntos")
            if turno == 1:
                puntaje_j1 = puntaje_j1 + 10
            else:
                puntaje_j2 = puntaje_j2 + 10
        else:
            print("Incorrecto")

        print(f"Marcador -> J1: {puntaje_j1} | J2: {puntaje_j2}")

        # Se envía el resultado al cliente
        enviar(connection_stream, "RESULTADO", turno, acierto, correcta, puntaje_j1, puntaje_j2)

        # RF-07: Alternar turno
        if turno == 1:
            turno = 2
        else:
            turno = 1

        ronda = ronda + 1

    # RF-08: Decidir ganador o empate
    if puntaje_j1 > puntaje_j2:
        ganador = "J1"
        print("Ganador: Jugador 1")
    elif puntaje_j2 > puntaje_j1:
        ganador = "J2"
        print("Ganador: Jugador 2")
    else:
        ganador = "EMPATE"
        print("Empate")

    enviar(connection_stream, "FIN", puntaje_j1, puntaje_j2, ganador)


# RF-01: Inicializar menú
opcion_menu = 0

while opcion_menu != 2:
    try:
        opcion_menu = int(input("TRIVIA LAN (SERVIDOR) | 1. Jugar | 2. Salir\n"))
    except ValueError:
        opcion_menu = 0

    if opcion_menu == 1:
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, PUERTO))
        servidor.listen(1)
        print(f"Servidor listo. IP para el cliente: {ip_local()}  Puerto: {PUERTO}")
        print("Esperando al jugador 2...")

        conexion, direccion = servidor.accept()
        print(f"J2 conectado desde {direccion[0]}")
        canal = conexion.makefile("rw", encoding="utf-8", newline="\n")

        try:
            jugar(canal)
        except (ConnectionError, OSError) as error:
            print(f"Conexión perdida: {error}")
        finally:
            canal.close()
            conexion.close()
            servidor.close()

    elif opcion_menu == 2:
        print("Saliendo del juego...")
    else:
        print("Opción inválida")
