try:
    import pygame
except ImportError:
    print("Pygame module is not installed!")
    print("Install it with: pip install pygame")
    import sys
    sys.exit(1)

import random
import sys
import math
import json
import os

# Initialize Pygame
pygame.init()

# Get display info
display_info = pygame.display.Info()
SCREEN_WIDTH = display_info.current_w
SCREEN_HEIGHT = display_info.current_h

# Constants - relaxing pastel colors
WIDTH, HEIGHT = 1280, 720
FPS = 60
DEEP_BLUE = (20, 24, 82)
SOFT_PURPLE = (147, 112, 219)
LIGHT_BLUE = (135, 206, 250)
SOFT_PINK = (255, 182, 193)
SOFT_YELLOW = (255, 253, 208)
LAVENDER = (230, 230, 250)
MINT = (189, 252, 201)
PEACH = (255, 218, 185)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Skin definitions with unique abilities
SKINS = {
    'default': {
        'name': 'Basic',
        'color': SOFT_PURPLE,
        'inner': LAVENDER,
        'price': 0,
        'ability': 'Normal shooting',
        'fire_rate': 15,
        'bullet_speed': 8,
        'bullet_color': SOFT_YELLOW,
        'description': 'Standard ship',
        'health': 80
    },
    'rapid': {
        'name': 'Rapid Fire',
        'color': SOFT_PINK,
        'inner': PEACH,
        'price': 100,
        'ability': 'Fast shooting',
        'fire_rate': 8,
        'bullet_speed': 10,
        'bullet_color': SOFT_PINK,
        'description': 'Shoots 2x faster',
        'health': 60
    },
    # ...existing code for other skins...
}

# Save data class
class SaveData:
    def __init__(self):
        self.filepath = os.path.join(os.path.dirname(__file__), 'save.json')
        self.data = self.load()

    def load(self):
        default_data = {
            'coins': 0,
            'owned_skins': ['default'],
            'current_skin': 'default',
            'high_score': 0
        }
        
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    loaded_data = json.load(f)
                    for key, value in default_data.items():
                        if key not in loaded_data:
                            loaded_data[key] = value
                    return loaded_data
            except:
                pass
        
        return default_data

    def save(self):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2)

save_data = SaveData()

# Create screen
def create_screen():
    global WIDTH, HEIGHT, screen, stars
    
    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Space Crystals ✨")
    
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(200)]
    return screen

screen = create_screen()
clock = pygame.time.Clock()
stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(200)]

# ...existing code for all classes (Player, Bullet, Crystal, Particle, Cloud, Button, etc.)...

# Main function
def main():
    global WIDTH, HEIGHT, stars
    
    state = 'menu'
    menu = MainMenu()
    shop = None
    game = None

    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(200)]
                if state == 'menu':
                    menu = MainMenu()
                elif state == 'shop':
                    shop = Shop()
            
            if state == 'menu':
                result = menu.handle_event(event)
                if result == 'game':
                    game = Game()
                    state = 'game'
                elif result == 'shop':
                    shop = Shop()
                    state = 'shop'
                elif result == 'quit':
                    running = False
            
            elif state == 'shop':
                result = shop.handle_event(event)
                if result == 'menu':
                    menu = MainMenu()
                    state = 'menu'
            
            elif state == 'game':
                result = game.handle_event(event)
                if result == 'menu':
                    menu = MainMenu()
                    state = 'menu'
        
        if state == 'menu':
            menu.update()
        elif state == 'shop':
            shop.update()
        elif state == 'game':
            game.update()
        
        if state == 'menu':
            menu.draw()
        elif state == 'shop':
            shop.draw()
        elif state == 'game':
            game.draw()
        
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
