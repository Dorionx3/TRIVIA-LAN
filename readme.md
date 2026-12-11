# Trivia LAN - Proyecto Integrador

Juego de trivia multijugador en Python (modo local y en red LAN mediante cliente-servidor) para la asignatura Lógica de Programación (UIDE), Fase 3.

## Integrantes

Joaquín Sánchez Dillon
Dario Avalos
Sebastian Leiva

## Cómo ejecutarlo

Tener instalado Python 3.
Abrir la terminal en la carpeta del proyecto.
Ejecutar: `python juego.py` y `python game_logic.py`

## Relación entre diagramas (Fase 2) y código

| Diagrama / Parte de la Fase 2 | Archivo y líneas | Qué cambió |
| :--- | :--- | :--- |
| Menú principal | `juego.py` (líneas 1–15 y 81–91) | Se implementó el ciclo `while True` hasta elegir Salir y se agregaron las opciones MULTIPLAYER y SINGLEPLAYER. |
| Flujo de partida | `juego.py` (líneas 16–79) | Se tradujo el ciclo de 4 rondas, el control de turnos y la acumulación de puntajes a Python. |
| Validación de jugada | `game_logic.py` (líneas X–Y) / `juego.py` (líneas 45–52) | Se tradujo el ciclo que repite la solicitud mientras la respuesta no sea válida (adaptado de opciones A–D a 1–4 en el juego). |
| Fin de partida | `game_logic.py` (líneas X–Y) / `juego.py` (líneas 71–78) | Se tradujeron las condiciones `if/elif/else` para evaluar rondas y puntajes y mostrar: gana Jugador 1, gana Jugador 2, empate o la partida continúa. |
# Cambios (fase 4)
| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
| :--- | :--- | :--- | :--- | :--- |
| `enviar(stream, *campos)` | `servidor.py` | El canal de salida y los campos del mensaje | Nada (`None`) | — |
| `recibir(canal_entrada)` | `servidor.py` | El canal de entrada | Lista de campos del mensaje (`list[str]`) | — |
| `ip_local()` | `servidor.py` | Nada | La IP de la red local (`str`) | — |
| `jugar(connection_stream)` | `servidor.py` | El canal de conexión con el cliente | Nada (`None`) | Flujo de partida, Validación de jugada y Fin de partida |
| Bloque principal (sin función) | `servidor.py` | Nada | Nada | Menú principal |
| `limpiar_pantalla()` | `cliente.py` | Nada | Nada (`None`) | — |
| `enviar(*campos)` | `cliente.py` | Los campos del mensaje | Nada (`None`) | — |
| `escuchar(sock, cola)` | `cliente.py` | El socket y la cola de mensajes | Nada (`None`) | — |
| `cerrar_conexion()` | `cliente.py` | Nada | Nada (`None`) | — |
| `mostrar_conexion()` | `cliente.py` | Nada | Nada (`None`) | Menú principal |
| `conectar()` | `cliente.py` | Nada (lee la IP del cuadro de texto) | Nada (`None`) | Menú principal |
| `construir_pantalla_juego()` | `cliente.py` | Nada | Nada (`None`) | Flujo de partida |
| `actualizar_marcador()` | `cliente.py` | Nada (usa el estado de los puntajes) | Nada (`None`) | Flujo de partida |
| `responder(opcion_elegida)` | `cliente.py` | La opción elegida (`str`, "1" a "4") | Nada (`None`) | Flujo de partida |
| `desbloquear()` | `cliente.py` | Nada | Nada (`None`) | Flujo de partida |
| `mostrar_resultado_final(p1, p2, ganador)` | `cliente.py` | Puntaje de J1, puntaje de J2 y el ganador | Nada (`None`) | Fin de partida |
| `mostrar_error(texto)` | `cliente.py` | El mensaje de error (`str`) | Nada (`None`) | — |
| `procesar(linea)` | `cliente.py` | Una línea de texto recibida del servidor | Nada (`None`) | Flujo de partida, Validación de jugada y Fin de partida |
| `revisar_cola()` | `cliente.py` | Nada | Nada (`None`) | — |

FASE V



## Videos explicativos

https://drive.google.com/file/d/1krxVkkH-Kb53wqS7RvWPEJXij7kwRf9b/view?usp=sharing #FASE 3
https://drive.google.com/file/d/1HpW-5pyvkl7Ngq878mQYbm4eQywUbSHr/view?usp=sharing #FASE 4

## Licencia

Este proyecto usa la licencia MIT. El texto completo está en el archivo `LICENSE` de este repositorio.

## Declaración de autoría y créditos

El diseño de los diagramas en RAPTOR (ubicados en `diseno/`) y la programación en Python fueron realizados por los integrantes del equipo.
Se utilizó únicamente la librería estándar de Python 3.
Uso de IA: Se utilizó Gemini como apoyo para revisar la estructura del repositorio, verificar la traducción de los diagramas a Python y redactar este `README.md`. Todo el código y las pruebas fueron revisados y adaptados por el equipo.
