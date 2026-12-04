import socket

import game_logic

PUERTO = 5000


def enviar(conexion, mensaje):
    """Envía una línea de texto al cliente."""
    conexion.sendall((mensaje + "\n").encode("utf-8"))


def pedir_opcion():
    """Pide la jugada del Jugador 1 (local)."""
    while True:
        opcion = input("Tu respuesta (1-4): ").strip()
        if es_opcion_valida(opcion):
            return opcion
        print("Opción inválida.")


def es_opcion_valida(opcion):
    """Comprueba que la respuesta sea una opción del 1 al 4."""
    return opcion in {"1", "2", "3", "4"}


def main():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(("0.0.0.0", PUERTO))
    servidor.listen(1)
    print(f"Servidor escuchando en el puerto {PUERTO}. Esperando al Jugador 2...")

    conexion, direccion = servidor.accept()
    print(f"Jugador 2 conectado desde {direccion[0]}")
    lector = conexion.makefile("r", encoding="utf-8")
    enviar(conexion, "BIENVENIDO|2")

    puntos = [0, 0]
    try:
        i = 0
        while True:
            try:
                texto, opciones = getattr(game_logic, "obtener_pregunta")(i)
            except IndexError:
                break
            jugador = i % 2  # 0 = servidor, 1 = cliente; alternan por pregunta

            # El cliente siempre recibe la pregunta; solo responde si es su turno
            rol = "TU" if jugador == 1 else "ESPERA"
            enviar(conexion, f"PREGUNTA|{i + 1}|{texto}|{';'.join(opciones)}|{rol}")

            print(f"\nPregunta {i + 1}: {texto}")
            for opcion in opciones:
                print(f"   {opcion}")

            if jugador == 0:
                eleccion = pedir_opcion()
            else:
                print("Esperando la jugada del Jugador 2...")
                linea = lector.readline().strip()
                if not linea:
                    raise ConnectionError("El Jugador 2 se desconectó")
                eleccion = linea.split("|")[1]
                if not es_opcion_valida(eleccion):
                    eleccion = "0"  # jugada inválida: cuenta como incorrecta

            acierto = getattr(game_logic, "validar_respuesta")(i, eleccion)
            getattr(game_logic, "sumar_puntos")(puntos, jugador, acierto)
            correcta = getattr(game_logic, "respuesta_correcta")(i)

            enviar(conexion, f"RESULTADO|{int(acierto)}|{correcta}|{puntos[0]}|{puntos[1]}|{jugador + 1}")
            print(f"J{jugador + 1}: {'Correcto' if acierto else 'Incorrecto'} -> J1: {puntos[0]} | J2: {puntos[1]}")
            i += 1

        if puntos[0] > puntos[1]:
            ganador = "Jugador 1"
        elif puntos[1] > puntos[0]:
            ganador = "Jugador 2"
        else:
            ganador = "Empate"
        enviar(conexion, f"FIN|{puntos[0]}|{puntos[1]}|{ganador}")
        print(f"\n=== RESULTADO FINAL ===\nJ1: {puntos[0]} | J2: {puntos[1]}\n{ganador}")
    except (ConnectionError, OSError) as error:
        print(f"Partida interrumpida: {error}")
    finally:
        conexion.close()
        servidor.close()


if __name__ == "__main__":
    main()#A LA COMPUTADORA "SERVER" SE UNIRA EL CLIENTE, Y POR EL MOMENTO DECIDIREMOS SI LA CONEXION SERA MEDIANTE LAN O WIFI"
