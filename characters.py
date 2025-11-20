import pygame
from enum import Enum
import os

class CharacterType(Enum):
    JJ = "JJ"
    DIEGO = "DIEGO"

class Character(pygame.sprite.Sprite):
    def __init__(self, x, y, character_type, assets_path):
        super().__init__()
        self.character_type = character_type
        self.assets_path = assets_path
        
        # Cargar sprites
        self.sprites = self._load_sprites()
        self.current_sprite = 0
        self.animation_counter = 0
        
        # Estado del personaje
        self.x = x
        self.y = y
        self.velocity_x = 0
        self.velocity_y = 0
        self.is_jumping = False
        self.is_falling = False
        self.direction = "right"  # "left" o "right"
        self.is_moving = False
        self.is_wall_sliding = False
        
        # Física
        self.gravity = 0.5
        self.jump_power = 12
        self.max_fall_speed = 15
        self.move_speed = 4
        self.wall_slide_speed = 2
        
        # Sonidos
        self.jump_sound = None
        self.walk_sound = None
        self.last_walk_sound_time = 0
        
        # Imagen actual
        self.image = self.sprites["idle_right"][0]
        self.rect = self.image.get_rect()
        self.rect.x = self.x
        self.rect.y = self.y
    
    def set_sounds(self, jump_sound, walk_sound):
        """Establecer referencias a los sonidos"""
        self.jump_sound = jump_sound
        self.walk_sound = walk_sound
        
    def _load_sprites(self):
        """Cargar todos los sprites del personaje"""
        sprites = {
            "idle_left": [],
            "idle_right": [],
            "walk_left": [],
            "walk_right": [],
            "jump_left": [],
            "jump_right": [],
            "wall_left": [],
            "wall_right": [],
        }
        
        prefix = "diego-" if self.character_type == CharacterType.DIEGO else ""
        scale = 0.3  # Redimensionar sprites al 30% de su tamaño original
        
        def load_and_scale(filename):
            """Cargar imagen y redimensionarla"""
            img = pygame.image.load(os.path.join(self.assets_path, filename))
            new_width = int(img.get_width() * scale)
            new_height = int(img.get_height() * scale)
            return pygame.transform.scale(img, (new_width, new_height))
        
        # Cargar sprites idle
        idle_right = load_and_scale(f"{prefix}stay-lookingright.png")
        idle_left = load_and_scale(f"{prefix}stay-lookingleft.png")
        sprites["idle_right"].append(idle_right)
        sprites["idle_left"].append(idle_left)
        
        # Cargar sprites de caminar
        walk_right_1 = load_and_scale(f"{prefix}walkingright1.png")
        walk_right_2 = load_and_scale(f"{prefix}walkingright2.png")
        walk_left_1 = load_and_scale(f"{prefix}walkingleft1.png")
        walk_left_2 = load_and_scale(f"{prefix}walkingleft2.png")
        sprites["walk_right"] = [walk_right_1, walk_right_2]
        sprites["walk_left"] = [walk_left_1, walk_left_2]
        
        # Cargar sprites de salto
        jump_filename_right = "jumpingright.png" if self.character_type == CharacterType.JJ else "Jumpright.png"
        jump_filename_left = "jumpingleft.png" if self.character_type == CharacterType.JJ else "Jumpleft.png"
        jump_right = load_and_scale(jump_filename_right)
        jump_left = load_and_scale(jump_filename_left)
        sprites["jump_right"].append(jump_right)
        sprites["jump_left"].append(jump_left)
        
        # Cargar sprites de wall slide
        wall_right = load_and_scale(f"{prefix}Stick-to-the-wall-right.png")
        wall_left = load_and_scale(f"{prefix}Stick-to-the-wall-left.png")
        sprites["wall_right"].append(wall_right)
        sprites["wall_left"].append(wall_left)
        
        return sprites
    
    def handle_input(self, keys):
        """Manejar entrada del jugador"""
        self.is_moving = False
        
        # Si keys es un array, usamos get, sino acceso directo
        left_pressed = keys.get(pygame.K_LEFT, False) if isinstance(keys, dict) else keys[pygame.K_LEFT]
        right_pressed = keys.get(pygame.K_RIGHT, False) if isinstance(keys, dict) else keys[pygame.K_RIGHT]
        space_pressed = keys.get(pygame.K_SPACE, False) if isinstance(keys, dict) else keys[pygame.K_SPACE]
        up_pressed = keys.get(pygame.K_UP, False) if isinstance(keys, dict) else keys[pygame.K_UP]
        
        if left_pressed:
            self.velocity_x = -self.move_speed
            self.direction = "left"
            self.is_moving = True
            # Reproducir sonido de caminar solo si no está saltando
            if not self.is_jumping and not self.is_falling:
                current_time = pygame.time.get_ticks()
                if current_time - self.last_walk_sound_time > 300 and self.walk_sound:
                    self.walk_sound.play()
                    self.last_walk_sound_time = current_time
        elif right_pressed:
            self.velocity_x = self.move_speed
            self.direction = "right"
            self.is_moving = True
            # Reproducir sonido de caminar solo si no está saltando
            if not self.is_jumping and not self.is_falling:
                current_time = pygame.time.get_ticks()
                if current_time - self.last_walk_sound_time > 300 and self.walk_sound:
                    self.walk_sound.play()
                    self.last_walk_sound_time = current_time
        else:
            self.velocity_x = 0
        
        if space_pressed and not self.is_jumping and not self.is_falling:
            self.jump()
        
        if up_pressed and self.is_wall_sliding:
            self.wall_jump()
    
    def jump(self):
        """Hacer que el personaje salte"""
        self.is_jumping = True
        self.velocity_y = -self.jump_power
        if self.jump_sound:
            self.jump_sound.play()
    
    def wall_jump(self):
        """Saltar desde una pared"""
        self.is_jumping = True
        self.is_wall_sliding = False
        self.velocity_y = -self.jump_power
        # Saltar hacia el lado opuesto
        self.velocity_x = 6 if self.direction == "left" else -6
        if self.jump_sound:
            self.jump_sound.play()
    
    def update(self, platforms, screen_rect):
        """Actualizar posición y estado del personaje"""
        # Aplicar gravedad
        self.velocity_y += self.gravity
        if self.velocity_y > self.max_fall_speed:
            self.velocity_y = self.max_fall_speed
        
        # Actualizar posición
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Actualizar rectángulo
        self.rect.x = self.x
        self.rect.y = self.y
        
        # Colisiones con plataformas
        self._handle_collisions(platforms)
        
        # Límites de pantalla
        if self.rect.left < 0:
            self.rect.left = 0
            self.x = self.rect.x
        if self.rect.right > screen_rect.width:
            self.rect.right = screen_rect.width
            self.x = self.rect.x
        
        # Caída al vacío
        if self.y > screen_rect.height:
            self.reset_position()
        
        # Actualizar animación
        self._update_animation()
    
    def _handle_collisions(self, platforms):
        """Manejar colisiones con plataformas"""
        self.is_wall_sliding = False
        
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                # Colisión desde arriba
                if self.velocity_y > 0 and self.rect.bottom <= platform.rect.centery:
                    self.rect.bottom = platform.rect.top
                    self.y = self.rect.y
                    self.velocity_y = 0
                    self.is_jumping = False
                    self.is_falling = False
                
                # Colisión desde abajo
                elif self.velocity_y < 0 and self.rect.top >= platform.rect.centery:
                    self.rect.top = platform.rect.bottom
                    self.y = self.rect.y
                    self.velocity_y = 0
                
                # Colisión desde los lados (wall slide)
                elif self.velocity_y > 0 and not self.is_jumping:
                    if self.rect.right <= platform.rect.left + 10 and self.velocity_x > 0:
                        self.is_wall_sliding = True
                        self.velocity_y = self.wall_slide_speed
                    elif self.rect.left >= platform.rect.right - 10 and self.velocity_x < 0:
                        self.is_wall_sliding = True
                        self.velocity_y = self.wall_slide_speed
        
        # Detectar si está cayendo
        if not self.is_wall_sliding and self.velocity_y > 0:
            self.is_falling = True
        else:
            self.is_falling = False
    
    def _update_animation(self):
        """Actualizar la animación actual"""
        self.animation_counter += 1
        
        if self.is_jumping or (self.velocity_y < 0):
            sprite_key = "jump_left" if self.direction == "left" else "jump_right"
            self.current_sprite = 0
        elif self.is_wall_sliding:
            sprite_key = "wall_left" if self.direction == "left" else "wall_right"
            self.current_sprite = 0
        elif self.is_moving:
            sprite_key = "walk_left" if self.direction == "left" else "walk_right"
            if self.animation_counter >= 10:
                self.current_sprite = (self.current_sprite + 1) % len(self.sprites[sprite_key])
                self.animation_counter = 0
        else:
            sprite_key = "idle_left" if self.direction == "left" else "idle_right"
            self.current_sprite = 0
        
        self.image = self.sprites[sprite_key][self.current_sprite]
    
    def draw(self, surface):
        """Dibujar el personaje"""
        surface.blit(self.image, self.rect)
    
    def reset_position(self):
        """Resetear posición a punto de inicio"""
        self.x = self.rect.x
        self.y = 0
        self.velocity_x = 0
        self.velocity_y = 0
        self.is_jumping = False
        self.is_falling = False
        self.is_wall_sliding = False


class Platform(pygame.sprite.Sprite):
    """Clase para las plataformas del juego"""
    def __init__(self, x, y, width, height, color=(100, 100, 100), border_width=3):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.border_width = border_width
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
    
    def draw(self, surface):
        """Dibujar la plataforma con borde negro"""
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, self.border_width)
