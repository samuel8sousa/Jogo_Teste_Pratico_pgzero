import pgzrun
import math
import random
from pgzero.builtins import Actor, Rect, keyboard,music, sounds

# CONSTANTES DO JOGO
WIDTH = 800
HEIGHT = 600
TITLE = "The skull's leap"
GRAVITY = 800

SKY_TILE_WIDTH = 64 
SKY_TILE_HEIGHT = 64
FLOOR_TILE_WIDTH = 18

# Global Variables
game_state = "menu"
music_on = True
score = 0


class Player:
    def __init__(self, pos):
        self.actor = Actor("idle_player_0",pos)
        self.vx = 0 # velocidade eixo x
        self.vy = 0 # velocidade eixo y
        self.on_ground = False
        self.state = "idle"
        
        self.idle_frames = ["idle_player_0","idle_player_1"]
        self.run_frames = ["run_player_0","run_player_1"]
        
        # Animation controls
        self.current_frame = 0
        self.animation_timer = 0.0
        self.animation_speed = 0.1 # Change frame every 0.1s
        
    def draw(self):
        self.actor.draw()
            
    def update_animation(self,dt):
        # Manages sprite animation    
        self.animation_timer += dt
        
        if self.animation_timer > self.animation_speed:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1)
            
            if self.state == "running":
                if self.current_frame >= len(self.run_frames):
                    self.current_frame = 0 # Loop back
                self.actor.image = self.run_frames[self.current_frame]
            else:
                if self.current_frame >= len(self.idle_frames):
                    self.current_frame = 0
                self.actor.image = self.idle_frames[self.current_frame]
        
    def update_movement(self, dt, platforms):
        # Manages physics and input
        
        self.vx = 0
        self.state = "idle"
        
        if keyboard.left:
            self.vx = - 200
            self.state = "running" 
            self.actor.scale_x = -1
        
        elif keyboard.right:
            self.vx = 200
            self.state = "running"
            self.actor.scale_x = 1
            
        if keyboard.space and self.on_ground:
            self.vy = -500 # Jump
            self.on_ground = False
            sounds.jump.play() 
        
        ## Apply gravity
        self.vy += GRAVITY * dt   
        
        self.actor.x += self.vx * dt #movimentação eixo x
        #fisica de colisões ajustar dps
        
        self.actor.y += self.vy * dt #movimentação eixo y
        self.on_ground = False # Assume in the air
        
        for platform in platforms:
            if self.actor.colliderect(platform):
                #bateu em algo//caindo
                if self.vy > 0 and self.actor.bottom <= platform.top + (self.vy * dt):
                    self.actor.bottom = platform.top  # Land on platform
                    self.vy = 0
                    self.on_ground = True



class Enemy:
    def __init__(self, pos, move_range):
        self.actor = Actor("enemy_move_01", pos)
        self.move_frames = ["enemy_move_01","enemy_move_02","enemy_move_03"] 
        self.state = "moving"
        
        self.current_frame = 0
        self.animation_timer = 0.0
        self.animation_speed = 0.15
        
        self.vx = 100
        self.start_x = pos[0]
        self.min_x = move_range[0]   
        self.max_x = move_range[1]
        
        self.vy = 0
        self.on_ground = False
    
    def draw(self):
        self.actor.draw()
    
    def update_animation(self, dt):
        
        self.animation_timer += dt
        if self.animation_timer > self.animation_speed:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1) % len(self.move_frames)
            self.actor.image = self.move_frames[self.current_frame]
    def update_movement(self, dt, platforms):
        # Patrols its territory
        self.vy += GRAVITY * dt
        
        self.actor.x += self.vx * dt
        self.actor.y += self.vy * dt
        self.on_ground = False
        
        for platform in platforms:
            if self.actor.colliderect(platform):
                if self.vy > 0 and self.actor.bottom <= platform.top + (self.vy * dt):
                    self.actor.bottom = platform.top 
                    self.vy = 0
                    self.on_ground = True
        if self.on_ground:
            self.actor.x += self.vx * dt
            if self.vx > 0:
                self.actor.scale_x = 1
            else:
                self.actor.scale_x = -1
            
            #limites do territorio
            
            if self.actor.x > self.max_x:
                self.vx = -100
                self.actor.x = self.max_x
            elif self.actor.x < self.min_x:
                self.vx = 100
                self.actor.x = self.min_x

#Buttons
start_button = Actor("icon_play_button", pos =(WIDTH /2,250))
music_button = Actor("icon_music_button", pos =(WIDTH /2,350))
exit_button = Actor("icon_exit_button", pos =(WIDTH /2,450))


