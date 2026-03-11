# =============================================================================
#  JUEGO DE LA CULEBRA (Snake Game)
#  Librería: pygame
#  Descripción: Juego clásico donde la serpiente crece al comer comida.
#               El juego termina si choca con las paredes o con ella misma.
# =============================================================================

import pygame   # Librería principal para el juego
import random   # Para generar posiciones aleatorias de la comida
import sys      # Para salir limpiamente del programa

# -----------------------------------------------------------------------------
# CONFIGURACIÓN GENERAL
# -----------------------------------------------------------------------------
ANCHO_VENTANA  = 600   # Ancho de la ventana en píxeles
ALTO_VENTANA   = 600   # Alto de la ventana en píxeles
TAMAÑO_CELDA   = 20    # Cada bloque ocupa 20x20 píxeles
CELDAS_X       = ANCHO_VENTANA // TAMAÑO_CELDA   # Número de columnas
CELDAS_Y       = ALTO_VENTANA  // TAMAÑO_CELDA   # Número de filas
FPS_INICIAL    = 8     # Velocidad inicial de la serpiente (fotogramas/segundo)
FPS_INCREMENTO = 0.4   # Incremento de velocidad por cada comida comida

# -----------------------------------------------------------------------------
# PALETA DE COLORES  (R, G, B)
# -----------------------------------------------------------------------------
COLOR_FONDO         = (15,  15,  25)   # Fondo oscuro casi negro
COLOR_CUADRICULA    = (30,  30,  45)   # Líneas de la cuadrícula
COLOR_SERPIENTE     = (80,  220, 100)  # Cuerpo de la serpiente (verde)
COLOR_CABEZA        = (140, 255, 140)  # Cabeza de la serpiente (verde claro)
COLOR_COMIDA        = (255,  80,  80)  # Comida (rojo)
COLOR_COMIDA_BONUS  = (255, 215,   0)  # Comida bonus (dorado)
COLOR_TEXTO         = (220, 220, 220)  # Texto principal
COLOR_TEXTO_TITULO  = (80,  220, 100)  # Texto del título
COLOR_GAME_OVER     = (255,  60,  60)  # Texto de Game Over
COLOR_BORDE         = (50,   50,  75)  # Borde del área de juego

# -----------------------------------------------------------------------------
# DIRECCIONES  (delta_x, delta_y)
# -----------------------------------------------------------------------------
DERECHA  = ( 1,  0)
IZQUIERDA= (-1,  0)
ARRIBA   = ( 0, -1)
ABAJO    = ( 0,  1)

# Mapa para bloquear la dirección contraria (no permitir dar la vuelta)
OPUESTO = {
    DERECHA:   IZQUIERDA,
    IZQUIERDA: DERECHA,
    ARRIBA:    ABAJO,
    ABAJO:     ARRIBA,
}


# =============================================================================
# CLASE: Serpiente
# =============================================================================
class Serpiente:
    """Representa la serpiente controlada por el jugador."""

    def __init__(self):
        """Inicializa la serpiente en el centro del tablero con 3 segmentos."""
        cx, cy = CELDAS_X // 2, CELDAS_Y // 2   # Celda central
        # El cuerpo es una lista de tuplas (col, fila); el índice 0 es la cabeza
        self.cuerpo     = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direccion  = DERECHA    # Dirección inicial: moverse a la derecha
        self.crecer     = False      # Bandera: ¿debe crecer en el próximo paso?

    def cambiar_direccion(self, nueva):
        """Cambia la dirección solo si no es la dirección contraria."""
        if nueva != OPUESTO.get(self.direccion):
            self.direccion = nueva

    def mover(self):
        """Avanza la serpiente un paso en la dirección actual."""
        cabeza_x, cabeza_y = self.cuerpo[0]
        dx, dy = self.direccion
        nueva_cabeza = (cabeza_x + dx, cabeza_y + dy)
        self.cuerpo.insert(0, nueva_cabeza)   # Agrega nueva cabeza al frente
        if not self.crecer:
            self.cuerpo.pop()   # Elimina la cola para mantener el tamaño
        else:
            self.crecer = False  # La serpiente creció; resetear bandera

    def cabeza(self):
        """Devuelve la posición de la cabeza."""
        return self.cuerpo[0]

    def choca_con_pared(self):
        """Retorna True si la cabeza está fuera de los límites."""
        x, y = self.cabeza()
        return x < 0 or x >= CELDAS_X or y < 0 or y >= CELDAS_Y

    def choca_consigo_misma(self):
        """Retorna True si la cabeza toca algún segmento del cuerpo."""
        return self.cabeza() in self.cuerpo[1:]

    def dibujar(self, superficie):
        """Dibuja todos los segmentos de la serpiente en la superficie."""
        for i, (cx, cy) in enumerate(self.cuerpo):
            rect = pygame.Rect(
                cx * TAMAÑO_CELDA + 1,   # +1 para dejar pequeño margen
                cy * TAMAÑO_CELDA + 1,
                TAMAÑO_CELDA - 2,        # -2 para el margen del otro lado
                TAMAÑO_CELDA - 2,
            )
            color = COLOR_CABEZA if i == 0 else COLOR_SERPIENTE
            pygame.draw.rect(superficie, color, rect, border_radius=4)


