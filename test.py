try:
    import pygame
except ImportError:
    print("Модуль pygame не установлен!")
    print("Установите его командой: pip install pygame")
    import sys
    sys.exit(1)

import random
import sys
import math
import json
import os

# Инициализация Pygame
pygame.init()

# Получаем информацию о дисплее
display_info = pygame.display.Info()
SCREEN_WIDTH = display_info.current_w
SCREEN_HEIGHT = display_info.current_h

# Константы - релаксирующие пастельные цвета
WIDTH, HEIGHT = 1280, 720  # Стандартное разрешение по умолчанию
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

# Определение скинов с уникальными способностями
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
        'health': 100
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
        'health': 80
    },
    'power': {
        'name': 'Power Shot',
        'color': LIGHT_BLUE,
        'inner': MINT,
        'price': 200,
        'ability': 'Triple shot',
        'fire_rate': 20,
        'bullet_speed': 7,
        'bullet_color': LIGHT_BLUE,
        'triple': True,
        'description': 'Shoots three bullets',
        'health': 90
    },
    'rainbow': {
        'name': 'Rainbow',
        'color': GOLD,
        'inner': SOFT_YELLOW,
        'price': 300,
        'ability': 'Rainbow bullets',
        'fire_rate': 12,
        'bullet_speed': 9,
        'bullet_color': None,
        'rainbow': True,
        'description': 'Colorful powerful bullets',
        'health': 100
    },
    'tank': {
        'name': 'Tank',
        'color': (50, 50, 50),
        'inner': (100, 100, 100),
        'price': 250,
        'ability': 'High defense',
        'fire_rate': 18,
        'bullet_speed': 6,
        'bullet_color': (150, 150, 150),
        'description': 'Extra health',
        'health': 150
    },
    'sniper': {
        'name': 'Sniper',
        'color': (0, 100, 200),
        'inner': (100, 200, 255),
        'price': 350,
        'ability': 'Long range',
        'fire_rate': 25,
        'bullet_speed': 15,
        'bullet_color': (150, 200, 255),
        'description': 'Fast bullets',
        'health': 70
    },
    'ghost': {
        'name': 'Ghost',
        'color': (200, 200, 255),
        'inner': (230, 230, 255),
        'price': 400,
        'ability': 'Phase shots',
        'fire_rate': 14,
        'bullet_speed': 8,
        'bullet_color': (220, 220, 255),
        'description': 'Bullets pass through',
        'phase': True,
        'health': 85
    },
    'burst': {
        'name': 'Burst',
        'color': (255, 100, 0),
        'inner': (255, 150, 50),
        'price': 450,
        'ability': '5-shot burst',
        'fire_rate': 30,
        'bullet_speed': 9,
        'bullet_color': (255, 150, 0),
        'burst': True,
        'description': 'Fires 5 bullets',
        'health': 75
    }
}

# Класс для сохранения данных
class SaveData:
    def __init__(self):
        self.filepath = '/Users/olekzhyrko/Desktop/cucumber/save.json'
        self.data = self.load()

    def load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            'coins': 0,
            'owned_skins': ['default'],
            'current_skin': 'default',
            'high_score': 0
        }

    def save(self):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2)

save_data = SaveData()

# Создание окна - обычный оконный режим с возможностью изменения размера
def create_screen():
    global WIDTH, HEIGHT, screen, stars
    
    WIDTH, HEIGHT = 1280, 720
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Space Crystals ✨")
    
    # Пересоздаем звезды под новое разрешение
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(200)]
    return screen

screen = create_screen()
clock = pygame.time.Clock()

# Статичные звезды для фона
stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(200)]

