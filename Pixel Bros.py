import pygame
import sys
import os
from enum import Enum
from characters import Character, CharacterType, Platform

# Constantes
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    WIN = "win"
    GAME_OVER = "game_over"

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Pixel Bros - Parkour City")
        self.clock = pygame.time.Clock()
        
        # Cargar fuente personalizada
        self.assets_path = os.path.dirname(__file__)
        try:
            self.font_large = pygame.font.Font(os.path.join(self.assets_path, "Minecraft.ttf"), 80)
            self.font_medium = pygame.font.Font(os.path.join(self.assets_path, "Minecraft.ttf"), 50)
            self.font_small = pygame.font.Font(os.path.join(self.assets_path, "Minecraft.ttf"), 36)
        except:
            print("No se encontró Minecraft.ttf, usando fuente por defecto")
            self.font_large = pygame.font.Font(None, 80)
            self.font_medium = pygame.font.Font(None, 50)
            self.font_small = pygame.font.Font(None, 36)
        
        # Cargar imagen de fondo
        self.background = None
        try:
            self.background = pygame.image.load(os.path.join(self.assets_path, "background.png"))
            self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            print("No se encontró background.png")
        
        # Cargar música y sonidos
        self._load_sounds()
        
        # Variables del juego
        self.state = GameState.MENU
        self.player1 = None
        self.player2 = None
        self.player1_at_goal = False
        self.player2_at_goal = False
        self.platforms = []
        self.goal_rect = None
        
    def _load_sounds(self):
        """Cargar archivos de sonido"""
        try:
            self.jump_sound = pygame.mixer.Sound(os.path.join(self.assets_path, "jump sound efect.wav"))
            self.walk_sound = pygame.mixer.Sound(os.path.join(self.assets_path, "walking sound efect.wav"))
            pygame.mixer.music.load(os.path.join(self.assets_path, "Pixelbros.wav"))
            pygame.mixer.music.play(-1)
        except:
            print("No se pudieron cargar los sonidos")
    
    def _create_level(self):
        """Crear el nivel con plataformas aleatorias"""
        import random
        self.platforms = []
        self.player1_at_goal = False
        self.player2_at_goal = False
        
        # Plataforma base (piso)
        self.platforms.append(Platform(0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50, (100, 150, 100)))
        
        # Generar plataformas aleatorias progresivas
        x_pos = 100
        y_pos = 600
        
        while x_pos < SCREEN_WIDTH - 200:
            # Altura aleatoria entre 50 y 100 píxeles de diferencia
            y_offset = random.randint(50, 100)
            y_pos -= y_offset
            
            # Asegurar que no salga de pantalla
            if y_pos < 150:
                y_pos = 150
            
            # Ancho aleatorio entre 120 y 160
            width = random.randint(120, 160)
            color = (random.randint(100, 180), random.randint(80, 150), random.randint(80, 150))
            
            self.platforms.append(Platform(x_pos, y_pos, width, 20, color))
            
            # Distancia horizontal aleatoria
            x_pos += random.randint(200, 300)
        
        # Meta final
        self.goal_rect = pygame.Rect(SCREEN_WIDTH - 120, 100, 100, 80)
    
    def _draw_menu(self):
        """Dibujar pantalla del menú"""
        # Dibujar fondo
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((30, 30, 30))
        
        # Overlay oscuro para mejor legibilidad
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Título
        title = self.font_large.render("PIXEL BROS", True, (255, 100, 100))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # Subtítulo
        subtitle = self.font_medium.render("Parkour City", True, (100, 200, 255))
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 250))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Botón START
        button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 400, 200, 80)
        pygame.draw.rect(self.screen, (100, 200, 100), button_rect)
        pygame.draw.rect(self.screen, (200, 255, 200), button_rect, 3)
        
        start_text = self.font_medium.render("START", True, (255, 255, 255))
        start_rect = start_text.get_rect(center=button_rect.center)
        self.screen.blit(start_text, start_rect)
        
        # Instrucciones
        instr = self.font_small.render("Presiona ESPACIO o haz clic en START", True, (200, 200, 200))
        instr_rect = instr.get_rect(center=(SCREEN_WIDTH // 2, 600))
        self.screen.blit(instr, instr_rect)
        
        return button_rect
    
    def _draw_game(self):
        """Dibujar pantalla de juego"""
        # Dibujar fondo
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((135, 206, 235))  # Cielo azul
        
        # Dibujar plataformas
        for platform in self.platforms:
            platform.draw(self.screen)
        
        # Dibujar meta
        pygame.draw.rect(self.screen, (255, 215, 0), self.goal_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), self.goal_rect, 3)
        flag_text = self.font_medium.render("META", True, (255, 255, 255))
        flag_rect = flag_text.get_rect(center=self.goal_rect.center)
        self.screen.blit(flag_text, flag_rect)
        
        # Dibujar jugadores
        self.player1.draw(self.screen)
        if self.player2:
            self.player2.draw(self.screen)
        
        # Info del juego
        info = self.font_small.render(f"P1: {self.player1.character_type.value} | P2: {self.player2.character_type.value}", True, (255, 255, 255))
        self.screen.blit(info, (10, 10))
        controls1 = self.font_small.render("P1: A/D Mover - W Saltar - S Wall Jump", True, (100, 255, 100))
        controls2 = self.font_small.render("P2: Flechas Mover - UP Saltar - DOWN Wall Jump", True, (100, 200, 255))
        self.screen.blit(controls1, (10, 50))
        self.screen.blit(controls2, (10, 85))
        
        # Mostrar estado de meta
        if self.player1_at_goal:
            p1_status = self.font_small.render("P1: EN META ✓", True, (100, 255, 100))
            self.screen.blit(p1_status, (10, 120))
        if self.player2_at_goal:
            p2_status = self.font_small.render("P2: EN META ✓", True, (100, 255, 100))
            self.screen.blit(p2_status, (SCREEN_WIDTH - 250, 10))
    
    def _draw_win(self):
        """Dibujar pantalla de victoria"""
        # Dibujar fondo
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((30, 30, 30))
        
        # Overlay oscuro para mejor legibilidad
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        win_text = self.font_large.render("¡GANARON!", True, (100, 255, 100))
        win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(win_text, win_rect)
        
        char_text = self.font_medium.render(f"¡Excelente trabajo en equipo!", True, (255, 255, 100))
        char_rect = char_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.screen.blit(char_text, char_rect)
        
        restart_text = self.font_medium.render("Presiona SPACE para volver al menú", True, (200, 200, 200))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(restart_text, restart_rect)
    
    def _draw_game_over(self):
        """Dibujar pantalla de game over"""
        # Dibujar fondo
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((30, 30, 30))
        
        # Overlay oscuro para mejor legibilidad
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("¡GAME OVER!", True, (255, 100, 100))
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(game_over_text, game_over_rect)
        
        message = self.font_medium.render("¡Se cayeron!", True, (255, 150, 150))
        message_rect = message.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(message, message_rect)
        
        # Botón Reintentar
        retry_rect = pygame.Rect(200, 400, 350, 120)
        pygame.draw.rect(self.screen, (100, 200, 100), retry_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), retry_rect, 3)
        retry_text = self.font_medium.render("REINTENTAR (R)", True, (255, 255, 255))
        retry_text_rect = retry_text.get_rect(center=retry_rect.center)
        self.screen.blit(retry_text, retry_text_rect)
        
        # Botón Salir
        quit_rect = pygame.Rect(650, 400, 350, 120)
        pygame.draw.rect(self.screen, (200, 100, 100), quit_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), quit_rect, 3)
        quit_text = self.font_medium.render("SALIR (Q)", True, (255, 255, 255))
        quit_text_rect = quit_text.get_rect(center=quit_rect.center)
        self.screen.blit(quit_text, quit_text_rect)
        
        return retry_rect, quit_rect
    
    def _handle_menu_input(self):
        """Manejar entrada en el menú"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self._start_game()
                    self.state = GameState.PLAYING
            if event.type == pygame.MOUSEBUTTONDOWN:
                start_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 400, 200, 80)
                if start_button.collidepoint(event.pos):
                    self._start_game()
                    self.state = GameState.PLAYING
        return True
    
    def _handle_game_input(self):
        """Manejar entrada durante el juego"""
        keys = pygame.key.get_pressed()
        
        # Jugador 1: Usa WASD (solo si no está en la meta)
        if not self.player1_at_goal:
            player1_keys = {
                pygame.K_LEFT: keys[pygame.K_a],
                pygame.K_RIGHT: keys[pygame.K_d],
                pygame.K_SPACE: keys[pygame.K_w],
                pygame.K_UP: keys[pygame.K_s]
            }
            self.player1.handle_input(player1_keys)
        else:
            # Congelar entrada de P1
            self.player1.handle_input({
                pygame.K_LEFT: False,
                pygame.K_RIGHT: False,
                pygame.K_SPACE: False,
                pygame.K_UP: False
            })
        
        # Jugador 2: Usa Flechas (solo si no está en la meta)
        if not self.player2_at_goal:
            player2_keys = {
                pygame.K_LEFT: keys[pygame.K_LEFT],
                pygame.K_RIGHT: keys[pygame.K_RIGHT],
                pygame.K_SPACE: keys[pygame.K_UP],
                pygame.K_UP: keys[pygame.K_DOWN]
            }
            self.player2.handle_input(player2_keys)
        else:
            # Congelar entrada de P2
            self.player2.handle_input({
                pygame.K_LEFT: False,
                pygame.K_RIGHT: False,
                pygame.K_SPACE: False,
                pygame.K_UP: False
            })
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True
    
    def _handle_win_input(self):
        """Manejar entrada en pantalla de victoria"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.state = GameState.MENU
                    self.player1 = None
                    self.player2 = None
        return True
    
    def _handle_game_over_input(self):
        """Manejar entrada en pantalla de game over"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self._start_game()
                    self.state = GameState.PLAYING
                elif event.key == pygame.K_q:
                    self.state = GameState.MENU
                    self.player1 = None
                    self.player2 = None
            if event.type == pygame.MOUSEBUTTONDOWN:
                retry_rect, quit_rect = self._draw_game_over()
                if retry_rect.collidepoint(event.pos):
                    self._start_game()
                    self.state = GameState.PLAYING
                elif quit_rect.collidepoint(event.pos):
                    self.state = GameState.MENU
                    self.player1 = None
                    self.player2 = None
        return True
    
    def _start_game(self):
        """Iniciar el juego"""
        self._create_level()
        
        # P1 siempre es JJ
        sprite_path1 = os.path.join(self.assets_path, "sprites-JJ")
        self.player1 = Character(50, 0, CharacterType.JJ, sprite_path1)
        self.player1.set_sounds(self.jump_sound, self.walk_sound)
        
        # P2 siempre es DIEGO
        sprite_path2 = os.path.join(self.assets_path, "sprites-diego")
        self.player2 = Character(100, 0, CharacterType.DIEGO, sprite_path2)
        self.player2.set_sounds(self.jump_sound, self.walk_sound)
    
    def _check_win_condition(self):
        """Verificar si el jugador/jugadores ganaron"""
        # Verificar si P1 llegó a la meta
        if self.player1.rect.colliderect(self.goal_rect):
            self.player1_at_goal = True
        
        # Verificar si P2 llegó a la meta
        if self.player2.rect.colliderect(self.goal_rect):
            self.player2_at_goal = True
        
        # Ambos deben llegar a la meta
        if self.player1_at_goal and self.player2_at_goal:
            self.state = GameState.WIN
    
    def _check_game_over_condition(self):
        """Verificar si hay game over (jugador(es) caen)"""
        if self.player1.y > SCREEN_HEIGHT:
            self.state = GameState.GAME_OVER
        elif self.player2 and self.player2.y > SCREEN_HEIGHT:
            self.state = GameState.GAME_OVER
    
    def run(self):
        """Loop principal del juego"""
        running = True
        
        while running:
            self.clock.tick(FPS)
            
            if self.state == GameState.MENU:
                self._draw_menu()
                running = self._handle_menu_input()
            
            elif self.state == GameState.PLAYING:
                running = self._handle_game_input()
                self.player1.update(self.platforms, self.screen.get_rect())
                if self.player2:
                    self.player2.update(self.platforms, self.screen.get_rect())
                self._check_game_over_condition()
                self._check_win_condition()
                self._draw_game()
            
            elif self.state == GameState.WIN:
                self._draw_win()
                running = self._handle_win_input()
            
            elif self.state == GameState.GAME_OVER:
                self._draw_game_over()
                running = self._handle_game_over_input()
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