# =============================================================================
# CLASE: Comida
# =============================================================================
class Comida:
    """Representa un ítem de comida que aparece en posición aleatoria."""

    def __init__(self, cuerpo_serpiente, bonus=False):
        """
        Genera la comida en una celda libre (no ocupada por la serpiente).
        bonus: si es True, la comida vale 3 puntos en lugar de 1.
        """
        self.bonus  = bonus
        self.color  = COLOR_COMIDA_BONUS if bonus else COLOR_COMIDA
        self.valor  = 3 if bonus else 1
        self.pos    = self._posicion_aleatoria(cuerpo_serpiente)

    def _posicion_aleatoria(self, cuerpo_serpiente):
        """Elige una celda vacía al azar."""
        celdas_libres = [
            (x, y)
            for x in range(CELDAS_X)
            for y in range(CELDAS_Y)
            if (x, y) not in cuerpo_serpiente
        ]
        return random.choice(celdas_libres) if celdas_libres else (0, 0)

    def dibujar(self, superficie):
        """Dibuja la comida como un círculo en su celda."""
        cx, cy = self.pos
        centro = (
            cx * TAMAÑO_CELDA + TAMAÑO_CELDA // 2,
            cy * TAMAÑO_CELDA + TAMAÑO_CELDA // 2,
        )
        radio = TAMAÑO_CELDA // 2 - 2
        pygame.draw.circle(superficie, self.color, centro, radio)


# =============================================================================
# FUNCIONES AUXILIARES
# =============================================================================

def dibujar_cuadricula(superficie):
    """Dibuja líneas de cuadrícula sobre el fondo para guía visual."""
    for x in range(0, ANCHO_VENTANA, TAMAÑO_CELDA):
        pygame.draw.line(superficie, COLOR_CUADRICULA, (x, 0), (x, ALTO_VENTANA))
    for y in range(0, ALTO_VENTANA, TAMAÑO_CELDA):
        pygame.draw.line(superficie, COLOR_CUADRICULA, (0, y), (ANCHO_VENTANA, y))


def dibujar_borde(superficie):
    """Dibuja un borde decorativo alrededor del área de juego."""
    pygame.draw.rect(superficie, COLOR_BORDE, (0, 0, ANCHO_VENTANA, ALTO_VENTANA), 3)


def mostrar_hud(superficie, fuente, puntaje, longitud, fps_actual):
    """Muestra el puntaje, la longitud y la velocidad en la esquina superior."""
    texto_puntaje  = fuente.render(f"Puntos: {puntaje}", True, COLOR_TEXTO)
    texto_longitud = fuente.render(f"Largo: {longitud}", True, COLOR_TEXTO)
    texto_vel      = fuente.render(f"Vel: {fps_actual:.1f}", True, COLOR_TEXTO)
    superficie.blit(texto_puntaje,  (8, 6))
    superficie.blit(texto_longitud, (160, 6))
    superficie.blit(texto_vel,      (310, 6))


