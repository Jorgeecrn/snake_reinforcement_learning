"""
FASE 1 — La lógica del Snake como "entorno" de aprendizaje por refuerzo.

Aquí NO hay gráficos todavía. Solo las reglas del juego.
El agente (más adelante) solo hablará con este archivo mediante:
    reset()       -> empieza una partida nueva
    step(accion)  -> avanza un paso y devuelve (recompensa, terminado, puntuacion)

Busca los bloques marcados con  TODO  y complétalos.
Cuando termines, ejecuta:   .venv/bin/python snake_game.py
"""

import random

# Direcciones como vectores (dx, dy). En pantalla, y crece hacia ABAJO.
DERECHA   = (1, 0)
ABAJO     = (0, 1)
IZQUIERDA = (-1, 0)
ARRIBA    = (0, -1)

# Orden en el sentido de las agujas del reloj (¡esto será útil para girar!)
SENTIDO_HORARIO = [DERECHA, ABAJO, IZQUIERDA, ARRIBA]

# Acciones RELATIVAS a la dirección actual
RECTO, GIRO_DERECHA, GIRO_IZQUIERDA = 0, 1, 2


class SnakeGame:
    def __init__(self, ancho=20, alto=20):
        self.ancho = ancho   # en casillas
        self.alto = alto
        self.reset()

    def reset(self):
        """Empieza una partida nueva."""
        centro = (self.ancho // 2, self.alto // 2)
        self.direccion = DERECHA
        # La serpiente es una lista de casillas (x, y). La cabeza es el elemento 0.
        self.serpiente = [centro,
                          (centro[0] - 1, centro[1]),
                          (centro[0] - 2, centro[1])]
        self.puntuacion = 0
        self.pasos_sin_comer = 0
        self._colocar_comida()

    def _colocar_comida(self):
        """Pone la comida en una casilla libre al azar."""
        while True:
            x = random.randrange(self.ancho)   
            y = random.randrange(self.alto)    
            if (x, y) not in self.serpiente:   # ¿casilla libre?
                self.comida = (x, y)
                return

    def hay_colision(self, punto):
        """¿Chocaría la serpiente si su cabeza estuviera en `punto`?"""
        x, y = punto
        # TODO 2: devuelve True si `punto` está fuera del tablero
        #         o si coincide con alguna parte del cuerpo de la serpiente.
        #         Pista: el cuerpo es self.serpiente[1:]
        pass

    def _girar(self, accion):
        """Actualiza self.direccion según la acción relativa."""
        i = SENTIDO_HORARIO.index(self.direccion)
        # TODO 3: usa SENTIDO_HORARIO y el índice i para cambiar la dirección:
        #   RECTO          -> misma dirección
        #   GIRO_DERECHA   -> siguiente en sentido horario

        
        #   GIRO_IZQUIERDA -> anterior en sentido horario
        #   Pista: el operador % (módulo) evita salirse de la lista
        pass

    def step(self, accion):
        """Avanza un paso. Devuelve (recompensa, terminado, puntuacion)."""
        self.pasos_sin_comer += 1
        self._girar(accion)

        # Nueva posición de la cabeza
        cx, cy = self.serpiente[0]
        dx, dy = self.direccion
        nueva_cabeza = (cx + dx, cy + dy)

        # TODO 4: completa las reglas y las recompensas:
        #   a) Si hay colisión, o lleva demasiados pasos sin comer
        #      (por ejemplo, más de 100 * len(self.serpiente)),
        #      la partida termina: devuelve (-10, True, self.puntuacion)
        #   b) Inserta la nueva cabeza al principio de self.serpiente
        #   c) Si la cabeza está sobre la comida: suma 1 punto, recompensa +10,
        #      reinicia pasos_sin_comer y coloca comida nueva (la serpiente crece)
        #   d) Si no: recompensa 0 y quita la cola (self.serpiente.pop())
        #
        #   PREGUNTA: ¿por qué crees que hace falta el límite de pasos sin comer?

        recompensa = 0
        return recompensa, False, self.puntuacion


# ----------------------------------------------------------------------
# Prueba rápida: una serpiente que se mueve al AZAR. Debería morir pronto.
# ----------------------------------------------------------------------
if __name__ == "__main__":
    juego = SnakeGame()
    for partida in range(5):
        juego.reset()
        terminado, pasos = False, 0
        while not terminado:
            accion = random.choice([RECTO, GIRO_DERECHA, GIRO_IZQUIERDA])
            recompensa, terminado, puntos = juego.step(accion)
            pasos += 1
            if pasos > 10_000:
                print("⚠️  La partida no termina nunca: revisa el TODO 4")
                break
        print(f"Partida {partida + 1}: {pasos} pasos, {puntos} puntos")
