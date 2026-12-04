import socket

PUERTO = 5000


def pedir_opcion():
    """Pide la jugada hasta que sea válida."""
    while True:
        opcion = input("Tu respuesta (1-4): ").strip()
        if opcion in {"1", "2", "3", "4"}:
            return opcion
        print("Opción inválida.")


def main():
    ip = input("IP del servidor (Enter = esta misma PC): ").strip() or "127.0.0.1"
    try:
        sock = socket.create_connection((ip, PUERTO), timeout=5)
    except OSError as error:
        print(f"No se pudo conectar: {error}")
        return
    sock.settimeout(None)

    with sock, sock.makefile("r", encoding="utf-8") as lector:
        for linea in lector:
            partes = linea.strip().split("|")
            tipo = partes[0]

            if tipo == "BIENVENIDO":
                print(f"Conectado. Eres el Jugador {partes[1]}.")

            elif tipo == "PREGUNTA":
                _, numero, texto, opciones, rol = partes
                print(f"\nPregunta {numero}: {texto}")
                for opcion in opciones.split(";"):
                    print(f"   {opcion}")
                if rol == "TU":
                    sock.sendall(f"RESP|{pedir_opcion()}\n".encode("utf-8"))
                else:
                    print("Turno del Jugador 1, esperando...")

            elif tipo == "RESULTADO":
                _, acierto, correcta, j1, j2, quien = partes
                if acierto == "1":
                    print(f"J{quien} acertó. +10 puntos")
                else:
                    print(f"J{quien} falló (Correcta: {correcta})")
                print(f"Marcador -> J1: {j1} pts | J2: {j2} pts")

            elif tipo == "FIN":
                _, j1, j2, ganador = partes
                print("\n=== RESULTADO FINAL ===")
                print(f"J1: {j1} pts | J2: {j2} pts")
                print(ganador)
                break

    print("Conexión cerrada.")


if __name__ == "__main__":
    main()