class Player(pygame.sprite.Sprite):
    def __init__(self, skin_id='default'):
        super().__init__()
        self.skin_id = skin_id
        self.skin = SKINS[skin_id]
        self.size = int(45 * min(WIDTH/1280, HEIGHT/720))
        self.create_image()
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - int(50 * (HEIGHT/720))
        self.speed = int(4 * min(WIDTH/1280, HEIGHT/720))
        self.float_offset = 0
        self.fire_cooldown = 0
        self.max_health = self.skin.get('health', 100)
        self.health = self.max_health
        
        # Активные способности
        self.active_powers = {}

    def create_image(self):
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Эффект щита
        if 'shield' in self.active_powers:
            pygame.draw.circle(self.image, (100, 200, 255, 100), (self.size//2, self.size//2), self.size//2 + 5)
        
        pygame.draw.circle(self.image, self.skin['color'], (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, self.skin['inner'], (self.size//2, self.size//2), self.size//3)
        pygame.draw.circle(self.image, WHITE, (self.size//2, self.size//2), self.size//6)
        
        # Эффект ускорения
        if 'speed' in self.active_powers:
            for i in range(3):
                offset = (i + 1) * 3
                pygame.draw.circle(self.image, (0, 255, 255, 50), (self.size//2, self.size//2), self.size//2 + offset, 2)

    def update(self):
        keys = pygame.key.get_pressed()
        speed = self.speed
        
        # Ускорение от способности
        if 'speed' in self.active_powers:
            speed = int(speed * 1.8)
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += speed
        
        # Плавное покачивание
        self.float_offset += 0.05
        base_y = HEIGHT - int(50 * (HEIGHT/720))
        self.rect.y = base_y + math.sin(self.float_offset) * 5
        
        # ПРОХОЖДЕНИЕ СКВОЗЬ СТЕНЫ
        if self.rect.right < 0:
            self.rect.left = WIDTH
        elif self.rect.left > WIDTH:
            self.rect.right = 0

        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1
        
        # Обновляем визуал при изменении способностей
        self.create_image()

    def shoot(self):
        if self.fire_cooldown > 0:
            return []
        
        fire_rate = self.skin['fire_rate']
        
        # Быстрая стрельба от способности - ЗНАЧИТЕЛЬНО быстрее
        if 'rapid_fire' in self.active_powers:
            fire_rate = int(fire_rate * 0.3)  # В 3 раза быстрее!
        
        self.fire_cooldown = fire_rate
        bullets = []
        
        # Burst выстрел (5 пуль веером)
        if self.skin.get('burst'):
            angles = [-30, -15, 0, 15, 30]
            for angle in angles:
                bullet = Bullet(self.rect.centerx, self.rect.top, self.skin, angle, self.active_powers)
                bullets.append(bullet)
        # Тройной выстрел
        elif self.skin.get('triple'):
            angles = [-20, 0, 20]
            for angle in angles:
                bullet = Bullet(self.rect.centerx, self.rect.top, self.skin, angle, self.active_powers)
                bullets.append(bullet)
        else:
            bullet = Bullet(self.rect.centerx, self.rect.top, self.skin, 0, self.active_powers)
            bullets.append(bullet)
        
        # Двойной урон от способности
        if 'double_damage' in self.active_powers:
            for bullet in bullets:
                bullet.damage = 2
        
        return bullets
    
    def take_damage(self, damage):
        # Щит от способности
        if 'shield' in self.active_powers:
            return False
        
        self.health -= damage
        if self.health < 0:
            self.health = 0
        return self.health <= 0
    
    def add_power(self, power_type, duration):
        self.active_powers[power_type] = duration
    
    def update_powers(self):
        # Уменьшаем время действия способностей
        expired = []
        for power, time_left in self.active_powers.items():
            self.active_powers[power] -= 1
            if self.active_powers[power] <= 0:
                expired.append(power)
        
        for power in expired:
            del self.active_powers[power]

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, skin, angle=0, active_powers=None):
        super().__init__()
        self.active_powers = active_powers or {}
        
        # Больше размер для пуль с усилением
        width = 8 if 'double_damage' in self.active_powers else 6
        height = 25 if 'rapid_fire' in self.active_powers else 20
        
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.skin = skin
        self.damage = 1
        
        # Радужные пули
        if skin.get('rainbow'):
            self.color = random.choice([SOFT_PINK, SOFT_YELLOW, MINT, PEACH, LIGHT_BLUE])
        else:
            self.color = skin['bullet_color']
        
        # Усиленные эффекты
        if 'double_damage' in self.active_powers:
            # Красная обводка для двойного урона
            pygame.draw.ellipse(self.image, (255, 0, 100), (0, 0, width, height))
            pygame.draw.ellipse(self.image, self.color, (1, 1, width-2, height-2))
        elif 'rapid_fire' in self.active_powers:
            # Оранжевый след для быстрой стрельбы
            pygame.draw.ellipse(self.image, (255, 150, 0), (0, 0, width, height))
            pygame.draw.ellipse(self.image, self.color, (1, 2, width-2, height-4))
        else:
            pygame.draw.ellipse(self.image, self.color, (0, 0, width, height))
        
        pygame.draw.ellipse(self.image, WHITE, (width//3, height//3, width//3, height//3))
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        # Угол для тройного выстрела
        speed = skin['bullet_speed']
        if 'rapid_fire' in self.active_powers:
            speed = int(speed * 1.3)
        
        self.speed = speed
        angle_rad = math.radians(angle)
        self.vel_x = math.sin(angle_rad) * 3
        self.vel_y = -self.speed
        self.phase = skin.get('phase', False)

    def update(self):
        self.rect.y += self.vel_y
        self.rect.x += self.vel_x
        if self.rect.bottom < 0 or self.rect.left < -10 or self.rect.right > WIDTH + 10:
            self.kill()

class Crystal(pygame.sprite.Sprite):
    """Красивые собираемые кристаллы"""
    def __init__(self):
        super().__init__()
        base_size = random.randint(20, 35)
        self.size = int(base_size * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.color = random.choice([SOFT_PINK, SOFT_YELLOW, MINT, PEACH, LIGHT_BLUE, LAVENDER])
        
        # Рисуем кристалл
        center = self.size // 2
        points = [
            (center, 0), (center + 5, center - 5), (self.size, center),
            (center + 5, center + 5), (center, self.size), (center - 5, center + 5),
            (0, center), (center - 5, center - 5)
        ]
        pygame.draw.polygon(self.image, self.color, points)
        pygame.draw.polygon(self.image, WHITE, [(center, center-8), (center+3, center), (center, center+8), (center-3, center)])
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.0, 2.0) * (HEIGHT/720)
        self.float_offset = random.uniform(0, math.pi * 2)
        self.health = 1

    def update(self):
        self.rect.y += self.speed
        self.float_offset += 0.02
        self.rect.x += math.sin(self.float_offset) * 0.5
        
        if self.rect.top > HEIGHT:
            self.kill()

    def hit(self):
        self.health -= 1
        return self.health <= 0

class Particle(pygame.sprite.Sprite):
    """Частицы при сборе кристаллов"""
    def __init__(self, x, y, color):
        super().__init__()
        self.size = random.randint(3, 7)
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (self.size//2, self.size//2), self.size//2)
        self.rect = self.image.get_rect(center=(x, y))
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1, 3)
        self.vel_x = math.cos(angle) * speed
        self.vel_y = math.sin(angle) * speed
        self.lifetime = 40

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.vel_y += 0.1
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()

class Cloud(pygame.sprite.Sprite):
    """Декоративные облака"""
    def __init__(self):
        super().__init__()
        self.width = random.randint(100, 200)
        self.height = random.randint(50, 80)
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        alpha = random.randint(15, 35)
        color = (*LAVENDER[:3], alpha)
        pygame.draw.ellipse(self.image, color, (0, 0, self.width, self.height))
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(-100, WIDTH)
        self.rect.y = random.randint(0, HEIGHT - 100)
        self.speed = random.uniform(0.2, 0.6)

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.rect.left = WIDTH + 50
            self.rect.y = random.randint(0, HEIGHT - 100)

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.font = pygame.font.Font(None, 36)

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color
        
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 3, border_radius=10)
        
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

def draw_gradient_background():
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(DEEP_BLUE[0] + (SOFT_PURPLE[0] - DEEP_BLUE[0]) * ratio)
        g = int(DEEP_BLUE[1] + (SOFT_PURPLE[1] - DEEP_BLUE[1]) * ratio)
        b = int(DEEP_BLUE[2] + (SOFT_PURPLE[2] - DEEP_BLUE[2]) * ratio)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

def draw_stars(time_offset=0):
    for star in stars:
        x, y, size = star
        pulse = (math.sin(time_offset * 0.02 + x * 0.01) + 1) / 2
        brightness = int(180 + 75 * pulse)
        color = (brightness, brightness, 255)
        pygame.draw.circle(screen, color, (int(x), int(y)), int(size))

class MainMenu:
    def __init__(self):
        scale = min(WIDTH/1280, HEIGHT/720)
        self.font_title = pygame.font.Font(None, int(96 * scale))
        self.font_normal = pygame.font.Font(None, int(48 * scale))
        
        btn_width = int(300 * scale)
        btn_height = int(80 * scale)
        
        self.play_btn = Button(WIDTH//2 - btn_width//2, HEIGHT//2 - int(50 * scale), btn_width, btn_height, "Play", SOFT_PURPLE, SOFT_PINK)
        self.shop_btn = Button(WIDTH//2 - btn_width//2, HEIGHT//2 + int(50 * scale), btn_width, btn_height, "Shop", LIGHT_BLUE, MINT)
        self.quit_btn = Button(WIDTH//2 - btn_width//2, HEIGHT//2 + int(150 * scale), btn_width, btn_height, "Quit", PEACH, SOFT_PINK)
        
        self.time = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.play_btn.is_clicked(event.pos):
                return 'game'
            if self.shop_btn.is_clicked(event.pos):
                return 'shop'
            if self.quit_btn.is_clicked(event.pos):
                return 'quit'
        return None

    def update(self):
        self.time += 1

    def draw(self):
        draw_gradient_background()
        draw_stars(self.time)
        
        title = self.font_title.render("✨ Space Crystals ✨", True, SOFT_YELLOW)
        scale = min(WIDTH/1280, HEIGHT/720)
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - int(250 * scale)))
        screen.blit(title, title_rect)
        
        coins_text = self.font_normal.render(f"💰 {save_data.data['coins']}", True, GOLD)
        screen.blit(coins_text, (int(40 * scale), int(40 * scale)))
        
        high_score_text = f"High Score: {save_data.data['high_score']}"
        high_score = self.font_normal.render(high_score_text, True, LAVENDER)
        high_score_rect = high_score.get_rect()
        screen.blit(high_score, (WIDTH - high_score_rect.width - int(40 * scale), int(40 * scale)))
        
        self.play_btn.draw(screen)
        self.shop_btn.draw(screen)
        self.quit_btn.draw(screen)

class Settings:
    def __init__(self):
        scale = min(WIDTH/1280, HEIGHT/720)
        self.font_title = pygame.font.Font(None, int(72 * scale))
        self.font_normal = pygame.font.Font(None, int(40 * scale))
        self.font_small = pygame.font.Font(None, int(32 * scale))
        
        btn_size = int(200 * scale)
        self.back_btn = Button(int(40 * scale), int(40 * scale), btn_size, int(70 * scale), "← Back", SOFT_PURPLE, SOFT_PINK)
        
        btn_width = int(400 * scale)
        btn_height = int(80 * scale)
        
        # Кнопка переключения полноэкранного режима
        self.fullscreen_btn = Button(WIDTH//2 - btn_width//2, HEIGHT//2 - int(50 * scale), btn_width, btn_height, "", LIGHT_BLUE, MINT)
        
        self.time = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_btn.is_clicked(event.pos):
                return 'menu'
            
            # Переключение полноэкранного режима
            if self.fullscreen_btn.is_clicked(event.pos):
                save_data.data['fullscreen'] = not save_data.data.get('fullscreen', False)
                save_data.save()
                create_screen()
                return 'settings'  # Пересоздаем настройки с новым разрешением
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                # Быстрое переключение на F
                save_data.data['fullscreen'] = not save_data.data.get('fullscreen', False)
                save_data.save()
                create_screen()
                return 'settings'
        
        return None

    def update(self):
        self.time += 1

    def draw(self):
        draw_gradient_background()
        draw_stars(self.time)
        
        scale = min(WIDTH/1280, HEIGHT/720)
        
        title = self.font_title.render("Settings", True, SOFT_YELLOW)
        title_rect = title.get_rect(center=(WIDTH//2, int(100 * scale)))
        screen.blit(title, title_rect)
        
        self.back_btn.draw(screen)
        
        # Заголовок секции
        section_title = self.font_normal.render("Display Mode", True, LAVENDER)
        section_rect = section_title.get_rect(center=(WIDTH//2, HEIGHT//2 - int(150 * scale)))
        screen.blit(section_title, section_rect)
        
        # Текущий режим
        is_fullscreen = save_data.data.get('fullscreen', False)
        mode_text = "Fullscreen Mode" if is_fullscreen else "Windowed Mode"
        current_mode = self.font_small.render(f"Current: {mode_text}", True, MINT)
        current_rect = current_mode.get_rect(center=(WIDTH//2, HEIGHT//2 - int(100 * scale)))
        screen.blit(current_mode, current_rect)
        
        # Кнопка переключения
        self.fullscreen_btn.text = "Switch to Windowed" if is_fullscreen else "Switch to Fullscreen"
        self.fullscreen_btn.draw(screen)
        
        # Подсказка
        hint = self.font_small.render("Press F to toggle fullscreen", True, WHITE)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT//2 + int(80 * scale)))
        screen.blit(hint, hint_rect)
        
        # Информация о разрешении
        res_info = self.font_small.render(f"Resolution: {WIDTH}x{HEIGHT}", True, PEACH)
        res_rect = res_info.get_rect(center=(WIDTH//2, HEIGHT - int(100 * scale)))
        screen.blit(res_info, res_rect)

class Shop:
    def __init__(self):
        scale = min(WIDTH/1280, HEIGHT/720)
        self.font_title = pygame.font.Font(None, int(72 * scale))
        self.font_normal = pygame.font.Font(None, int(36 * scale))
        self.font_small = pygame.font.Font(None, int(28 * scale))
        
        btn_size = int(200 * scale)
        self.back_btn = Button(int(40 * scale), int(40 * scale), btn_size, int(70 * scale), "← Back", SOFT_PURPLE, SOFT_PINK)
        
        # Создаем кнопки для каждого скина
        self.skin_rects = {}
        card_width = int(240 * scale)
        card_height = int(280 * scale)
        x_spacing = int(280 * scale)
        y_spacing = int(350 * scale)
        x_start = WIDTH//2 - int(420 * scale)
        y_start = HEIGHT//2 - int(200 * scale)
        
        for i, skin_id in enumerate(SKINS.keys()):
            col = i % 3
            row = i // 3
            x = x_start + col * x_spacing
            y = y_start + row * y_spacing
            
            self.skin_rects[skin_id] = {
                'display': pygame.Rect(x, y, card_width, card_height),
                'button': Button(x + int(45 * scale), y + int(230 * scale), int(150 * scale), int(40 * scale), "", MINT, LIGHT_BLUE)
            }
        
        self.time = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_btn.is_clicked(event.pos):
                return 'menu'
            
            # Проверка покупки/выбора скина
            for skin_id, rects in self.skin_rects.items():
                if rects['button'].is_clicked(event.pos):
                    if skin_id in save_data.data['owned_skins']:
                        # Выбрать скин
                        save_data.data['current_skin'] = skin_id
                        save_data.save()
                    else:
                        # Попытка купить
                        price = SKINS[skin_id]['price']
                        if save_data.data['coins'] >= price:
                            save_data.data['coins'] -= price
                            save_data.data['owned_skins'].append(skin_id)
                            save_data.data['current_skin'] = skin_id
                            save_data.save()
        return None

    def update(self):
        self.time += 1

    def draw(self):
        draw_gradient_background()
        draw_stars(self.time)
        
        scale = min(WIDTH/1280, HEIGHT/720)
        
        title = self.font_title.render("Skin Shop", True, SOFT_YELLOW)
        title_rect = title.get_rect(center=(WIDTH//2, int(100 * scale)))
        screen.blit(title, title_rect)
        
        coins_text = self.font_normal.render(f"💰 {save_data.data['coins']}", True, GOLD)
        coins_rect = coins_text.get_rect()
        screen.blit(coins_text, (WIDTH - coins_rect.width - int(40 * scale), int(50 * scale)))
        
        self.back_btn.draw(screen)
        
        # Отрисовка скинов
        for skin_id, skin in SKINS.items():
            rects = self.skin_rects[skin_id]
            display_rect = rects['display']
            
            # Рамка
            is_current = skin_id == save_data.data['current_skin']
            border_color = GOLD if is_current else WHITE
            border_width = 4 if is_current else 2
            
            pygame.draw.rect(screen, border_color, display_rect, border_width, border_radius=10)
            pygame.draw.rect(screen, (*SOFT_PURPLE, 100), display_rect, border_radius=10)
            
            # Превью корабля
            ship_size = int(50 * scale)
            ship_surface = pygame.Surface((ship_size, ship_size), pygame.SRCALPHA)
            pygame.draw.circle(ship_surface, skin['color'], (ship_size//2, ship_size//2), ship_size//2)
            pygame.draw.circle(ship_surface, skin['inner'], (ship_size//2, ship_size//2), ship_size//3)
            pygame.draw.circle(ship_surface, WHITE, (ship_size//2, ship_size//2), ship_size//6)
            screen.blit(ship_surface, (display_rect.centerx - ship_size//2, display_rect.y + int(20 * scale)))
            
            # Название
            name_text = self.font_normal.render(skin['name'], True, WHITE)
            name_rect = name_text.get_rect(center=(display_rect.centerx, display_rect.y + int(85 * scale)))
            screen.blit(name_text, name_rect)
            
            # Способность
            ability_text = self.font_small.render(skin['ability'], True, LAVENDER)
            ability_rect = ability_text.get_rect(center=(display_rect.centerx, display_rect.y + int(115 * scale)))
            screen.blit(ability_text, ability_rect)
            
            # Описание
            desc_text = self.font_small.render(skin['description'], True, SOFT_YELLOW)
            desc_rect = desc_text.get_rect(center=(display_rect.centerx, display_rect.y + int(140 * scale)))
            screen.blit(desc_text, desc_rect)
            
            # Кнопка покупки/выбора
            button = rects['button']
            if skin_id in save_data.data['owned_skins']:
                if is_current:
                    button.text = "Selected ✓"
                    button.color = MINT
                else:
                    button.text = "Select"
                    button.color = LIGHT_BLUE
            else:
                button.text = f"Buy {skin['price']}💰"
                button.color = SOFT_PURPLE
            
            button.draw(screen)

class Asteroid(pygame.sprite.Sprite):
    """Опасные астероиды"""
    def __init__(self):
        super().__init__()
        base_size = random.randint(30, 50)
        self.size = int(base_size * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем астероид
        pygame.draw.circle(self.image, (100, 50, 50), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (150, 70, 70), (self.size//2, self.size//2), self.size//3)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(2.0, 4.0) * (HEIGHT/720)
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-3, 3)
        self.health = 2

    def update(self):
        self.rect.y += self.speed
        self.rotation += self.rotation_speed
        
        # ПРОХОЖДЕНИЕ СКВОЗЬ СТЕНЫ
        if self.rect.right < 0:
            self.rect.left = WIDTH
        elif self.rect.left > WIDTH:
            self.rect.right = 0
        
        if self.rect.top > HEIGHT:
            self.kill()

    def hit(self, damage=1):
        self.health -= damage
        return self.health <= 0

class PowerStar(pygame.sprite.Sprite):
    """Звездочки с временными способностями"""
    POWER_TYPES = {
        'speed': {'name': 'Speed Boost', 'color': (0, 255, 255), 'icon': '⚡', 'duration': 360},
        'rapid_fire': {'name': 'Rapid Fire', 'color': (255, 100, 0), 'icon': '🔥', 'duration': 480},
        'shield': {'name': 'Shield', 'color': (100, 200, 255), 'icon': '🛡️', 'duration': 300},
        'double_damage': {'name': 'Double Damage', 'color': (255, 0, 100), 'icon': '💥', 'duration': 420},
    }
    
    def __init__(self):
        super().__init__()
        self.power_type = random.choice(list(self.POWER_TYPES.keys()))
        self.power_data = self.POWER_TYPES[self.power_type]
        
        self.size = int(30 * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем звезду
        self.draw_star()
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.5, 2.5) * (HEIGHT/720)
        self.rotation = 0
        self.pulse = 0
    
    def draw_star(self):
        center = self.size // 2
        points = []
        for i in range(5):
            angle = math.radians(i * 144 - 90)
            outer_x = center + int(center * 0.9 * math.cos(angle))
            outer_y = center + int(center * 0.9 * math.sin(angle))
            points.append((outer_x, outer_y))
            
            angle = math.radians(i * 144 + 36 - 90)
            inner_x = center + int(center * 0.4 * math.cos(angle))
            inner_y = center + int(center * 0.4 * math.sin(angle))
            points.append((inner_x, inner_y))
        
        pygame.draw.polygon(self.image, self.power_data['color'], points)
        pygame.draw.polygon(self.image, WHITE, points, 2)
    
    def update(self):
        self.rect.y += self.speed
        self.rotation += 2
        self.pulse += 0.1
        
        # ПРОХОЖДЕНИЕ СКВОЗЬ СТЕНЫ
        if self.rect.right < 0:
            self.rect.left = WIDTH
        elif self.rect.left > WIDTH:
            self.rect.right = 0
        
        if self.rect.top > HEIGHT:
            self.kill()

class Game:
    def __init__(self):
        self.all_sprites = pygame.sprite.Group()
        self.crystals = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.power_stars = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        self.clouds = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        
        # Игрок с текущим скином
        current_skin = save_data.data['current_skin']
        self.player = Player(current_skin)
        self.all_sprites.add(self.player)
        
        # Создаем облака
        for _ in range(6):
            cloud = Cloud()
            self.all_sprites.add(cloud)
            self.clouds.add(cloud)
        
        self.score = 0
        self.coins_earned = 0
        self.crystal_spawn_rate = 90
        self.asteroid_spawn_rate = 120
        self.power_star_spawn_rate = 600  # Раз в 10 секунд
        self.font_large = pygame.font.Font(None, int(72 * min(WIDTH/1280, HEIGHT/720)))
        self.font_small = pygame.font.Font(None, int(36 * min(WIDTH/1280, HEIGHT/720)))
        self.font_tiny = pygame.font.Font(None, int(24 * min(WIDTH/1280, HEIGHT/720)))
        self.time_played = 0
        self.game_over = False

    def spawn_crystal(self):
        crystal = Crystal()
        self.all_sprites.add(crystal)
        self.crystals.add(crystal)

    def spawn_asteroid(self):
        asteroid = Asteroid()
        self.all_sprites.add(asteroid)
        self.asteroids.add(asteroid)
    
    def spawn_power_star(self):
        power_star = PowerStar()
        self.all_sprites.add(power_star)
        self.power_stars.add(power_star)

    def create_particles(self, x, y, color):
        for _ in range(12):
            particle = Particle(x, y, color)
            self.all_sprites.add(particle)
            self.particles.add(particle)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # Сохраняем результат и возвращаемся в меню
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
                return 'menu'
            if event.key == pygame.K_SPACE and not self.game_over:
                # Стрельба
                bullets = self.player.shoot()
                for bullet in bullets:
                    self.all_sprites.add(bullet)
                    self.bullets.add(bullet)
            if event.key == pygame.K_r and self.game_over:
                # Перезапуск игры
                self.__init__()
        return None

    def update(self):
        if self.game_over:
            return
            
        self.time_played += 1
        self.all_sprites.update()
        self.player.update_powers()
        
        # Спавн кристаллов
        if self.time_played % self.crystal_spawn_rate == 0:
            self.spawn_crystal()

        # Спавн астероидов
        if self.time_played % self.asteroid_spawn_rate == 0:
            self.spawn_asteroid()
        
        # Спавн звездочек способностей
        if self.time_played % self.power_star_spawn_rate == 0:
            self.spawn_power_star()

        # Столкновения пуль с кристаллами
        hits = pygame.sprite.groupcollide(self.bullets, self.crystals, True, False)
        for bullet, hit_crystals in hits.items():
            for crystal in hit_crystals:
                if crystal.hit():
                    self.score += 15
                    self.coins_earned += 1
                    self.create_particles(crystal.rect.centerx, crystal.rect.centery, crystal.color)
                    crystal.kill()

        # Столкновения пуль с астероидами
        hits = pygame.sprite.groupcollide(self.bullets, self.asteroids, False, False)
        for bullet, hit_asteroids in hits.items():
            for asteroid in hit_asteroids:
                if not bullet.phase:
                    bullet.kill()
                if asteroid.hit(bullet.damage):
                    self.score += 25
                    self.coins_earned += 2
                    self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 100, 100))
                    asteroid.kill()

        # Столкновения игрока с астероидами
        hits = pygame.sprite.spritecollide(self.player, self.asteroids, True, pygame.sprite.collide_circle_ratio(0.8))
        for asteroid in hits:
            if self.player.take_damage(25):
                self.game_over = True
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
            self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 0, 0))

        # Сбор кристаллов игроком
        player_hits = pygame.sprite.spritecollide(self.player, self.crystals, True, pygame.sprite.collide_circle_ratio(0.7))
        for crystal in player_hits:
            self.score += 5
            self.coins_earned += 1
            self.create_particles(crystal.rect.centerx, crystal.rect.centery, crystal.color)
        
        # Сбор звездочек способностей
        power_hits = pygame.sprite.spritecollide(self.player, self.power_stars, True, pygame.sprite.collide_circle_ratio(0.7))
        for star in power_hits:
            self.player.add_power(star.power_type, star.power_data['duration'])
            self.create_particles(star.rect.centerx, star.rect.centery, star.power_data['color'])

    def draw(self):
        draw_gradient_background()
        draw_stars(self.time_played)
        
        # Эффект свечения для активных способностей
        if self.player.active_powers:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            
            if 'shield' in self.player.active_powers:
                pulse = (math.sin(self.time_played * 0.1) + 1) / 2
                alpha = int(20 + pulse * 30)
                overlay.fill((100, 200, 255, alpha))
            elif 'rapid_fire' in self.player.active_powers:
                pulse = (math.sin(self.time_played * 0.15) + 1) / 2
                alpha = int(15 + pulse * 25)
                overlay.fill((255, 100, 0, alpha))
            elif 'double_damage' in self.player.active_powers:
                pulse = (math.sin(self.time_played * 0.12) + 1) / 2
                alpha = int(15 + pulse * 25)
                overlay.fill((255, 0, 100, alpha))
            elif 'speed' in self.player.active_powers:
                pulse = (math.sin(self.time_played * 0.2) + 1) / 2
                alpha = int(10 + pulse * 20)
                overlay.fill((0, 255, 255, alpha))
            
            screen.blit(overlay, (0, 0))
        
        self.all_sprites.draw(screen)
        
        scale = min(WIDTH/1280, HEIGHT/720)
        
        # Интерфейс
        minutes = self.time_played // (60 * FPS)
        seconds = (self.time_played // FPS) % 60
        
        score_text = self.font_large.render(f"✨ {self.score}", True, SOFT_YELLOW)
        screen.blit(score_text, (int(40 * scale), int(40 * scale)))
        
        coins_text = self.font_small.render(f"💰 +{self.coins_earned}", True, GOLD)
        screen.blit(coins_text, (int(40 * scale), int(120 * scale)))
        
        # Полоса здоровья
        health_bar_width = int(200 * scale)
        health_bar_height = int(20 * scale)
        health_x = int(40 * scale)
        health_y = int(180 * scale)
        
        health_ratio = self.player.health / self.player.max_health
        health_color = GREEN if health_ratio > 0.5 else (SOFT_YELLOW if health_ratio > 0.25 else RED)
        
        pygame.draw.rect(screen, (50, 50, 50), (health_x, health_y, health_bar_width, health_bar_height), border_radius=10)
        pygame.draw.rect(screen, health_color, (health_x, health_y, int(health_bar_width * health_ratio), health_bar_height), border_radius=10)
        pygame.draw.rect(screen, WHITE, (health_x, health_y, health_bar_width, health_bar_height), 2, border_radius=10)
        
        health_text = self.font_small.render(f"HP: {int(self.player.health)}/{self.player.max_health}", True, WHITE)
        screen.blit(health_text, (health_x + health_bar_width + 10, health_y - 5))
        
        # Активные способности - БОЛЕЕ ЗАМЕТНО
        power_y = int(230 * scale)
        for power_type, time_left in self.player.active_powers.items():
            power_data = PowerStar.POWER_TYPES[power_type]
            seconds_left = time_left // FPS
            
            # Фон для способности
            power_bg = pygame.Surface((int(250 * scale), int(30 * scale)), pygame.SRCALPHA)
            power_bg.fill((*power_data['color'], 80))
            screen.blit(power_bg, (int(35 * scale), power_y - int(5 * scale)))
            
            # Прогресс бар
            progress_width = int(200 * scale)
            progress = time_left / power_data['duration']
            pygame.draw.rect(screen, (50, 50, 50), (int(40 * scale), power_y, progress_width, int(20 * scale)), border_radius=5)
            pygame.draw.rect(screen, power_data['color'], (int(40 * scale), power_y, int(progress_width * progress), int(20 * scale)), border_radius=5)
            
            power_text = self.font_tiny.render(f"{power_data['icon']} {power_data['name']}: {seconds_left}s", 
                                               True, WHITE)
            screen.blit(power_text, (int(45 * scale), power_y + int(2 * scale)))
            power_y += int(35 * scale)
        
        time_text = self.font_small.render(f"Time: {minutes:02d}:{seconds:02d}", True, LAVENDER)
        time_rect = time_text.get_rect()
        screen.blit(time_text, (WIDTH - time_rect.width - int(40 * scale), int(40 * scale)))
        
        skin_name = SKINS[self.player.skin_id]['name']
        skin_text = self.font_small.render(f"Skin: {skin_name}", True, MINT)
        skin_rect = skin_text.get_rect()
        screen.blit(skin_text, (WIDTH - skin_rect.width - int(40 * scale), int(90 * scale)))
        
        if not self.game_over:
            hint = self.font_small.render("SPACE - shoot  •  ESC - exit", True, WHITE)
            hint_rect = hint.get_rect(center=(WIDTH // 2, HEIGHT - int(60 * scale)))
            screen.blit(hint, hint_rect)
        else:
            # Экран проигрыша
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            game_over_text = self.font_large.render("GAME OVER", True, RED)
            game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 100))
            screen.blit(game_over_text, game_over_rect)
            
            final_score = self.font_small.render(f"Final Score: {self.score}", True, SOFT_YELLOW)
            final_rect = final_score.get_rect(center=(WIDTH//2, HEIGHT//2 - 30))
            screen.blit(final_score, final_rect)
            
            coins_earned = self.font_small.render(f"Coins Earned: {self.coins_earned} 💰", True, GOLD)
            coins_rect = coins_earned.get_rect(center=(WIDTH//2, HEIGHT//2 + 20))
            screen.blit(coins_earned, coins_rect)
            
            restart_text = self.font_small.render("Press R to restart  •  ESC for menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80))
            screen.blit(restart_text, restart_rect)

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
            
            # Обработка изменения размера окна
            if event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(200)]
                # Пересоздаем меню/магазин при изменении размера
                if state == 'menu':
                    menu = MainMenu()
                elif state == 'shop':
                    shop = Shop()
            
            # Обработка событий в зависимости от состояния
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
        
        # Обновление
        if state == 'menu':
            menu.update()
        elif state == 'shop':
            shop.update()
        elif state == 'game':
            game.update()
        
        # Отрисовка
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
