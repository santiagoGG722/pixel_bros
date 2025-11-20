# Pixel Bros - Parkour City Demo

Un juego de plataformeo 2D donde los personajes deben hacer parkour por la ciudad para alcanzar la meta.

## Características

✨ **Pantalla de menú inicial** - Presiona ESPACIO o haz clic en START
✨ **Selección de personajes** - Elige entre JJ y Diego
✨ **Mecánicas de plataformeo**:
   - Movimiento izquierda/derecha con flechas
   - Saltos normales
   - Wall slide (deslizarse en paredes)
   - Wall jump (saltar desde paredes)
✨ **Nivel con edificios y plataformas** - Diseño progresivo de dificultad
✨ **Meta final** - Llega a la bandera dorada para ganar
✨ **Pantalla de victoria** - Celebra tu logro

## Controles

| Tecla | Acción |
|-------|--------|
| ← → | Moverse izquierda/derecha |
| ESPACIO | Saltar |
| ↑ | Wall Jump (mientras estás en una pared) |
| Clic del ratón | Interactuar con botones en menús |

## Cómo ejecutar

### Requisitos
- Python 3.7+
- pygame

### Instalación de dependencias
```bash
pip install pygame
```

### Ejecutar el juego
```bash
# Opción 1: Desde main.py
python main.py

# Opción 2: Desde Pixel Bros.py
python "Pixel Bros.py"
```

## Archivos del proyecto

- `main.py` - Archivo principal del juego (también está en "Pixel Bros.py")
- `characters.py` - Clases de personajes y plataformas
- `sprites-JJ/` - Sprites del personaje JJ
- `sprites-diego/` - Sprites del personaje Diego
- `Pixelbros.wav` - Música de fondo
- `jump sound efect.wav` - Sonido de salto
- `walking sound efect.wav` - Sonido de movimiento

## Estructura de clases

### Character
- Maneja el movimiento, animaciones y colisiones del jugador
- Soporta diferentes tipos de personajes (JJ y Diego)
- Implementa sistema de gravedad y física realista

### Platform
- Representa plataformas colisionables
- Soporta colisiones desde todos los ángulos

### Game
- Gestiona los estados del juego
- Controla transiciones entre pantallas
- Maneja entrada de usuario

## Estados del juego

1. **MENU** - Pantalla principal
2. **CHARACTER_SELECT** - Selección de personaje
3. **PLAYING** - Juego en ejecución
4. **WIN** - Pantalla de victoria

## Próximas mejoras

- Múltiples niveles
- Sistema de vidas
- Enemigos
- Recolectables
- Efectos visuales mejorados
- Pantalla de game over

¡Diviértete jugando!
