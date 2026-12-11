# Trivia LAN - Proyecto Integrador

Juego de trivia multijugador en Python con interfaz gráfica (`tkinter`) y conexión en red local LAN mediante `sockets` (además de modo un jugador), desarrollado para la asignatura Lógica de Programación (UIDE).

## Integrantes

Joaquín Sánchez Dillon
Dario Avalos
Sebastian Leiva

## Cómo ejecutarlo

Tener instalado Python 3.
Abrir la terminal en la carpeta del proyecto.
Ejecutar: `python "juego final.py"`

*(Nota: Si se juega en modo LAN entre dos computadoras, ambas deben estar en la misma red local. El Jugador 1 selecciona **Crear Sala LAN**, comparte la IP mostrada en pantalla y el Jugador 2 selecciona **Unirse a Sala LAN** ingresando esa IP).*

## Relación entre diagramas (Fase 2) y código

| Diagrama / Parte de la Fase 2 | Función / Ubicación en `juego final.py` | Qué cambió |
| :--- | :--- | :--- |
| Menú principal | `mostrar_menu()` | Se reemplazó el ciclo de consola por una interfaz gráfica con botones ovalados para elegir entre Crear Sala LAN (J1), Unirse a Sala LAN (J2), Singleplayer y Salir. |
| Flujo de partida | `iniciar_juego()`, `cargar_pregunta()`, `contar_tiempo()` | Se implementó el ciclo de 4 rondas con temporizador de 10 segundos por pregunta, control de turnos alternados en modo LAN y actualización de puntajes en pantalla. |
| Validación de jugada | `responder()` y enlace `<Key>` | Se controló el bloqueo de botones tras responder o al acabarse el tiempo, evitando clics dobles, respuestas fuera de turno o teclas distintas a `1`–`4`. |
| Fin de partida | `mostrar_resultado()` | Se evaluaron los puntajes finales mediante condiciones `if/elif/else` para determinar si gana el Jugador 1, gana el Jugador 2, hay empate o mostrar el puntaje en Singleplayer. |

## Estructura de funciones (Versión Final)

| Función / Clase | Recibe | Devuelve | Diagrama de la Fase 2 |
| :--- | :--- | :--- | :--- |
| `BotonOvalado` (clase) | Contenedor padre, texto, dimensiones, comando y colores | Un widget personalizado en `Canvas` con forma de píldora | — |
| `ip_local()` | Nada | La dirección IPv4 en la red local (`str`) | — |
| `enviar_mensaje(*campos)` | Los campos del mensaje a transmitir | Nada (`None`) | — |
| `escuchar_red()` | Nada | Nada (`None`) | Flujo de partida |
| `crear_sala_j1()` | Nada | Nada (`None`) | Menú principal |
| `pantalla_unirse_j2()` | Nada | Nada (`None`) | Menú principal |
| `limpiar_pantalla()` | Nada | Nada (`None`) | — |
| `mostrar_menu()` | Nada | Nada (`None`) | Menú principal |
| `iniciar_juego(modo_elegido)` | El modo de juego (`"J1"`, `"J2"` o `"SINGLEPLAYER"`) | Nada (`None`) | Flujo de partida |
| `construir_pantalla_juego()` | Nada | Nada (`None`) | Flujo de partida |
| `actualizar_marcador()` | Nada (lee los puntajes y turno desde `ESTADO`) | Nada (`None`) | Flujo de partida |
| `contar_tiempo()` | Nada | Nada (`None`) | Flujo de partida |
| `cargar_pregunta()` | Nada | Nada (`None`) | Flujo de partida |
| `responder(opcion_elegida, vino_de_red)` | La opción elegida (`"0"` a `"4"`) y si proviene del socket | Nada (`None`) | Validación de jugada |
| `mostrar_resultado()` | Nada | Nada (`None`) | Fin de partida |

## Videos explicativos

https://drive.google.com/file/d/1krxVkkH-Kb53wqS7RvWPEJXij7kwRf9b/view?usp=sharing #FASE 3
https://drive.google.com/file/d/1HpW-5pyvkl7Ngq878mQYbm4eQywUbSHr/view?usp=sharing #FASE 4
https://drive.google.com/file/d/18xNkkmKHIvL7ZEg_F-dQ7ix2OSiXf0hb/view?usp=sharing #FASE 5

## Licencia

Este proyecto usa la licencia MIT. El texto completo está en el archivo `LICENSE` de este repositorio.

## Declaración de autoría y créditos

El diseño de los diagramas en RAPTOR (ubicados en `diseno/`) y la programación en Python fueron realizados por los integrantes del equipo.
Se utilizó únicamente la librería estándar de Python 3 (`tkinter`, `socket`, `threading`, `os`). *(Opcionalmente soporta Pillow si se incluye una imagen de fondo personalizada).*
Uso de IA: Se utilizó Gemini como apoyo para revisar la estructura del repositorio, verificar la traducción de los diagramas a Python y redactar este `README.md`. Todo el código y las pruebas fueron revisados y adaptados por el equipo.