player = Player(pos=(WIDTH / 2, HEIGHT /2))

platform_width = 150
platform_height = 20

pos_x = (WIDTH - platform_width) / 4
pos_y = HEIGHT / 1.5

invisible_platform = Rect((pos_x, pos_y), (platform_width, platform_height))

platforms = [
    Actor("platform_04", pos=(250, HEIGHT - 100)),
    Actor("platform_04", pos=(150, HEIGHT - 100)),
    Actor("platform_04", pos=(650, HEIGHT - 100)),
    invisible_platform
]      
       
for x in range(0, WIDTH,FLOOR_TILE_WIDTH):
    floor_title = Actor("platform_02", topleft=(x, HEIGHT - 20))
    
    platforms.append(floor_title)

enemies = [
    Enemy(pos = (150, HEIGHT - 150), move_range =(100,200)),
    Enemy(pos = (650, HEIGHT - 150), move_range =(600,700))
]

coins = [
    Actor("coin", pos=(150, HEIGHT - 130)),
    Actor("coin",pos=(650, HEIGHT - 130))
]
clouds = [
    Actor("sky_back", pos=(100, 100)), # Nuvem 1 no canto superior esquerdo
    Actor("sky_back", pos=(WIDTH - 150, 150)), # Nuvem 2 no canto superior direito
    Actor("sky_back", pos=(400, 70)), # Outra nuvem no meio
]

# Árvores
trees = [
    Actor("tree", midbottom=(50, HEIGHT - 20)), # Árvore 1 na esquerda (na altura do chão)
    Actor("tree", midbottom=(WIDTH - 80, HEIGHT - 20)), # Árvore 2 na direita (na altura do chão)
    Actor("tree", midbottom=(250, HEIGHT - 20)), # Outra árvore
]


def draw():
    # "Drawing the game screen"
    screen.clear()
    
    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        draw_game()
    elif game_state == "game_over":
        screen.draw.text("GAME OVER", center=(WIDTH / 2, HEIGHT / 2), fontsize=80)

def update(dt):
    # "Updating game logic"
    if game_state == "menu":
        update_menu()
    elif game_state == "playing":
        update_game(dt)

def on_mouse_down(pos):
    # "Mouse click"
    global game_state, music_on
    
    if game_state == "menu":
        if start_button.collidepoint(pos):
            game_state = "playing"
            game_start()
        elif music_button.collidepoint(pos):
            music_on = not music_on
            if music_on:
                music.unpause()
                music_button.image = "icon_music_button"
            else:
                music.pause()
                music_button.image = "icon_music_disabled"
        elif exit_button.collidepoint(pos):
            quit()

#LOGIC FUNCTIONS

def draw_menu():
    screen.fill((0, 0, 100))
    screen.draw.text("The skull's leap", center=(WIDTH / 2, 100), fontsize=60)
    start_button.draw()
    music_button.draw() 
    exit_button.draw()

def update_menu():
    pass

def draw_game():
    screen.fill((100, 200, 255))
    
    for cloud in clouds:
        cloud.draw()
    
       
    for platform in platforms:
        if isinstance(platform,Actor):
            platform.draw()
        elif isinstance(platform,Rect):
            screen.draw.rect(platform, (255, 0, 0))
    for tree in trees:
        tree.draw()
        
    for coin in coins:
        coin.draw()
        
    for enemy in enemies:
        enemy.draw()
    player.draw()
    
    screen.draw.text(
        f"Score: {score}", 
        topleft=(10, 10), 
        fontsize=40,
        color="white",
        shadow=(1, 1), 
        ocolor="black" 
    )

def update_game(dt):
    global score, game_state
    
    player.update_movement(dt, platforms)
    player.update_animation(dt)
    
    for enemy in enemies:
        enemy.update_movement(dt,platforms)
        enemy.update_animation(dt)
    
    for coin in coins:
        # Se o jogador colidir com a moeda
        if player.actor.colliderect(coin):
            coins.remove(coin) # Remove a moeda da lista
            score += 10
        
        # Enemy collision
        if player.actor.colliderect(enemy.actor):
            
            if player.vy > 0 and player.actor.bottom < enemy.actor.centery:
                enemies.remove(enemy) # Enemy dies
                player.vy = -250 # Small bounce
                sounds.stomp.play()
            else:
                game_state = "game_over"
                music.stop()

def check_menu_click(pos):
    pass


def game_start():
    # "Game start"
    #espaço personagens
    
    music.play("the_pixeltown_grand_prix_looping") # Music loop
    
    if not music_on:
        music.pause()
              
pgzrun.go()