def pantalla_inicio(ventana, fuente_grande, fuente_pequeña):
    """Muestra la pantalla de bienvenida y espera que el jugador presione ENTER."""
    esperando = True
    reloj = pygame.time.Clock()
    tick = 0   # Contador para animación de parpadeo

    while esperando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    esperando = False   # Comienza el juego

        ventana.fill(COLOR_FONDO)
        dibujar_cuadricula(ventana)
        dibujar_borde(ventana)

        # Título
        titulo = fuente_grande.render("🐍  SNAKE", True, COLOR_TEXTO_TITULO)
        ventana.blit(titulo, titulo.get_rect(center=(ANCHO_VENTANA // 2, 200)))

        # Instrucciones
        instrucciones = [
            "Flechas: mover la serpiente",
            "P: pausar   |   ESC: salir",
            "La comida dorada vale 3 puntos",
        ]
        for i, linea in enumerate(instrucciones):
            surf = fuente_pequeña.render(linea, True, COLOR_TEXTO)
            ventana.blit(surf, surf.get_rect(center=(ANCHO_VENTANA // 2, 310 + i * 32)))

        # Texto parpadeante "Presiona ENTER"
        if (tick // 30) % 2 == 0:
            enter_surf = fuente_pequeña.render("Presiona ENTER para jugar", True, COLOR_COMIDA_BONUS)
            ventana.blit(enter_surf, enter_surf.get_rect(center=(ANCHO_VENTANA // 2, 460)))

        pygame.display.flip()
        reloj.tick(60)
        tick += 1


def pantalla_game_over(ventana, fuente_grande, fuente_pequeña, puntaje):
    """Muestra la pantalla de Game Over y permite reiniciar o salir."""
    esperando = True
    reloj = pygame.time.Clock()
    tick = 0

    while esperando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return True    # Reiniciar juego
                if evento.key == pygame.K_ESCAPE:
                    return False   # Salir

        ventana.fill(COLOR_FONDO)
        dibujar_cuadricula(ventana)
        dibujar_borde(ventana)

        # Texto "GAME OVER"
        go_surf = fuente_grande.render("GAME OVER", True, COLOR_GAME_OVER)
        ventana.blit(go_surf, go_surf.get_rect(center=(ANCHO_VENTANA // 2, 210)))

        # Puntaje final
        pts_surf = fuente_pequeña.render(f"Puntaje final: {puntaje}", True, COLOR_TEXTO)
        ventana.blit(pts_surf, pts_surf.get_rect(center=(ANCHO_VENTANA // 2, 300)))

        # Instrucciones parpadeantes
        if (tick // 30) % 2 == 0:
            reiniciar = fuente_pequeña.render("ENTER: jugar de nuevo   |   ESC: salir", True, COLOR_COMIDA_BONUS)
            ventana.blit(reiniciar, reiniciar.get_rect(center=(ANCHO_VENTANA // 2, 380)))

        pygame.display.flip()
        reloj.tick(60)
        tick += 1


# =============================================================================
# FUNCIÓN PRINCIPAL DEL JUEGO
# =============================================================================

def juego():
    """Ejecuta un ciclo completo de partida. Devuelve el puntaje obtenido."""

    # -- Objetos del juego --
    serpiente = Serpiente()
    comida    = Comida(serpiente.cuerpo)             # Comida normal inicial
    comida_bonus = None                              # Sin comida bonus al inicio
    contador_bonus = 0                               # Cuántas comidas llevamos hasta mostrar bonus

    puntaje   = 0
    fps       = FPS_INICIAL
    pausado   = False

    reloj = pygame.time.Clock()

    # Fuentes de texto (se pasan desde main para no recrearlas)
    return _loop_juego(serpiente, comida, comida_bonus, contador_bonus, puntaje, fps, pausado, reloj)


def _loop_juego(serpiente, comida, comida_bonus, contador_bonus, puntaje, fps, pausado, reloj):
    """Loop interno del juego. Separado para mayor claridad."""

    # Obtener referencias globales de ventana y fuentes
    ventana       = pygame.display.get_surface()
    fuente_hud    = pygame.font.SysFont("consolas", 16, bold=True)
    fuente_pausa  = pygame.font.SysFont("consolas", 36, bold=True)

    while True:
        # ------------------------------------------------------------------
        # 1. MANEJO DE EVENTOS
        # ------------------------------------------------------------------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                # Tecla ESC: salir al instante
                if evento.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                # Tecla P: pausar / reanudar
                if evento.key == pygame.K_p:
                    pausado = not pausado

                # Teclas de dirección (solo si no está pausado)
                if not pausado:
                    if evento.key == pygame.K_RIGHT:
                        serpiente.cambiar_direccion(DERECHA)
                    elif evento.key == pygame.K_LEFT:
                        serpiente.cambiar_direccion(IZQUIERDA)
                    elif evento.key == pygame.K_UP:
                        serpiente.cambiar_direccion(ARRIBA)
                    elif evento.key == pygame.K_DOWN:
                        serpiente.cambiar_direccion(ABAJO)

        # Si está pausado no actualizamos la lógica
        if pausado:
            pausa_surf = fuente_pausa.render("⏸  PAUSA", True, COLOR_COMIDA_BONUS)
            ventana.blit(pausa_surf, pausa_surf.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA // 2)))
            pygame.display.flip()
            reloj.tick(60)
            continue

        # ------------------------------------------------------------------
        # 2. LÓGICA DE MOVIMIENTO Y COLISIONES
        # ------------------------------------------------------------------
        serpiente.mover()

        # Verificar colisión con pared o con sí misma → Game Over
        if serpiente.choca_con_pared() or serpiente.choca_consigo_misma():
            return puntaje   # Termina la partida devolviendo el puntaje

        # Verificar si la cabeza toca la comida normal
        if serpiente.cabeza() == comida.pos:
            serpiente.crecer = True           # La serpiente crecerá en el próximo paso
            puntaje  += comida.valor          # Sumar puntos
            fps      += FPS_INCREMENTO        # Aumentar velocidad
            contador_bonus += 1               # Incrementar contador para bonus

            # Generar nueva comida normal en posición aleatoria
            comida = Comida(serpiente.cuerpo)

            # Cada 5 comidas normales aparece una comida bonus dorada
            if contador_bonus % 5 == 0:
                comida_bonus = Comida(serpiente.cuerpo, bonus=True)

        # Verificar si la cabeza toca la comida bonus (si existe)
        if comida_bonus and serpiente.cabeza() == comida_bonus.pos:
            serpiente.crecer = True
            puntaje  += comida_bonus.valor
            fps      += FPS_INCREMENTO
            comida_bonus = None   # Consumir la comida bonus

        # ------------------------------------------------------------------
        # 3. RENDERIZADO
        # ------------------------------------------------------------------
        ventana.fill(COLOR_FONDO)         # Limpiar pantalla con el fondo
        dibujar_cuadricula(ventana)       # Dibujar cuadrícula
        comida.dibujar(ventana)           # Dibujar comida normal
        if comida_bonus:
            comida_bonus.dibujar(ventana) # Dibujar comida bonus si existe
        serpiente.dibujar(ventana)        # Dibujar serpiente
        dibujar_borde(ventana)            # Borde decorativo encima de todo
        mostrar_hud(ventana, fuente_hud, puntaje, len(serpiente.cuerpo), fps)  # HUD

        pygame.display.flip()   # Actualizar la pantalla
        reloj.tick(fps)         # Controlar la velocidad de actualización


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================

def main():
    """Función principal: inicializa pygame y gestiona el ciclo de pantallas."""
    pygame.init()                                      # Inicializar todos los módulos de pygame
    pygame.display.set_caption("🐍 Juego de la Culebra")  # Título de la ventana
    ventana = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))  # Crear ventana

    # Fuentes para pantallas de inicio y game over
    fuente_grande  = pygame.font.SysFont("consolas", 56, bold=True)
    fuente_pequeña = pygame.font.SysFont("consolas", 22)

    # Mostrar pantalla de inicio una sola vez al lanzar el programa
    pantalla_inicio(ventana, fuente_grande, fuente_pequeña)

    # Bucle de partidas: permite reiniciar sin cerrar el programa
    while True:
        puntaje_final = juego()                         # Jugar una partida
        reiniciar = pantalla_game_over(                 # Mostrar resultado
            ventana, fuente_grande, fuente_pequeña, puntaje_final
        )
        if not reiniciar:
            break   # El jugador eligió salir

    pygame.quit()   # Liberar recursos de pygame
    sys.exit()      # Cerrar el programa


# Ejecutar solo si se corre el archivo directamente (no al importarlo)
if __name__ == "__main__":
    main()
