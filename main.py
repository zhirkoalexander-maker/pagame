try:
    import pygame
except ImportError:
    print("Модуль pygame не установлен!")
    print("Установите его командой: pip install pygame")
    import sys
    sys.exit(1)

import asyncio
import random
import sys
import math
import json
import os

# Определяем работаем ли в браузере
try:
    from platform import window
    IS_WEB = True
except ImportError:
    IS_WEB = False

# Инициализация Pygame
pygame.init()

# Константы - релаксирующие пастельные цвета
WIDTH, HEIGHT = 1280, 720  # Стандартное разрешение по умолчанию

# FPS ниже для веба чтобы не зависало
if IS_WEB:
    FPS = 50
else:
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

CRYSTAL_TYPES = {
    'pink': {
        'name': 'Pink Crystal',
        'color': SOFT_PINK,
        'pickup': {'score': 6, 'coins': 1, 'heal': 0},
        'shot': {'score': 15, 'coins': 1, 'heal': 0, 'combo_bonus': 0},
        'help_lines': ['Bright pink glow', 'Balanced score + 1 coin'],
    },
    'yellow': {
        'name': 'Yellow Crystal',
        'color': SOFT_YELLOW,
        'pickup': {'score': 5, 'coins': 2, 'heal': 0},
        'shot': {'score': 13, 'coins': 3, 'heal': 0, 'combo_bonus': 0},
        'help_lines': ['Warm gold glow', 'Best for coins'],
    },
    'blue': {
        'name': 'Blue Crystal',
        'color': LIGHT_BLUE,
        'pickup': {'score': 10, 'coins': 1, 'heal': 0},
        'shot': {'score': 20, 'coins': 1, 'heal': 0, 'combo_bonus': 0},
        'help_lines': ['Cool blue glow', 'Best for score'],
    },
    'mint': {
        'name': 'Mint Crystal',
        'color': MINT,
        'pickup': {'score': 4, 'coins': 1, 'heal': 8},
        'shot': {'score': 10, 'coins': 1, 'heal': 0, 'combo_bonus': 0},
        'help_lines': ['Soft green glow', 'Small heal with light score'],
    },
    'peach': {
        'name': 'Peach Crystal',
        'color': PEACH,
        'pickup': {'score': 6, 'coins': 1, 'heal': 0},
        'shot': {'score': 14, 'coins': 1, 'heal': 0, 'combo_bonus': 4},
        'help_lines': ['Peach-orange glow', 'Best for combo play'],
    },
    'lavender': {
        'name': 'Lavender Crystal',
        'color': LAVENDER,
        'pickup': {'score': 7, 'coins': 1, 'heal': 4},
        'shot': {'score': 17, 'coins': 2, 'heal': 0, 'combo_bonus': 1},
        'help_lines': ['Pale violet glow', 'Small mixed bonus'],
    },
}

HELP_POWERUP_COPY = {
    'shield': 'Shield - Ignore damage for a short burst',
    'rapid_fire': 'Rapid Fire - Fire much faster',
    'double_damage': 'Double Damage - Your shots deal x2 damage',
    'speed': 'Speed Boost - Move faster',
    'magnet': 'Magnet - Pull in crystals and coins',
    'time_slow': 'Time Slow - Slow enemies and enemy bullets',
    'multi_shot': 'Multi Shot - Add side bullets',
}

HELP_SECTION_COLORS = {
    'CONTROLS': LIGHT_BLUE,
    'COLLECT': SOFT_YELLOW,
    'THREATS': SOFT_PINK,
    'POWER-UPS': MINT,
    'CRYSTAL GUIDE': LAVENDER,
    'SHIPS': PEACH,
}


def build_help_sections():
    crystal_lines = []
    for crystal_data in CRYSTAL_TYPES.values():
        look_line, reward_line = crystal_data['help_lines']
        crystal_lines.append(f"{crystal_data['name']} - {look_line}; {reward_line}")

    return [
        ('CONTROLS', [
            'A D or arrow keys to drift',
            'Hold SPACE to keep firing',
            'P pauses the run',
            'ESC backs out',
        ]),
        ('COLLECT', [
            'Crystal color decides the reward',
            'Coins fund new ships',
            'Health packs patch mistakes',
            'Mega bombs clear the screen',
        ]),
        ('THREATS', [
            'Asteroids are the baseline hazard',
            'Meteors hit harder and move faster',
            'UFOs shoot back and drop coins',
            'Barrels punish clustered enemies',
        ]),
        ('POWER-UPS', list(HELP_POWERUP_COPY.values())),
        ('CRYSTAL GUIDE', crystal_lines),
        ('SHIPS', [
            'Basic - steady and forgiving',
            'Rapid / Power - faster fire or triple shot',
            'Tank - slow, but much tougher',
            'Sniper / Ghost - precise or piercing play',
            'Burst / Laser / Plasma / Ninja - specialist weapons',
        ]),
    ]


def apply_reward_to_player(player, reward_data):
    heal_amount = reward_data.get('heal', 0)
    if heal_amount > 0:
        player.health = min(player.max_health, player.health + heal_amount)


def render_ship_surface(size, skin, active_powers=None, include_glow=False):
    active_powers = active_powers or {}
    glow_padding = 10 if include_glow else 0
    surface_size = size + glow_padding * 2
    surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)
    center = surface_size // 2
    radius = size // 2

    if include_glow:
        for i in range(3):
            glow_alpha = 30 - i * 10
            glow_radius = radius + 10 - i * 3
            glow_color = (*skin['color'][:3], glow_alpha)
            pygame.draw.circle(surface, glow_color, (center, center), glow_radius)

    if 'shield' in active_powers:
        for i in range(4):
            shield_alpha = 80 - i * 20
            shield_color = (100, 200, 255, shield_alpha)
            pygame.draw.circle(surface, shield_color, (center, center), radius + 8 - i * 2, 2)

    pygame.draw.circle(surface, skin['color'], (center, center), radius)
    pygame.draw.circle(surface, (255, 255, 255, 60), (center, center), radius, max(1, size // 18))

    inner_radius = max(2, size // 3)
    for i in range(inner_radius, 0, -2):
        ratio = i / inner_radius
        r = int(skin['inner'][0] + (255 - skin['inner'][0]) * (1 - ratio))
        g = int(skin['inner'][1] + (255 - skin['inner'][1]) * (1 - ratio))
        b = int(skin['inner'][2] + (255 - skin['inner'][2]) * (1 - ratio))
        pygame.draw.circle(surface, (r, g, b), (center, center), i)

    panel_color = tuple(max(0, component - 35) for component in skin['color'][:3])
    panel_width = max(4, size // 6)
    panel_height = max(10, size // 3)
    left_panel = pygame.Rect(center - radius + max(3, size // 8), center - panel_height // 2, panel_width, panel_height)
    right_panel = pygame.Rect(center + radius - panel_width - max(3, size // 8), center - panel_height // 2, panel_width, panel_height)
    pygame.draw.ellipse(surface, panel_color, left_panel)
    pygame.draw.ellipse(surface, panel_color, right_panel)
    pygame.draw.ellipse(surface, (255, 255, 255, 35), left_panel, 1)
    pygame.draw.ellipse(surface, (255, 255, 255, 35), right_panel, 1)

    spine_width = max(3, size // 10)
    spine_height = max(12, size // 2)
    spine_rect = pygame.Rect(center - spine_width // 2, center - spine_height // 2, spine_width, spine_height)
    pygame.draw.rect(surface, panel_color, spine_rect, border_radius=max(2, spine_width // 2))

    highlight_rect = pygame.Rect(center - radius // 2, center - radius // 2, max(8, size // 2), max(6, size // 4))
    pygame.draw.ellipse(surface, (255, 255, 255, 95), highlight_rect)

    cockpit_radius = max(3, size // 6)
    pygame.draw.circle(surface, WHITE, (center, center), cockpit_radius)
    pygame.draw.circle(surface, (255, 255, 200), (center - 2, center - 2), max(2, size // 10))

    engine_y = center + radius - max(4, size // 10)
    flame_colors = [(255, 210, 70), (255, 150, 0), (255, 100, 0)]
    flame_base_width = max(6, size // 5)
    for i, color in enumerate(flame_colors):
        flame_height = max(4, size // 5 - i * 2)
        flame_width = max(2, flame_base_width - i * 2)
        flame_rect = pygame.Rect(center - flame_width // 2, engine_y, flame_width, flame_height)
        pygame.draw.ellipse(surface, color, flame_rect)

    if 'speed' in active_powers:
        for i in range(5):
            offset = (i + 1) * 3
            alpha = 60 - i * 12
            pygame.draw.circle(surface, (0, 255, 255, alpha), (center, center), radius + offset, 2)

    return surface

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
        'health': 80  # ИЗМЕНЕНО: было 100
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
        'health': 60  # ИЗМЕНЕНО: было 80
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
        'health': 70  # ИЗМЕНЕНО: было 90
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
        'health': 80  # ИЗМЕНЕНО: было 100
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
        'health': 120  # ИЗМЕНЕНО: было 150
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
        'health': 50  # ИЗМЕНЕНО: было 70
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
        'health': 65  # ИЗМЕНЕНО: было 85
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
        'health': 60
    },
    'laser': {
        'name': 'Laser',
        'color': (0, 255, 100),
        'inner': (150, 255, 150),
        'price': 500,
        'ability': 'Laser beam',
        'fire_rate': 3,
        'bullet_speed': 20,
        'bullet_color': (0, 255, 100),
        'laser': True,
        'description': 'Piercing laser',
        'health': 55
    },
    'plasma': {
        'name': 'Plasma',
        'color': (255, 0, 255),
        'inner': (255, 150, 255),
        'price': 600,
        'ability': 'Plasma orbs',
        'fire_rate': 20,
        'bullet_speed': 6,
        'bullet_color': (255, 100, 255),
        'plasma': True,
        'description': 'Exploding shots',
        'health': 70
    },
    'ninja': {
        'name': 'Ninja',
        'color': (30, 30, 30),
        'inner': (80, 80, 80),
        'price': 550,
        'ability': 'Shuriken',
        'fire_rate': 10,
        'bullet_speed': 12,
        'bullet_color': (100, 100, 100),
        'shuriken': True,
        'description': 'Bouncing stars',
        'health': 65
    }
}

# Класс для сохранения данных
class SaveData:
    def __init__(self):
        self.data = self.load()

    def load(self):
        default_data = {
            'coins': 0,
            'owned_skins': ['default'],
            'current_skin': 'default',
            'high_score': 0,
            'perf_mode': False,
            'math_correct': 0,
            'english_learned': 0,
            'education_level': 1,
            'total_kills': 0,
            'total_crystals': 0,
            'max_wave': 1,
            'max_combo': 0,
            'games_played': 0,
            'achievements': [],
            'player_level': 1,
            'player_xp': 0
        }
        
        if IS_WEB:
            # В браузере используем localStorage
            try:
                from platform import window
                saved = window.localStorage.getItem("space_crystals_save")
                if saved:
                    loaded_data = json.loads(saved)
                    for key, value in default_data.items():
                        if key not in loaded_data:
                            loaded_data[key] = value
                    return loaded_data
            except:
                pass
        else:
            # Локально используем файл
            filepath = os.path.join(os.path.dirname(__file__), 'save.json')
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        loaded_data = json.load(f)
                        for key, value in default_data.items():
                            if key not in loaded_data:
                                loaded_data[key] = value
                        return loaded_data
                except:
                    pass
        
        return default_data

    def save(self):
        if IS_WEB:
            # В браузере сохраняем в localStorage
            try:
                from platform import window
                window.localStorage.setItem("space_crystals_save", json.dumps(self.data))
            except:
                pass
        else:
            # Локально сохраняем в файл
            filepath = os.path.join(os.path.dirname(__file__), 'save.json')
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(self.data, f, indent=2)
            except:
                pass

save_data = SaveData()

# Уменьшаем нагрузку для веба
if IS_WEB:
    STAR_COUNT = 40
    PARTICLE_LIMIT_WEB = 50
    SPRITE_LIMIT_WEB = 200
else:
    STAR_COUNT = 120
    PARTICLE_LIMIT_WEB = 400
    SPRITE_LIMIT_WEB = 1500

# Глобальные для оптимизаций/кэша
GRADIENT_SURFACE = None
FPS_FONT = pygame.font.Font(None, 24)

# Create screen
def create_screen():
    global WIDTH, HEIGHT, screen, stars, GRADIENT_SURFACE, STAR_COUNT, FPS_FONT

    # keep current WIDTH/HEIGHT (may be resized later)
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Space Crystals ✨")

    # star count reduced for performance; regenerate here
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(STAR_COUNT)]

    # create cached gradient surface
    GRADIENT_SURFACE = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(DEEP_BLUE[0] + (SOFT_PURPLE[0] - DEEP_BLUE[0]) * ratio)
        g = int(DEEP_BLUE[1] + (SOFT_PURPLE[1] - DEEP_BLUE[1]) * ratio)
        b = int(DEEP_BLUE[2] + (SOFT_PURPLE[2] - DEEP_BLUE[2]) * ratio)
        pygame.draw.line(GRADIENT_SURFACE, (r, g, b), (0, y), (WIDTH, y))

    FPS_FONT = pygame.font.Font(None, 24)
    return screen

screen = create_screen()
clock = pygame.time.Clock()

# Статичные звезды для фона
stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(120)]

class Player(pygame.sprite.Sprite):
    def __init__(self, skin_id='default'):
        super().__init__()
        self.skin_id = skin_id
        self.skin = SKINS[skin_id]
        self.size = int(45 * min(WIDTH/1280, HEIGHT/720))
        
        # ВАЖНО: Инициализируем active_powers ДО create_image()
        self.active_powers = {}
        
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
        self.image = render_ship_surface(self.size, self.skin, self.active_powers, include_glow=True)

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
        # Лазерный луч
        elif self.skin.get('laser'):
            bullet = LaserBullet(self.rect.centerx, self.rect.top, self.skin, self.active_powers)
            bullets.append(bullet)
        # Плазменные шары
        elif self.skin.get('plasma'):
            bullet = PlasmaBullet(self.rect.centerx, self.rect.top, self.skin, self.active_powers)
            bullets.append(bullet)
        # Сюрикены (отскакивают)
        elif self.skin.get('shuriken'):
            bullet = ShurikenBullet(self.rect.centerx, self.rect.top, self.skin, self.active_powers)
            bullets.append(bullet)
        else:
            bullet = Bullet(self.rect.centerx, self.rect.top, self.skin, 0, self.active_powers)
            bullets.append(bullet)
        
        # Multi Shot powerup - добавляет боковые пули
        if 'multi_shot' in self.active_powers:
            for angle in [-25, 25]:
                extra_bullet = Bullet(self.rect.centerx, self.rect.top, self.skin, angle, self.active_powers)
                bullets.append(extra_bullet)
        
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

class LaserBullet(pygame.sprite.Sprite):
    """Лазерный луч - длинный и пробивающий"""
    def __init__(self, x, y, skin, active_powers=None):
        super().__init__()
        self.active_powers = active_powers or {}
        
        width = 4
        height = 80  # Длинный лазер
        
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.skin = skin
        self.damage = 2  # Больше урона
        self.color = skin['bullet_color']
        
        # Рисуем лазер с градиентом
        for i in range(height):
            alpha = 255 - int(i * 1.5)
            if alpha < 100:
                alpha = 100
            color = (*self.color[:3], alpha) if len(self.color) == 3 else self.color
            pygame.draw.line(self.image, color, (0, i), (width, i))
        
        # Яркий центр
        pygame.draw.line(self.image, WHITE, (width//2, 0), (width//2, height), 2)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        self.speed = skin['bullet_speed']
        self.phase = True  # Пробивает врагов
        self.vel_x = 0
        self.vel_y = -self.speed

    def update(self):
        self.rect.y += self.vel_y
        if self.rect.bottom < 0:
            self.kill()

class PlasmaBullet(pygame.sprite.Sprite):
    """Плазменный шар - медленный но мощный, взрывается"""
    def __init__(self, x, y, skin, active_powers=None):
        super().__init__()
        self.active_powers = active_powers or {}
        
        self.size = 20
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.skin = skin
        self.damage = 3  # Большой урон
        self.color = skin['bullet_color']
        
        # Рисуем плазменный шар
        pygame.draw.circle(self.image, (255, 0, 255), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (255, 150, 255), (self.size//2, self.size//2), self.size//3)
        pygame.draw.circle(self.image, WHITE, (self.size//2, self.size//2), self.size//6)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        self.speed = skin['bullet_speed']
        self.phase = False
        self.vel_x = 0
        self.vel_y = -self.speed
        self.pulse = 0
        self.explodes = True  # Взрывается при попадании

    def update(self):
        self.rect.y += self.vel_y
        self.pulse += 0.2
        
        # Пульсация
        scale = 1 + math.sin(self.pulse) * 0.1
        
        if self.rect.bottom < 0:
            self.kill()

class ShurikenBullet(pygame.sprite.Sprite):
    """Сюрикен - отскакивает от стен и вращается"""
    def __init__(self, x, y, skin, active_powers=None):
        super().__init__()
        self.active_powers = active_powers or {}
        
        self.size = 24
        self.skin = skin
        self.damage = 2
        self.color = skin.get('bullet_color', (100, 100, 100))
        
        # Создаём базовое изображение
        self.base_image = self._create_shuriken()
        self.image = self.base_image.copy()
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        
        self.speed = skin.get('bullet_speed', 12)
        self.phase = False
        self.vel_x = random.choice([-4, 4])
        self.vel_y = -self.speed
        self.bounces = 5
        self.rotation = 0
    
    def _create_shuriken(self):
        """ Создаём красивый сюрикен """
        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        center = self.size // 2
        
        # 4 лезвия сюрикена
        points = []
        for i in range(8):
            angle = math.radians(i * 45 - 22.5)
            if i % 2 == 0:
                r = center - 1  # Острые концы
            else:
                r = center // 2.5  # Внутренние точки
            px = center + int(r * math.cos(angle))
            py = center + int(r * math.sin(angle))
            points.append((px, py))
        
        # Тёмный металл
        pygame.draw.polygon(surf, (60, 60, 70), points)
        # Блики на лезвиях
        pygame.draw.polygon(surf, (120, 120, 130), points, 2)
        
        # Центр
        pygame.draw.circle(surf, (40, 40, 50), (center, center), 5)
        pygame.draw.circle(surf, (80, 80, 90), (center, center), 3)
        pygame.draw.circle(surf, (150, 150, 160), (center, center), 1)
        
        return surf

    def update(self):
        self.rect.y += self.vel_y
        self.rect.x += self.vel_x
        self.rotation += 20
        
        # Вращаем изображение
        self.image = pygame.transform.rotate(self.base_image, self.rotation)
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center
        
        # Отскок от стен
        if self.rect.left <= 0 and self.bounces > 0:
            self.vel_x = abs(self.vel_x)
            self.bounces -= 1
            self.rect.left = 1
        elif self.rect.right >= WIDTH and self.bounces > 0:
            self.vel_x = -abs(self.vel_x)
            self.bounces -= 1
            self.rect.right = WIDTH - 1
        
        if self.rect.bottom < -50:
            self.kill()

class Crystal(pygame.sprite.Sprite):
    """Красивые светящиеся кристаллы"""
    def __init__(self, crystal_type_id=None):
        super().__init__()
        if crystal_type_id is None:
            crystal_type_id = random.choice(list(CRYSTAL_TYPES.keys()))
        self.crystal_type_id = crystal_type_id
        self.crystal_data = CRYSTAL_TYPES[crystal_type_id]
        base_size = random.randint(20, 35)
        self.size = int(base_size * min(WIDTH/1280, HEIGHT/720))
        self.glow_size = self.size + 20
        self.image = pygame.Surface((self.glow_size, self.glow_size), pygame.SRCALPHA)
        self.color = self.crystal_data['color']
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-3, 3)
        self.pulse = random.uniform(0, math.pi * 2)
        
        self._draw()
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.glow_size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.5, 2.8) * (HEIGHT/720)
        self.float_offset = random.uniform(0, math.pi * 2)
        self.health = 1
    
    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        center = self.glow_size // 2
        
        # Пульсация
        pulse_scale = 1 + math.sin(self.pulse) * 0.1
        
        # Свечение
        for i in range(4):
            glow_alpha = 40 - i * 10
            glow_radius = int((self.size//2 + 10 - i * 3) * pulse_scale)
            if glow_alpha > 0 and glow_radius > 0:
                pygame.draw.circle(self.image, (*self.color[:3], glow_alpha), (center, center), glow_radius)
        
        # Рисуем кристалл
        half = int(self.size // 2 * pulse_scale)
        points = [
            (center, center - half),
            (center + half//2, center - half//2),
            (center + half, center),
            (center + half//2, center + half//2),
            (center, center + half),
            (center - half//2, center + half//2),
            (center - half, center),
            (center - half//2, center - half//2)
        ]
        
        # Вращаем точки
        rotated_points = []
        rad = math.radians(self.rotation)
        for px, py in points:
            dx, dy = px - center, py - center
            rx = dx * math.cos(rad) - dy * math.sin(rad)
            ry = dx * math.sin(rad) + dy * math.cos(rad)
            rotated_points.append((center + rx, center + ry))
        
        pygame.draw.polygon(self.image, self.color, rotated_points)
        pygame.draw.polygon(self.image, WHITE, rotated_points, 2)
        
        # Блик в центре
        inner_size = int(half * 0.4)
        inner_points = [
            (center, center - inner_size),
            (center + inner_size//2, center),
            (center, center + inner_size),
            (center - inner_size//2, center)
        ]
        pygame.draw.polygon(self.image, WHITE, inner_points)

    def update(self):
        self.rect.y += self.speed
        self.float_offset += 0.02
        self.rect.x += math.sin(self.float_offset) * 0.5
        self.rotation += self.rotation_speed
        self.pulse += 0.08
        
        self._draw()
        
        if self.rect.top > HEIGHT:
            self.kill()

    def hit(self):
        self.health -= 1
        return self.health <= 0

class Particle(pygame.sprite.Sprite):
    """Красивые частицы со свечением"""
    def __init__(self, x, y, color):
        super().__init__()
        self.base_size = random.randint(4, 10)
        self.size = self.base_size
        self.color = color
        self.glow_size = self.size * 3
        
        self.image = pygame.Surface((self.glow_size, self.glow_size), pygame.SRCALPHA)
        self._draw()
        
        self.rect = self.image.get_rect(center=(x, y))
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 5)
        self.vel_x = math.cos(angle) * speed
        self.vel_y = math.sin(angle) * speed
        self.lifetime = 50
        self.max_lifetime = 50
    
    def _draw(self):
        self.image.fill((0, 0, 0, 0))
        center = self.glow_size // 2
        
        # Свечение
        alpha_ratio = self.lifetime / self.max_lifetime
        for i in range(3):
            glow_alpha = int(40 * alpha_ratio * (1 - i/3))
            glow_r = self.size + (3-i) * 3
            if glow_alpha > 0 and glow_r > 0:
                pygame.draw.circle(self.image, (*self.color[:3], glow_alpha), (center, center), glow_r)
        
        # Ядро
        core_alpha = int(255 * alpha_ratio)
        if core_alpha > 0:
            pygame.draw.circle(self.image, (*self.color[:3], core_alpha), (center, center), max(1, int(self.size)))

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.vel_y += 0.15
        self.vel_x *= 0.98
        self.lifetime -= 1
        self.size = self.base_size * (self.lifetime / self.max_lifetime)
        
        if self.lifetime <= 0 or self.size < 1:
            self.kill()
        else:
            self._draw()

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
        is_hovered = self.rect.collidepoint(mouse_pos)
        
        # Основной прямоугольник
        color = self.hover_color if is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)
        
        # Текст
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

def draw_gradient_background():
    # blit cached gradient (created on screen creation / resize)
    if 'GRADIENT_SURFACE' in globals() and GRADIENT_SURFACE:
        screen.blit(GRADIENT_SURFACE, (0, 0))
    else:
        # fallback
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(DEEP_BLUE[0] + (SOFT_PURPLE[0] - DEEP_BLUE[0]) * ratio)
            g = int(DEEP_BLUE[1] + (SOFT_PURPLE[1] - DEEP_BLUE[1]) * ratio)
            b = int(DEEP_BLUE[2] + (SOFT_PURPLE[2] - DEEP_BLUE[2]) * ratio)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

def draw_stars(time_offset=0):
    for x, y, size in stars:
        pygame.draw.circle(screen, WHITE, (int(x), int(y)), max(1, int(size)))

class MainMenu:
    def __init__(self):
        scale = min(WIDTH/1280, HEIGHT/720)
        self.font_title = pygame.font.Font(None, int(96 * scale))
        self.font_normal = pygame.font.Font(None, int(48 * scale))
        self.font_small = pygame.font.Font(None, int(32 * scale))
        
        btn_width = int(280 * scale)
        btn_height = int(60 * scale)
        spacing = int(75 * scale)
        start_y = HEIGHT//2 - int(100 * scale)
        
        self.play_btn = Button(WIDTH//2 - btn_width//2, start_y, btn_width, btn_height, "🎮 Play", SOFT_PURPLE, SOFT_PINK)
        self.shop_btn = Button(WIDTH//2 - btn_width//2, start_y + spacing, btn_width, btn_height, "🛒 Shop", LIGHT_BLUE, MINT)
        self.stats_btn = Button(WIDTH//2 - btn_width//2, start_y + spacing * 2, btn_width, btn_height, "📊 Stats", MINT, LAVENDER)
        self.help_btn = Button(WIDTH//2 - btn_width//2, start_y + spacing * 3, btn_width, btn_height, "❓ How to Play", SOFT_YELLOW, GOLD)
        # Кнопка Quit только для десктопа - в браузере не нужна
        if not IS_WEB:
            self.quit_btn = Button(WIDTH//2 - btn_width//2, start_y + spacing * 4, btn_width, btn_height, "🚪 Quit", PEACH, SOFT_PINK)
        else:
            self.quit_btn = None
        
        self.time = 0
        self.show_stats = False
        self.show_help = False
        
        # Прокрутка для статистики
        self.stats_scroll = 0
        self.stats_max_scroll = 0
        self.help_scroll = 0
        self.help_max_scroll = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.show_stats or self.show_help:
                # Проверяем клик на кнопку закрытия
                scale = min(WIDTH/1280, HEIGHT/720)
                close_btn_rect = pygame.Rect(WIDTH - int(80 * scale), int(20 * scale), int(60 * scale), int(40 * scale))
                if close_btn_rect.collidepoint(event.pos):
                    self.show_stats = False
                    self.show_help = False
                return None
            if self.play_btn.is_clicked(event.pos):
                return 'game'
            if self.shop_btn.is_clicked(event.pos):
                return 'shop'
            if self.stats_btn.is_clicked(event.pos):
                self.show_stats = True
                self.stats_scroll = 0
            if self.help_btn.is_clicked(event.pos):
                self.show_help = True
                self.help_scroll = 0
            if self.quit_btn and self.quit_btn.is_clicked(event.pos):
                return 'quit'
        
        # Прокрутка колесиком мыши в статистике
        if event.type == pygame.MOUSEWHEEL and (self.show_stats or self.show_help):
            if self.show_stats:
                self.stats_scroll -= event.y * 30
                self.stats_scroll = max(0, min(self.stats_max_scroll, self.stats_scroll))
            elif self.show_help:
                self.help_scroll -= event.y * 30
                self.help_scroll = max(0, min(self.help_max_scroll, self.help_scroll))
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.show_stats:
                    self.show_stats = False
                elif self.show_help:
                    self.show_help = False
            elif self.show_stats:
                if event.key == pygame.K_UP:
                    self.stats_scroll = max(0, self.stats_scroll - 30)
                elif event.key == pygame.K_DOWN:
                    self.stats_scroll = min(self.stats_max_scroll, self.stats_scroll + 30)
            elif self.show_help:
                if event.key == pygame.K_UP:
                    self.help_scroll = max(0, self.help_scroll - 30)
                elif event.key == pygame.K_DOWN:
                    self.help_scroll = min(self.help_max_scroll, self.help_scroll + 30)
        return None

    def update(self):
        self.time += 1

    def draw(self):
        draw_gradient_background()
        draw_stars(self.time)
        
        scale = min(WIDTH/1280, HEIGHT/720)
        
        # Простой заголовок
        title = self.font_title.render("✨ Space Crystals ✨", True, SOFT_YELLOW)
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - int(280 * scale)))
        screen.blit(title, title_rect)
        
        coins_text = self.font_normal.render(f"💰 {save_data.data['coins']}", True, GOLD)
        screen.blit(coins_text, (int(40 * scale), int(40 * scale)))
        
        high_score_text = f"🏆 High Score: {save_data.data['high_score']}"
        high_score = self.font_normal.render(high_score_text, True, LAVENDER)
        high_score_rect = high_score.get_rect()
        screen.blit(high_score, (WIDTH - high_score_rect.width - int(40 * scale), int(40 * scale)))
        
        # Уровень игрока
        level = save_data.data.get('player_level', 1)
        xp = save_data.data.get('player_xp', 0)
        xp_needed = level * 100
        
        level_text = self.font_small.render(f"⭐ Level {level}", True, MINT)
        level_rect = level_text.get_rect()
        screen.blit(level_text, (WIDTH - level_rect.width - int(40 * scale), int(90 * scale)))
        
        # XP бар
        xp_bar_width = int(150 * scale)
        xp_bar_height = int(12 * scale)
        xp_bar_x = WIDTH - xp_bar_width - int(40 * scale)
        xp_bar_y = int(120 * scale)
        
        pygame.draw.rect(screen, (40, 40, 60), (xp_bar_x, xp_bar_y, xp_bar_width, xp_bar_height), border_radius=6)
        xp_fill = int(xp_bar_width * (xp / xp_needed))
        if xp_fill > 0:
            pygame.draw.rect(screen, MINT, (xp_bar_x, xp_bar_y, xp_fill, xp_bar_height), border_radius=6)
        pygame.draw.rect(screen, WHITE, (xp_bar_x, xp_bar_y, xp_bar_width, xp_bar_height), 1, border_radius=6)
        
        xp_text = self.font_small.render(f"{xp}/{xp_needed} XP", True, WHITE)
        xp_text_rect = xp_text.get_rect(center=(xp_bar_x + xp_bar_width//2, xp_bar_y + xp_bar_height//2))
        
        self.play_btn.draw(screen)
        self.shop_btn.draw(screen)
        self.stats_btn.draw(screen)
        self.help_btn.draw(screen)
        if self.quit_btn:
            self.quit_btn.draw(screen)
        
        # Показываем статистику
        if self.show_stats:
            self.draw_stats_overlay()
        
        # Показываем инструкцию
        if self.show_help:
            self.draw_help_overlay()
    
    def draw_stats_overlay(self):
        scale = min(WIDTH/1280, HEIGHT/720)
        
        # Затемнение
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        screen.blit(overlay, (0, 0))
        
        # Заголовок (фиксированный)
        header_height = int(80 * scale)
        header_bg = pygame.Surface((WIDTH, header_height), pygame.SRCALPHA)
        header_bg.fill((20, 20, 40, 250))
        screen.blit(header_bg, (0, 0))
        
        title = self.font_title.render("📊 Statistics & Achievements", True, SOFT_YELLOW)
        title_rect = title.get_rect(center=(WIDTH//2, int(45 * scale)))
        screen.blit(title, title_rect)
        
        # Кнопка закрытия
        close_btn_rect = pygame.Rect(WIDTH - int(80 * scale), int(20 * scale), int(60 * scale), int(40 * scale))
        pygame.draw.rect(screen, SOFT_PINK, close_btn_rect, border_radius=8)
        pygame.draw.rect(screen, WHITE, close_btn_rect, 2, border_radius=8)
        close_text = self.font_small.render("✕", True, WHITE)
        close_rect = close_text.get_rect(center=close_btn_rect.center)
        screen.blit(close_text, close_rect)
        
        # Область прокрутки
        scroll_area_top = header_height
        scroll_area_height = HEIGHT - header_height - int(60 * scale)
        
        # Создаём поверхность для прокручиваемого контента
        content_height = int(900 * scale)  # Высота всего контента
        self.stats_max_scroll = max(0, content_height - scroll_area_height)
        
        # Отсечение области прокрутки
        clip_rect = pygame.Rect(0, scroll_area_top, WIDTH, scroll_area_height)
        screen.set_clip(clip_rect)
        
        # Начальная Y позиция с учётом прокрутки
        base_y = scroll_area_top + int(30 * scale) - self.stats_scroll
        
        # === СТАТИСТИКА ===
        section_title = self.font_normal.render("📈 Game Statistics", True, MINT)
        section_rect = section_title.get_rect(center=(WIDTH//2, base_y))
        screen.blit(section_title, section_rect)
        base_y += int(50 * scale)
        
        stats = [
            ("🎮 Games Played", save_data.data.get('games_played', 0)),
            ("⭐ High Score", save_data.data.get('high_score', 0)),
            ("💰 Total Coins", save_data.data.get('coins', 0)),
            ("💀 Total Kills", save_data.data.get('total_kills', 0)),
            ("💎 Crystals Collected", save_data.data.get('total_crystals', 0)),
            ("🌊 Max Wave", save_data.data.get('max_wave', 1)),
            ("🔥 Best Combo", f"{save_data.data.get('max_combo', 0)}x"),
            ("🎨 Skins Owned", f"{len(save_data.data.get('owned_skins', ['default']))}/{len(SKINS)}"),
        ]
        
        # Рисуем статистику в 2 колонки
        col_width = int(350 * scale)
        start_x = WIDTH//2 - col_width
        
        for i, (label, value) in enumerate(stats):
            col = i % 2
            row = i // 2
            x = start_x + col * col_width
            y = base_y + row * int(45 * scale)
            
            # Фон для статистики
            stat_bg = pygame.Rect(x - 10, y - 5, col_width - 20, int(38 * scale))
            pygame.draw.rect(screen, (40, 40, 60, 180), stat_bg, border_radius=8)
            
            stat_text = self.font_normal.render(f"{label}: {value}", True, WHITE)
            screen.blit(stat_text, (x, y))
        
        base_y += int(200 * scale)
        
        # === ДОСТИЖЕНИЯ ===
        achievements = save_data.data.get('achievements', [])
        ach_section = self.font_normal.render(f"🏆 Achievements ({len(achievements)}/{len(ACHIEVEMENTS)})", True, GOLD)
        ach_rect = ach_section.get_rect(center=(WIDTH//2, base_y))
        screen.blit(ach_section, ach_rect)
        base_y += int(50 * scale)
        
        # Сетка достижений
        item_width = int(280 * scale)
        item_height = int(70 * scale)
        cols = max(2, min(3, (WIDTH - 40) // item_width))
        grid_width = cols * item_width
        start_x = (WIDTH - grid_width) // 2
        
        for i, (ach_id, ach) in enumerate(ACHIEVEMENTS.items()):
            col = i % cols
            row = i // cols
            
            x = start_x + col * item_width + int(10 * scale)
            y = base_y + row * item_height
            
            is_unlocked = ach_id in achievements
            
            # Карточка достижения
            card_rect = pygame.Rect(x, y, item_width - int(20 * scale), item_height - int(10 * scale))
            
            if is_unlocked:
                pygame.draw.rect(screen, (50, 50, 30), card_rect, border_radius=10)
                pygame.draw.rect(screen, GOLD, card_rect, 2, border_radius=10)
                name_color = GOLD
                desc_color = SOFT_YELLOW
            else:
                pygame.draw.rect(screen, (30, 30, 40), card_rect, border_radius=10)
                pygame.draw.rect(screen, (60, 60, 70), card_rect, 1, border_radius=10)
                name_color = (100, 100, 100)
                desc_color = (70, 70, 70)
            
            # Иконка
            icon_text = self.font_normal.render(ach['icon'], True, name_color)
            screen.blit(icon_text, (x + int(10 * scale), y + int(12 * scale)))
            
            # Название
            name_text = self.font_small.render(ach['name'], True, name_color)
            screen.blit(name_text, (x + int(50 * scale), y + int(8 * scale)))
            
            # Описание
            desc_text = self.font_small.render(ach['desc'], True, desc_color)
            screen.blit(desc_text, (x + int(50 * scale), y + int(35 * scale)))
        
        # Снимаем отсечение
        screen.set_clip(None)
        
        # Индикатор прокрутки (справа)
        if self.stats_max_scroll > 0:
            scrollbar_height = int(scroll_area_height * 0.8)
            scrollbar_x = WIDTH - int(25 * scale)
            scrollbar_y = scroll_area_top + int(scroll_area_height * 0.1)
            
            # Фон полосы
            pygame.draw.rect(screen, (50, 50, 60), 
                           (scrollbar_x, scrollbar_y, int(10 * scale), scrollbar_height), 
                           border_radius=5)
            
            # Ползунок
            if self.stats_max_scroll > 0:
                slider_height = max(int(30 * scale), int(scrollbar_height * scroll_area_height / content_height))
                slider_pos = int((scrollbar_height - slider_height) * self.stats_scroll / self.stats_max_scroll)
                pygame.draw.rect(screen, LIGHT_BLUE, 
                               (scrollbar_x, scrollbar_y + slider_pos, int(10 * scale), slider_height), 
                               border_radius=5)
        
        # Нижняя панель с подсказками (фиксированная)
        footer_height = int(50 * scale)
        footer_bg = pygame.Surface((WIDTH, footer_height), pygame.SRCALPHA)
        footer_bg.fill((20, 20, 40, 250))
        screen.blit(footer_bg, (0, HEIGHT - footer_height))
        
        hint = self.font_small.render("🖱️ Scroll with mouse wheel • ⬆⬇ Arrow keys • ESC to close", True, LAVENDER)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - int(25 * scale)))
        screen.blit(hint, hint_rect)

    def draw_help_overlay(self):
        scale = min(WIDTH/1280, HEIGHT/720)
        
        # Затемнение
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        screen.blit(overlay, (0, 0))
        
        # Инструкции - собираем весь контент
        sections = build_help_sections()

        card_margin_x = int(48 * scale)
        card_width = WIDTH - card_margin_x * 2 - int(28 * scale)
        card_top_padding = int(18 * scale)
        card_bottom_gap = int(18 * scale)
        title_gap = int(36 * scale)
        item_gap = int(28 * scale)

        # Считаем общую высоту контента
        content_height = int(24 * scale)
        for section_title, items in sections:
            card_height = card_top_padding + title_gap + len(items) * item_gap + int(18 * scale)
            if section_title == 'CRYSTAL GUIDE':
                card_height += int(6 * scale)
            content_height += card_height + card_bottom_gap
        
        # Область просмотра
        header_height = int(80 * scale)
        footer_height = int(60 * scale)
        view_height = HEIGHT - header_height - footer_height
        
        # Максимальная прокрутка
        self.help_max_scroll = max(0, content_height - view_height + int(40 * scale))
        
        # Создаем поверхность для контента
        content_surface = pygame.Surface((WIDTH, content_height), pygame.SRCALPHA)

        # Рисуем контент на поверхности
        y = int(24 * scale)

        for section_title, items in sections:
            accent_color = HELP_SECTION_COLORS.get(section_title, LIGHT_BLUE)
            card_height = card_top_padding + title_gap + len(items) * item_gap + int(18 * scale)
            if section_title == 'CRYSTAL GUIDE':
                card_height += int(6 * scale)

            card_rect = pygame.Rect(card_margin_x, y, card_width, card_height)
            pygame.draw.rect(content_surface, (18, 22, 46, 220), card_rect, border_radius=18)
            pygame.draw.rect(content_surface, (*accent_color, 120), card_rect, 2, border_radius=18)

            accent_rect = pygame.Rect(card_rect.x + int(14 * scale), card_rect.y + int(14 * scale), int(8 * scale), card_rect.height - int(28 * scale))
            pygame.draw.rect(content_surface, accent_color, accent_rect, border_radius=6)

            section_text = self.font_normal.render(section_title, True, accent_color)
            content_surface.blit(section_text, (card_rect.x + int(34 * scale), card_rect.y + int(14 * scale)))

            line_y = card_rect.y + card_top_padding + title_gap
            for index, item in enumerate(items):
                text_x = card_rect.x + int(42 * scale)

                if section_title == 'CRYSTAL GUIDE':
                    crystal_id = list(CRYSTAL_TYPES.keys())[index]
                    crystal_color = CRYSTAL_TYPES[crystal_id]['color']
                    swatch_center = (card_rect.x + int(28 * scale), line_y + int(11 * scale))
                    swatch_radius = max(5, int(7 * scale))
                    pygame.draw.circle(content_surface, crystal_color, swatch_center, swatch_radius)
                    pygame.draw.circle(content_surface, WHITE, swatch_center, swatch_radius, 1)
                elif section_title == 'POWER-UPS':
                    badge_rect = pygame.Rect(card_rect.x + int(20 * scale), line_y - int(2 * scale), int(24 * scale), int(18 * scale))
                    pygame.draw.rect(content_surface, (*accent_color, 140), badge_rect, border_radius=8)
                    pygame.draw.rect(content_surface, WHITE, badge_rect, 1, border_radius=8)
                else:
                    dot_center = (card_rect.x + int(28 * scale), line_y + int(10 * scale))
                    pygame.draw.circle(content_surface, accent_color, dot_center, max(3, int(4 * scale)))

                item_text = self.font_small.render(item, True, WHITE)
                content_surface.blit(item_text, (text_x, line_y - int(4 * scale)))
                line_y += item_gap

            y += card_height + card_bottom_gap
        
        # Область отсечения для контента
        clip_rect = pygame.Rect(0, header_height, WIDTH, view_height)
        screen.set_clip(clip_rect)
        
        # Отрисовываем контент с учетом прокрутки
        screen.blit(content_surface, (0, header_height - self.help_scroll))
        
        # Снимаем отсечение
        screen.set_clip(None)
        
        # Заголовок (поверх контента)
        header_bg = pygame.Surface((WIDTH, header_height), pygame.SRCALPHA)
        header_bg.fill((20, 20, 40, 250))
        screen.blit(header_bg, (0, 0))
        
        title = self.font_title.render("❓ How to Play", True, SOFT_YELLOW)
        title_rect = title.get_rect(center=(WIDTH//2, int(45 * scale)))
        screen.blit(title, title_rect)
        
        # Кнопка закрытия
        close_btn_rect = pygame.Rect(WIDTH - int(80 * scale), int(20 * scale), int(60 * scale), int(40 * scale))
        pygame.draw.rect(screen, SOFT_PINK, close_btn_rect, border_radius=8)
        pygame.draw.rect(screen, WHITE, close_btn_rect, 2, border_radius=8)
        close_text = self.font_small.render("✕", True, WHITE)
        close_rect = close_text.get_rect(center=close_btn_rect.center)
        screen.blit(close_text, close_rect)
        
        # Подсказка и индикатор прокрутки внизу
        footer_bg = pygame.Surface((WIDTH, footer_height), pygame.SRCALPHA)
        footer_bg.fill((20, 20, 40, 250))
        screen.blit(footer_bg, (0, HEIGHT - footer_height))
        
        hint = self.font_small.render("Wheel to scroll • ESC or ✕ closes", True, LAVENDER)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - int(35 * scale)))
        screen.blit(hint, hint_rect)
        
        # Индикатор прокрутки
        if self.help_max_scroll > 0:
            scroll_bar_height = int(view_height * 0.8)
            scroll_bar_width = int(8 * scale)
            scroll_bar_x = WIDTH - int(30 * scale)
            scroll_bar_y = header_height + int(view_height * 0.1)
            
            # Фон полосы
            pygame.draw.rect(screen, (50, 50, 50), (scroll_bar_x, scroll_bar_y, scroll_bar_width, scroll_bar_height), border_radius=4)
            
            # Ползунок
            scroll_ratio = self.help_scroll / self.help_max_scroll if self.help_max_scroll > 0 else 0
            slider_height = max(int(30 * scale), int(scroll_bar_height * (view_height / content_height)))
            slider_y = scroll_bar_y + int((scroll_bar_height - slider_height) * scroll_ratio)
            pygame.draw.rect(screen, LIGHT_BLUE, (scroll_bar_x, slider_y, scroll_bar_width, slider_height), border_radius=4)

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
        
        # НОВОЕ: Прокрутка
        self.scroll_offset = 0
        self.scroll_speed = 30
        self.max_scroll = 0
        
        # НОВОЕ: Кнопки прокрутки
        arrow_btn_size = int(60 * scale)
        self.scroll_up_btn = Button(WIDTH - int(100 * scale), HEIGHT//2 - int(100 * scale), arrow_btn_size, arrow_btn_size, "▲", LIGHT_BLUE, MINT)
        self.scroll_down_btn = Button(WIDTH - int(100 * scale), HEIGHT//2 + int(40 * scale), arrow_btn_size, arrow_btn_size, "▼", LIGHT_BLUE, MINT)
        
        # Создаем кнопки для каждого скина
        self.skin_rects = {}
        card_width = int(240 * scale)
        card_height = int(280 * scale)
        x_spacing = int(280 * scale)
        y_spacing = int(350 * scale)
        x_start = WIDTH//2 - int(420 * scale)
        y_start = HEIGHT//2 - int(100 * scale)  # ИЗМЕНЕНО: Выше для прокрутки
        
        for i, skin_id in enumerate(SKINS.keys()):
            col = i % 3
            row = i // 3
            x = x_start + col * x_spacing
            y = y_start + row * y_spacing
            
            self.skin_rects[skin_id] = {
                'display': pygame.Rect(x, y, card_width, card_height),
                'button': Button(x + int(45 * scale), y + int(230 * scale), int(150 * scale), int(40 * scale), "", MINT, LIGHT_BLUE),
                'base_y': y  # НОВОЕ: Сохраняем базовую Y позицию
            }
        
        # НОВОЕ: Вычисляем максимальную прокрутку
        total_rows = (len(SKINS) + 2) // 3
        self.max_scroll = max(0, (total_rows * y_spacing) - HEIGHT + int(300 * scale))
        
        self.time = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_btn.is_clicked(event.pos):
                return 'menu'
            
            # НОВОЕ: Прокрутка кнопками
            if self.scroll_up_btn.is_clicked(event.pos):
                self.scroll_offset = max(0, self.scroll_offset - self.scroll_speed)
            
            if self.scroll_down_btn.is_clicked(event.pos):
                self.scroll_offset = min(self.max_scroll, self.scroll_offset + self.scroll_speed)
            
            # Проверка покупки/выбора скина
            for skin_id, rects in self.skin_rects.items():
                if rects['button'].is_clicked(event.pos):
                    if skin_id in save_data.data['owned_skins']:
                        save_data.data['current_skin'] = skin_id
                        save_data.save()
                    else:
                        price = SKINS[skin_id]['price']
                        if save_data.data['coins'] >= price:
                            save_data.data['coins'] -= price
                            save_data.data['owned_skins'].append(skin_id)
                            save_data.data['current_skin'] = skin_id
                            save_data.save()
        
        # НОВОЕ: Прокрутка колесиком мыши
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_offset -= event.y * self.scroll_speed
            self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset))
        
        return None

    def update(self):
        self.time += 1
        
        # НОВОЕ: Обновляем позиции карточек с учетом прокрутки
        scale = min(WIDTH/1280, HEIGHT/720)
        for skin_id, rects in self.skin_rects.items():
            base_y = rects['base_y']
            new_y = base_y - self.scroll_offset
            
            rects['display'].y = new_y
            rects['button'].rect.y = new_y + int(230 * scale)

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
        
        # НОВОЕ: Создаем область отсечения для скинов
        clip_rect = pygame.Rect(0, int(150 * scale), WIDTH, HEIGHT - int(150 * scale))
        screen.set_clip(clip_rect)
        
        # Отрисовка скинов
        for skin_id, skin in SKINS.items():
            rects = self.skin_rects[skin_id]
            display_rect = rects['display']
            
            # НОВОЕ: Рисуем только видимые карточки
            if display_rect.bottom < int(150 * scale) or display_rect.top > HEIGHT:
                continue
            
            # Рамка
            is_current = skin_id == save_data.data['current_skin']
            border_color = GOLD if is_current else WHITE
            border_width = 4 if is_current else 2
            
            pygame.draw.rect(screen, border_color, display_rect, border_width, border_radius=10)
            pygame.draw.rect(screen, (*SOFT_PURPLE, 100), display_rect, border_radius=10)
            
            # Превью корабля
            ship_size = int(50 * scale)
            ship_surface = render_ship_surface(ship_size, skin)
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
            
            # Здоровье корабля - НОВОЕ
            health_text = self.font_small.render(f"HP: {skin['health']}", True, MINT)
            health_rect = health_text.get_rect(center=(display_rect.centerx, display_rect.y + int(165 * scale)))
            screen.blit(health_text, health_rect)
            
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
        
        # НОВОЕ: Снимаем отсечение
        screen.set_clip(None)
        
        # НОВОЕ: Кнопки прокрутки
        if self.scroll_offset > 0:
            self.scroll_up_btn.draw(screen)
        
        if self.scroll_offset < self.max_scroll:
            self.scroll_down_btn.draw(screen)
        
        # НОВОЕ: Индикатор прокрутки
        if self.max_scroll > 0:
            scroll_bar_height = int(200 * scale)
            scroll_bar_width = int(10 * scale)
            scroll_bar_x = WIDTH - int(120 * scale)
            scroll_bar_y = HEIGHT//2 - int(100 * scale)
            
            # Фон полосы
            pygame.draw.rect(screen, (50, 50, 50), (scroll_bar_x, scroll_bar_y, scroll_bar_width, scroll_bar_height), border_radius=5)
            
            # Ползунок
            scroll_ratio = self.scroll_offset / self.max_scroll
            slider_height = int(scroll_bar_height * 0.3)
            slider_y = scroll_bar_y + int((scroll_bar_height - slider_height) * scroll_ratio)
            pygame.draw.rect(screen, LIGHT_BLUE, (scroll_bar_x, slider_y, scroll_bar_width, slider_height), border_radius=5)
        
        # НОВОЕ: Подсказка
        hint = self.font_small.render("Scroll with mouse wheel or arrows →", True, WHITE)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - int(50 * scale)))
        screen.blit(hint, hint_rect)

class Asteroid(pygame.sprite.Sprite):
    """Опасные астероиды"""
    def __init__(self):
        super().__init__()
        base_size = random.randint(35, 60)  # ИЗМЕНЕНО: Больше (было 30-50)
        self.size = int(base_size * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем астероид
        pygame.draw.circle(self.image, (100, 50, 50), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (150, 70, 70), (self.size//2, self.size//2), self.size//3)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(2.5, 5.0) * (HEIGHT/720)  # ИЗМЕНЕНО: Быстрее (было 2.0-4.0)
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-3, 3)
        self.health = 3  # ИЗМЕНЕНО: Больше здоровья (было 2)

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

class Meteor(pygame.sprite.Sprite):
    """НОВЫЙ: Быстрые огненные метеоры"""
    def __init__(self):
        super().__init__()
        base_size = random.randint(25, 40)
        self.size = int(base_size * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Огненный эффект с градиентом
        pygame.draw.circle(self.image, (255, 100, 0), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (255, 200, 0), (self.size//2, self.size//2), self.size//3)
        pygame.draw.circle(self.image, (255, 255, 100), (self.size//2, self.size//2), self.size//6)
        
        # НОВОЕ: Огненный след
        for i in range(3):
            offset_size = self.size // 2 - i * 3
            alpha = 150 - i * 50
            trail_color = (255, 150 - i * 30, 0, alpha)
            pygame.draw.circle(self.image, trail_color, (self.size//2, self.size//2), offset_size, 2)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-200, -50)
        self.speed = random.uniform(3.5, 5.5) * (HEIGHT/720)  # ИЗМЕНЕНО: Медленнее (было 5.0-8.0)
        self.rotation = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-8, 8)
        self.health = 2
        
        # НОВОЕ: Эффект пульсации
        self.pulse_offset = random.uniform(0, math.pi * 2)

    def update(self):
        self.rect.y += self.speed
        self.rotation += self.rotation_speed
        self.pulse_offset += 0.1
        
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
        'speed': {'name': 'Speed Boost', 'color': (0, 255, 255), 'icon': '⚡', 'badge': 'SP', 'duration': 360},
        'rapid_fire': {'name': 'Rapid Fire', 'color': (255, 100, 0), 'icon': '🔥', 'badge': 'RF', 'duration': 480},
        'shield': {'name': 'Shield', 'color': (100, 200, 255), 'icon': '🛡️', 'badge': 'SH', 'duration': 300},
        'double_damage': {'name': 'Double Damage', 'color': (255, 0, 100), 'icon': '💥', 'badge': '2X', 'duration': 420},
        'magnet': {'name': 'Magnet', 'color': (255, 215, 0), 'icon': '🧲', 'badge': 'MG', 'duration': 400},
        'time_slow': {'name': 'Time Slow', 'color': (200, 100, 255), 'icon': '⏱️', 'badge': 'TS', 'duration': 300},
        'multi_shot': {'name': 'Multi Shot', 'color': (100, 255, 100), 'icon': '🎯', 'badge': 'MS', 'duration': 350},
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
        self.image.fill((0, 0, 0, 0))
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

        badge_font = pygame.font.Font(None, max(14, int(self.size * 0.5)))
        badge_text = self.get_badge_text()
        badge_shadow = badge_font.render(badge_text, True, (20, 20, 40))
        badge = badge_font.render(badge_text, True, WHITE)
        badge_shadow_rect = badge_shadow.get_rect(center=(center + 1, center + 2))
        badge_rect = badge.get_rect(center=(center, center + 1))
        self.image.blit(badge_shadow, badge_shadow_rect)
        self.image.blit(badge, badge_rect)

    def get_badge_text(self):
        return self.power_data.get('badge', self.power_type[:2].upper())
    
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

class HealthPickup(pygame.sprite.Sprite):
    """Восстановление здоровья"""
    def __init__(self):
        super().__init__()
        self.size = int(25 * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем сердечко/крест
        pygame.draw.rect(self.image, RED, (self.size//3, 2, self.size//3, self.size-4), border_radius=2)
        pygame.draw.rect(self.image, RED, (2, self.size//3, self.size-4, self.size//3), border_radius=2)
        pygame.draw.rect(self.image, WHITE, (self.size//3+2, 4, self.size//3-4, self.size-8), border_radius=1)
        pygame.draw.rect(self.image, WHITE, (4, self.size//3+2, self.size-8, self.size//3-4), border_radius=1)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.2, 2.0) * (HEIGHT/720)
        self.heal_amount = 25
        self.float_offset = random.uniform(0, math.pi * 2)

    def update(self):
        self.rect.y += self.speed
        self.float_offset += 0.05
        self.rect.x += math.sin(self.float_offset) * 1.5
        
        if self.rect.top > HEIGHT:
            self.kill()

class MegaBomb(pygame.sprite.Sprite):
    """Мега бомба - уничтожает всё на экране"""
    def __init__(self):
        super().__init__()
        self.size = int(35 * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем бомбу
        pygame.draw.circle(self.image, (50, 50, 50), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (100, 100, 100), (self.size//2, self.size//2), self.size//3)
        # Искра
        pygame.draw.circle(self.image, (255, 200, 0), (self.size//2 - 5, self.size//4), 4)
        pygame.draw.line(self.image, (255, 150, 0), (self.size//2 - 5, 0), (self.size//2 - 5, self.size//4), 2)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.0, 1.8) * (HEIGHT/720)
        self.pulse = 0

    def update(self):
        self.rect.y += self.speed
        self.pulse += 0.15
        
        # Эффект пульсации
        pulse_offset = math.sin(self.pulse) * 2
        
        if self.rect.top > HEIGHT:
            self.kill()

class CoinPickup(pygame.sprite.Sprite):
    """Монетка - дополнительные монеты"""
    def __init__(self, value=5):
        super().__init__()
        self.size = int(20 * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.value = value
        
        # Рисуем монету
        pygame.draw.circle(self.image, GOLD, (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (255, 235, 100), (self.size//2, self.size//2), self.size//3)
        pygame.draw.circle(self.image, GOLD, (self.size//2, self.size//2), self.size//4, 2)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.5, 2.5) * (HEIGHT/720)
        self.rotation = 0

    def update(self):
        self.rect.y += self.speed
        self.rotation += 5
        
        if self.rect.top > HEIGHT:
            self.kill()

class UFO(pygame.sprite.Sprite):
    """НЛО - стреляет по игроку"""
    def __init__(self):
        super().__init__()
        self.size = int(50 * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем НЛО
        # Корпус
        pygame.draw.ellipse(self.image, (100, 100, 150), (0, self.size//3, self.size, self.size//2))
        pygame.draw.ellipse(self.image, (150, 150, 200), (self.size//4, self.size//4, self.size//2, self.size//3))
        # Окна
        for i in range(3):
            x = self.size//4 + i * (self.size//4)
            pygame.draw.circle(self.image, (0, 255, 255), (x, self.size//2), 4)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed_y = random.uniform(0.8, 1.5) * (HEIGHT/720)
        self.speed_x = random.uniform(-1, 1) * (WIDTH/1280)
        self.health = 4
        self.shoot_timer = 0
        self.shoot_cooldown = random.randint(90, 150)
        self.direction = random.choice([-1, 1])

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x * self.direction
        
        # Отскок от стен
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.direction *= -1
        
        self.shoot_timer += 1
        
        if self.rect.top > HEIGHT:
            self.kill()

    def can_shoot(self):
        if self.shoot_timer >= self.shoot_cooldown:
            self.shoot_timer = 0
            return True
        return False
    
    def hit(self, damage=1):
        self.health -= damage
        return self.health <= 0

class EnemyBullet(pygame.sprite.Sprite):
    """Пуля врага"""
    def __init__(self, x, y, target_x, target_y):
        super().__init__()
        self.size = 8
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 50, 50), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (255, 150, 150), (self.size//2, self.size//2), self.size//4)
        
        self.rect = self.image.get_rect(center=(x, y))
        
        # Направление к цели
        dx = target_x - x
        dy = target_y - y
        dist = max(1, math.sqrt(dx*dx + dy*dy))
        self.vel_x = (dx / dist) * 4
        self.vel_y = (dy / dist) * 4
        self.damage = 15

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        
        if self.rect.top > HEIGHT or self.rect.bottom < 0 or self.rect.left > WIDTH or self.rect.right < 0:
            self.kill()

class ExplosiveBarrel(pygame.sprite.Sprite):
    """Взрывная бочка - взрывается при попадании"""
    def __init__(self):
        super().__init__()
        self.size = int(30 * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем бочку
        pygame.draw.rect(self.image, (150, 80, 0), (self.size//4, 0, self.size//2, self.size))
        pygame.draw.rect(self.image, (200, 100, 0), (self.size//4 + 2, 2, self.size//2 - 4, self.size - 4))
        # Знак опасности
        pygame.draw.polygon(self.image, (255, 200, 0), [
            (self.size//2, self.size//4),
            (self.size//4 + 5, self.size * 3//4),
            (self.size * 3//4 - 5, self.size * 3//4)
        ])
        pygame.draw.polygon(self.image, (255, 0, 0), [
            (self.size//2, self.size//4 + 5),
            (self.size//4 + 10, self.size * 3//4 - 5),
            (self.size * 3//4 - 10, self.size * 3//4 - 5)
        ], 2)
        
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-150, -40)
        self.speed = random.uniform(1.0, 1.8) * (HEIGHT/720)
        self.explosion_radius = 100

    def update(self):
        self.rect.y += self.speed
        
        if self.rect.top > HEIGHT:
            self.kill()

# Достижения
ACHIEVEMENTS = {
    'first_blood': {'name': 'First Blood', 'desc': 'Kill first enemy', 'icon': '🎯'},
    'combo_5': {'name': 'Combo Master', 'desc': 'Reach 5x combo', 'icon': '🔥'},
    'combo_10': {'name': 'Combo King', 'desc': 'Reach 10x combo', 'icon': '👑'},
    'combo_20': {'name': 'Combo God', 'desc': 'Reach 20x combo', 'icon': '⚡'},
    'wave_5': {'name': 'Survivor', 'desc': 'Reach wave 5', 'icon': '🛡️'},
    'wave_10': {'name': 'Warrior', 'desc': 'Reach wave 10', 'icon': '⚔️'},
    'coins_100': {'name': 'Rich', 'desc': 'Earn 100 coins', 'icon': '💰'},
    'coins_500': {'name': 'Wealthy', 'desc': 'Earn 500 coins', 'icon': '💎'},
    'score_1000': {'name': 'Scorer', 'desc': 'Score 1000 points', 'icon': '⭐'},
    'score_5000': {'name': 'Pro Scorer', 'desc': 'Score 5000 points', 'icon': '🌟'},
    'crystals_50': {'name': 'Collector', 'desc': 'Collect 50 crystals', 'icon': '💠'},
    'kills_100': {'name': 'Hunter', 'desc': 'Kill 100 enemies', 'icon': '🏹'},
}

class Boss(pygame.sprite.Sprite):
    """Босс — появляется каждые 5 волн"""
    def __init__(self, wave):
        super().__init__()
        base_size = 80 + wave * 5
        self.size = int(base_size * min(WIDTH/1280, HEIGHT/720))
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        # Рисуем босса
        pygame.draw.circle(self.image, (80, 0, 80), (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (150, 0, 150), (self.size//2, self.size//2), self.size//3)
        pygame.draw.circle(self.image, (255, 100, 255), (self.size//2, self.size//2), self.size//6)
        # Шипы
        for i in range(8):
            angle = math.radians(i * 45)
            x1 = self.size//2 + int(self.size//2 * 0.7 * math.cos(angle))
            y1 = self.size//2 + int(self.size//2 * 0.7 * math.sin(angle))
            x2 = self.size//2 + int(self.size//2 * 1.0 * math.cos(angle))
            y2 = self.size//2 + int(self.size//2 * 1.0 * math.sin(angle))
            pygame.draw.line(self.image, (255, 0, 255), (x1, y1), (x2, y2), 3)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.y = -self.size
        self.speed = 0.8 * (HEIGHT/720)
        self.health = 20 + wave * 5
        self.max_health = self.health
        self.direction = 1
        self.move_speed = 2 * (WIDTH/1280)
        self.shoot_cooldown = 0
        self.wave = wave

    def update(self):
        # Спуск вниз до определённой точки
        if self.rect.y < HEIGHT // 6:
            self.rect.y += self.speed
        else:
            # Движение влево-вправо
            self.rect.x += self.direction * self.move_speed
            if self.rect.right > WIDTH - 50:
                self.direction = -1
            elif self.rect.left < 50:
                self.direction = 1
        
        self.shoot_cooldown -= 1

    def hit(self, damage=1):
        self.health -= damage
        return self.health <= 0

    def get_health_ratio(self):
        return self.health / self.max_health

class Game:
    def __init__(self):
        self.all_sprites = pygame.sprite.Group()
        self.crystals = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.meteors = pygame.sprite.Group()
        self.power_stars = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        self.clouds = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.health_pickups = pygame.sprite.Group()
        self.bosses = pygame.sprite.Group()
        self.mega_bombs = pygame.sprite.Group()
        self.coin_pickups = pygame.sprite.Group()
        self.ufos = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.barrels = pygame.sprite.Group()
        
        # Stats
        self.kills = 0
        self.crystals_collected = 0
        self.new_achievements = []
        
        # Performance caps - меньше для веба
        if IS_WEB:
            self.max_bullets = 20
            self.particle_limit = 15
            self.sprite_limit = 100
        else:
            self.max_bullets = 120
            self.particle_limit = 400
            self.sprite_limit = 1500
        
        # Игрок с текущим скином
        current_skin = save_data.data['current_skin']
        self.player = Player(current_skin)
        self.all_sprites.add(self.player)
        
        # Облака - меньше для веба
        cloud_count = 1 if IS_WEB else 10
        for _ in range(cloud_count):
            cloud = Cloud()
            self.all_sprites.add(cloud)
            self.clouds.add(cloud)
        
        self.score = 0
        self.coins_earned = 0
        
        # Для веба реже спавним объекты
        if IS_WEB:
            self.crystal_spawn_rate = 90
            self.asteroid_spawn_rate = 120
            self.meteor_spawn_rate = 250
            self.power_star_spawn_rate = 700
            self.health_pickup_spawn_rate = 1000
            self.mega_bomb_spawn_rate = 1500
            self.coin_spawn_rate = 600
            self.ufo_spawn_rate = 900
            self.barrel_spawn_rate = 1200
        else:
            self.crystal_spawn_rate = 60
            self.asteroid_spawn_rate = 80
            self.meteor_spawn_rate = 150
            self.power_star_spawn_rate = 500
            self.health_pickup_spawn_rate = 800
            self.mega_bomb_spawn_rate = 1200
            self.coin_spawn_rate = 400
            self.ufo_spawn_rate = 600
            self.barrel_spawn_rate = 900
        
        self.difficulty_multiplier = 1.0
        self.meteor_spawn_increase = 0
        
        self.font_large = pygame.font.Font(None, int(72 * min(WIDTH/1280, HEIGHT/720)))
        self.font_small = pygame.font.Font(None, int(36 * min(WIDTH/1280, HEIGHT/720)))
        self.font_tiny = pygame.font.Font(None, int(24 * min(WIDTH/1280, HEIGHT/720)))
        self.time_played = 0
        self.game_over = False
        self.auto_shoot = False
        
        self.paused = False
        self.countdown = 3
        self.countdown_timer = 60
        
        self.combo = 0
        self.combo_timer = 0
        self.max_combo = 0
        
        self.wave = 1
        self.wave_timer = 0
        self.enemies_in_wave = 0
        self.boss_active = False
        
        # Визуальные эффекты
        self.screen_shake = 0
        self.damage_flash = 0
        self.wave_announce_timer = 0
        
        # Кнопка паузы
        scale = min(WIDTH/1280, HEIGHT/720)
        self.pause_btn = Button(WIDTH - int(120 * scale), int(140 * scale), int(100 * scale), int(40 * scale), "⏸ Pause", SOFT_PURPLE, SOFT_PINK)

    def spawn_crystal(self):
        crystal = Crystal()
        self.all_sprites.add(crystal)
        self.crystals.add(crystal)

    def apply_direct_crystal_reward(self, crystal):
        reward = crystal.crystal_data['pickup']
        self.score += reward.get('score', 0)
        self.coins_earned += reward.get('coins', 0)
        apply_reward_to_player(self.player, reward)
        self.crystals_collected += 1

    def apply_shot_crystal_reward(self, crystal):
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.combo_timer = 120
        self.crystals_collected += 1

        reward = crystal.crystal_data['shot']
        combo_bonus = self.combo * 2 + reward.get('combo_bonus', 0)
        self.score += reward.get('score', 0) + combo_bonus
        self.coins_earned += reward.get('coins', 0)
        apply_reward_to_player(self.player, reward)

        if self.combo >= 5:
            self.check_achievement('combo_5')
        if self.combo >= 10:
            self.check_achievement('combo_10')
        if self.combo >= 20:
            self.check_achievement('combo_20')

    def spawn_asteroid(self):
        asteroid = Asteroid()
        self.all_sprites.add(asteroid)
        self.asteroids.add(asteroid)
    
    def spawn_power_star(self):
        power_star = PowerStar()
        self.all_sprites.add(power_star)
        self.power_stars.add(power_star)

    def spawn_health_pickup(self):
        pickup = HealthPickup()
        self.all_sprites.add(pickup)
        self.health_pickups.add(pickup)

    def spawn_mega_bomb(self):
        bomb = MegaBomb()
        self.all_sprites.add(bomb)
        self.mega_bombs.add(bomb)

    def spawn_coin(self, x=None, y=None, value=5):
        coin = CoinPickup(value)
        if x is not None and y is not None:
            coin.rect.centerx = x
            coin.rect.centery = y
        self.all_sprites.add(coin)
        self.coin_pickups.add(coin)

    def spawn_ufo(self):
        ufo = UFO()
        self.all_sprites.add(ufo)
        self.ufos.add(ufo)

    def spawn_barrel(self):
        barrel = ExplosiveBarrel()
        self.all_sprites.add(barrel)
        self.barrels.add(barrel)

    def trigger_barrel_explosion(self, x, y, radius=100):
        """Взрыв бочки - наносит урон всем врагам в радиусе"""
        # Визуальный эффект - упрощенный для веба
        if IS_WEB:
            self.create_particles(x, y, (255, 150, 0))
        else:
            for _ in range(30):
                angle = random.uniform(0, math.pi * 2)
                dist = random.uniform(10, radius)
                px = x + math.cos(angle) * dist
                py = y + math.sin(angle) * dist
                color = random.choice([(255, 100, 0), (255, 200, 0), (255, 50, 0)])
                particle = Particle(px, py, color)
                self.all_sprites.add(particle)
                self.particles.add(particle)
        
        # Урон врагам
        for asteroid in list(self.asteroids):
            dist = math.sqrt((asteroid.rect.centerx - x)**2 + (asteroid.rect.centery - y)**2)
            if dist <= radius:
                if asteroid.hit(5):
                    self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 100, 0))
                    self.score += 15
                    self.coins_earned += 1
                    self.kills += 1
                    asteroid.kill()
        
        for meteor in list(self.meteors):
            dist = math.sqrt((meteor.rect.centerx - x)**2 + (meteor.rect.centery - y)**2)
            if dist <= radius:
                if meteor.hit(5):
                    self.create_particles(meteor.rect.centerx, meteor.rect.centery, (255, 150, 0))
                    self.score += 25
                    self.kills += 1
                    meteor.kill()
        
        for ufo in list(self.ufos):
            dist = math.sqrt((ufo.rect.centerx - x)**2 + (ufo.rect.centery - y)**2)
            if dist <= radius:
                if ufo.hit(5):
                    self.create_particles(ufo.rect.centerx, ufo.rect.centery, (100, 150, 255))
                    self.score += 50
                    self.coins_earned += 5
                    self.kills += 1
                    ufo.kill()

    def check_achievement(self, achievement_id):
        if achievement_id not in save_data.data['achievements']:
            save_data.data['achievements'].append(achievement_id)
            self.new_achievements.append(achievement_id)
            save_data.save()

    def trigger_mega_explosion(self):
        """Уничтожает все астероиды и метеоры на экране"""
        total_score = 0
        total_coins = 0
        
        # Уничтожаем астероиды
        for asteroid in list(self.asteroids):
            self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 200, 0))
            total_score += 20
            total_coins += 1
            asteroid.kill()
        
        # Уничтожаем метеоры
        for meteor in list(self.meteors):
            if IS_WEB:
                self.create_particles(meteor.rect.centerx, meteor.rect.centery, (255, 150, 0))
            else:
                for _ in range(15):
                    particle_color = (255, random.randint(100, 255), 0)
                    particle = Particle(meteor.rect.centerx, meteor.rect.centery, particle_color)
                    self.all_sprites.add(particle)
                    self.particles.add(particle)
            total_score += 35
            total_coins += 2
            meteor.kill()
        
        self.score += total_score
        self.coins_earned += total_coins
        self.kills += len(self.asteroids) + len(self.meteors)
        
        # Эпичный эффект взрыва на весь экран - упрощенный для веба
        if IS_WEB:
            for _ in range(5):
                x = random.randint(0, WIDTH)
                y = random.randint(0, HEIGHT)
                color = (255, 200, 0)
                self.create_particles(x, y, color)
        else:
            for _ in range(100):
                x = random.randint(0, WIDTH)
                y = random.randint(0, HEIGHT)
                color = random.choice([(255, 200, 0), (255, 100, 0), (255, 255, 100), (255, 0, 100)])
                particle = Particle(x, y, color)
                self.all_sprites.add(particle)
                self.particles.add(particle)

    def create_plasma_explosion(self, x, y):
        """Плазменный взрыв - наносит урон всем врагам в радиусе"""
        explosion_radius = 80
        
        # Визуальный эффект - упрощенный для веба
        if IS_WEB:
            self.create_particles(x, y, (255, 0, 255))
        else:
            for _ in range(25):
                angle = random.uniform(0, math.pi * 2)
                dist = random.uniform(10, explosion_radius)
                px = x + math.cos(angle) * dist
                py = y + math.sin(angle) * dist
                color = random.choice([(255, 0, 255), (255, 100, 255), (200, 0, 200), (255, 150, 255)])
                particle = Particle(px, py, color)
                self.all_sprites.add(particle)
                self.particles.add(particle)
        
        # Наносим урон всем врагам в радиусе
        for asteroid in list(self.asteroids):
            dist = math.sqrt((asteroid.rect.centerx - x)**2 + (asteroid.rect.centery - y)**2)
            if dist <= explosion_radius:
                if asteroid.hit(2):  # 2 урона от взрыва
                    self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 0, 255))
                    self.score += 15
                    self.coins_earned += 1
                    self.kills += 1
                    asteroid.kill()
        
        for meteor in list(self.meteors):
            dist = math.sqrt((meteor.rect.centerx - x)**2 + (meteor.rect.centery - y)**2)
            if dist <= explosion_radius:
                if meteor.hit(2):
                    self.create_particles(meteor.rect.centerx, meteor.rect.centery, (255, 100, 255))
                    self.score += 25
                    self.coins_earned += 2
                    self.kills += 1
                    meteor.kill()

    def spawn_boss(self):
        if not self.boss_active:
            boss = Boss(self.wave)
            self.all_sprites.add(boss)
            self.bosses.add(boss)
            self.boss_active = True

    def create_particles(self, x, y, color):
        # Для веба - минимум частиц
        if IS_WEB:
            if len(self.particles) >= self.particle_limit:
                return
            try:
                particle = Particle(x, y, color)
                self.all_sprites.add(particle)
                self.particles.add(particle)
            except:
                pass
            return
        
        # create fewer particles if perf mode or many particles present
        count = 12
        if save_data.data.get('perf_mode') or len(self.particles) > self.particle_limit // 2:
            count = 6
        for _ in range(count):
            if len(self.particles) >= self.particle_limit:
                break
            particle = Particle(x, y, color)
            self.all_sprites.add(particle)
            self.particles.add(particle)

    def spawn_meteor(self):
        """НОВОЕ: Создаём метеор"""
        meteor = Meteor()
        self.all_sprites.add(meteor)
        self.meteors.add(meteor)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # ИЗМЕНЕНО: ESC всегда кидает в меню
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
                return 'menu'
            
            if event.key == pygame.K_p and self.countdown <= 0 and not self.game_over:
                self.paused = not self.paused  # P для паузы
            
            if event.key == pygame.K_SPACE and not self.game_over and self.countdown <= 0 and not self.paused:
                self.auto_shoot = True
            if event.key == pygame.K_r and self.game_over:
                self.__init__()
        
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                self.auto_shoot = False
        
        # Кнопка паузы
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.countdown <= 0 and not self.game_over:
                if self.pause_btn.is_clicked(event.pos):
                    self.paused = not self.paused
        
        return None

    def update(self):
        # Для веба - оборачиваем всё в try-except чтобы не вылетать
        if IS_WEB:
            try:
                self._update_internal()
            except Exception as e:
                print(f"Update error: {e}")
        else:
            self._update_internal()
    
    def _update_internal(self):
        # Отсчет перед стартом
        if self.countdown > 0:
            self.countdown_timer -= 1
            if self.countdown_timer <= 0:
                self.countdown -= 1
                self.countdown_timer = 60
            return
        
        # Пауза
        if self.paused or self.game_over:
            return
        
        self.time_played += 1
        self.all_sprites.update()
        self.player.update_powers()
        
        # НОВОЕ: Комбо таймер
        if self.combo > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo = 0
        
        # НОВОЕ: Система волн
        self.wave_timer += 1
        if self.wave_timer >= 1800:  # Каждые 30 секунд новая волна
            self.wave += 1
            self.wave_timer = 0
            # Увеличиваем сложность
            self.crystal_spawn_rate = max(40, self.crystal_spawn_rate - 5)
            self.asteroid_spawn_rate = max(60, self.asteroid_spawn_rate - 5)
            
            # НОВОЕ: Метеоры появляются чаще с каждой волной
            if self.wave >= 3:
                self.meteor_spawn_rate = max(100, self.meteor_spawn_rate - 10)
            
            # НОВОЕ: Увеличиваем множитель сложности
            self.difficulty_multiplier += 0.1
        
        # Автоматическая стрельба — ограничение количества пуль для производительности
        if self.auto_shoot:
            if len(self.bullets) < self.max_bullets:
                bullets = self.player.shoot()
                for bullet in bullets:
                    if len(self.bullets) >= self.max_bullets:
                        break
                    self.all_sprites.add(bullet)
                    self.bullets.add(bullet)

        # Спавн кристаллов
        if self.time_played % self.crystal_spawn_rate == 0:
            self.spawn_crystal()

        # Спавн астероидов (больше в зависимости от волны)
        if self.time_played % self.asteroid_spawn_rate == 0:
            if not save_data.data.get('perf_mode') and len(self.all_sprites) < self.sprite_limit:
                self.spawn_asteroid()
            # ИЗМЕНЕНО: Больше астероидов даже на ранних волнах
            if self.wave >= 2 and random.random() > 0.3:  # было >= 3 и > 0.5
                self.spawn_asteroid()
            if self.wave >= 4 and random.random() > 0.5:  # НОВОЕ: Еще больше на 4+ волне
                self.spawn_asteroid()
        
        # НОВОЕ: Спавн метеоров
        if self.time_played % self.meteor_spawn_rate == 0:
            if not save_data.data.get('perf_mode') and len(self.all_sprites) < self.sprite_limit:
                self.spawn_meteor()
            # Больше метеоров на высоких волнах
            if self.wave >= 5 and random.random() > 0.6:
                self.spawn_meteor()
        
        # Спавн звездочек способностей
        if self.time_played % self.power_star_spawn_rate == 0:
            self.spawn_power_star()
        
        # Спавн звездочек восстановления здоровья
        if self.time_played % self.health_pickup_spawn_rate == 0:
            self.spawn_health_pickup()
        
        # Спавн мега бомб (редко)
        if self.time_played % self.mega_bomb_spawn_rate == 0:
            self.spawn_mega_bomb()
        
        # Спавн монет
        if self.time_played % self.coin_spawn_rate == 0:
            self.spawn_coin()
        
        # Спавн UFO (с волны 3)
        if self.wave >= 3 and self.time_played % self.ufo_spawn_rate == 0:
            self.spawn_ufo()
        
        # Спавн взрывных бочек (с волны 2)
        if self.wave >= 2 and self.time_played % self.barrel_spawn_rate == 0:
            self.spawn_barrel()
        
        # UFO стреляют по игроку
        time_slow_active = 'time_slow' in self.player.active_powers
        for ufo in self.ufos:
            if ufo.can_shoot() and ufo.rect.y > 0:
                enemy_bullet = EnemyBullet(
                    ufo.rect.centerx, 
                    ufo.rect.bottom,
                    self.player.rect.centerx,
                    self.player.rect.centery
                )
                if time_slow_active:
                    enemy_bullet.vel_x *= 0.5
                    enemy_bullet.vel_y *= 0.5
                self.all_sprites.add(enemy_bullet)
                self.enemy_bullets.add(enemy_bullet)
        
        # Time Slow эффект - замедляем врагов
        if time_slow_active:
            for asteroid in self.asteroids:
                asteroid.rect.y -= asteroid.speed * 0.5  # Откатываем половину движения
            for meteor in self.meteors:
                meteor.rect.y -= meteor.speed * 0.5
            for ufo in self.ufos:
                ufo.rect.y -= ufo.speed_y * 0.5
        
        # Эффект магнита - притягиваем кристаллы к игроку
        if 'magnet' in self.player.active_powers:
            for crystal in self.crystals:
                dx = self.player.rect.centerx - crystal.rect.centerx
                dy = self.player.rect.centery - crystal.rect.centery
                dist = math.sqrt(dx*dx + dy*dy)
                if dist > 0 and dist < 300:
                    crystal.rect.x += dx / dist * 5
                    crystal.rect.y += dy / dist * 5
            for coin in self.coin_pickups:
                dx = self.player.rect.centerx - coin.rect.centerx
                dy = self.player.rect.centery - coin.rect.centery
                dist = math.sqrt(dx*dx + dy*dy)
                if dist > 0 and dist < 300:
                    coin.rect.x += dx / dist * 5
                    coin.rect.y += dy / dist * 5

        # Столкновения пуль с кристаллами
        hits = pygame.sprite.groupcollide(self.bullets, self.crystals, True, False)
        for bullet, hit_crystals in hits.items():
            for crystal in hit_crystals:
                if crystal.hit():
                    self.apply_shot_crystal_reward(crystal)
                    self.create_particles(crystal.rect.centerx, crystal.rect.centery, crystal.color)
                    crystal.kill()

        # Столкновения пуль с астероидами
        hits = pygame.sprite.groupcollide(self.bullets, self.asteroids, False, False)
        for bullet, hit_asteroids in hits.items():
            for asteroid in hit_asteroids:
                # Плазменный взрыв - наносит урон всем вокруг
                if hasattr(bullet, 'explodes') and bullet.explodes:
                    self.create_plasma_explosion(bullet.rect.centerx, bullet.rect.centery)
                
                if not bullet.phase:
                    bullet.kill()
                if asteroid.hit(bullet.damage):
                    self.combo += 1
                    self.max_combo = max(self.max_combo, self.combo)
                    self.combo_timer = 120
                    self.kills += 1
                    
                    # Проверка первого убийства
                    if self.kills == 1:
                        self.check_achievement('first_blood')
                    if self.kills >= 100:
                        self.check_achievement('kills_100')
                    
                    base_score = 25
                    combo_bonus = self.combo * 3
                    self.score += base_score + combo_bonus
                    self.coins_earned += 2 + (self.combo // 3)
                    
                    # Иногда дропаем монетку при убийстве
                    if random.random() < 0.15:
                        self.spawn_coin(asteroid.rect.centerx, asteroid.rect.centery, 3)
                    
                    self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 100, 100))
                    asteroid.kill()

        # Столкновения пуль с метеорами
        hits = pygame.sprite.groupcollide(self.bullets, self.meteors, False, False)
        for bullet, hit_meteors in hits.items():
            for meteor in hit_meteors:
                # Плазменный взрыв
                if hasattr(bullet, 'explodes') and bullet.explodes:
                    self.create_plasma_explosion(bullet.rect.centerx, bullet.rect.centery)
                
                if not bullet.phase:
                    bullet.kill()
                if meteor.hit(bullet.damage):
                    self.combo += 1
                    self.max_combo = max(self.max_combo, self.combo)
                    self.combo_timer = 120
                    self.kills += 1
                    
                    base_score = 40
                    combo_bonus = self.combo * 4
                    self.score += base_score + combo_bonus
                    self.coins_earned += 3 + (self.combo // 2)
                    
                    # Дроп монет с метеоров выше
                    if random.random() < 0.25:
                        self.spawn_coin(meteor.rect.centerx, meteor.rect.centery, 5)
                    
                    # Для веба - минимум частиц
                    if IS_WEB:
                        self.create_particles(meteor.rect.centerx, meteor.rect.centery, (255, 150, 0))
                    else:
                        for _ in range(30):
                            particle_color = random.choice([
                                (255, random.randint(100, 200), 0),
                                (255, random.randint(150, 255), 0),
                                (255, 255, random.randint(100, 200))
                            ])
                            particle = Particle(meteor.rect.centerx, meteor.rect.centery, particle_color)
                            self.all_sprites.add(particle)
                            self.particles.add(particle)
                    meteor.kill()

        # Столкновения игрока с астероидами
        hits = pygame.sprite.spritecollide(self.player, self.asteroids, True, pygame.sprite.collide_circle_ratio(0.8))
        for asteroid in hits:
            if self.player.take_damage(35):
                self.game_over = True
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
            self.create_particles(asteroid.rect.centerx, asteroid.rect.centery, (255, 0, 0))
            self.combo = 0
            self.combo_timer = 0
            # Эффекты урона
            self.screen_shake = 15
            self.damage_flash = 20

        # Столкновения игрока с метеорами
        hits = pygame.sprite.spritecollide(self.player, self.meteors, True, pygame.sprite.collide_circle_ratio(0.7))
        for meteor in hits:
            damage = int(40 * self.difficulty_multiplier)
            if self.player.take_damage(damage):
                self.game_over = True
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
            # Огненный взрыв - упрощенный для веба
            if IS_WEB:
                self.create_particles(meteor.rect.centerx, meteor.rect.centery, (255, 100, 0))
            else:
                for _ in range(40):
                    particle_color = (255, random.randint(50, 200), 0)
                    particle = Particle(meteor.rect.centerx, meteor.rect.centery, particle_color)
                    self.all_sprites.add(particle)
                    self.particles.add(particle)
            self.combo = 0
            self.combo_timer = 0
            # Сильные эффекты урона
            self.screen_shake = 25
            self.damage_flash = 30

        # Сбор кристаллов игроком
        player_hits = pygame.sprite.spritecollide(self.player, self.crystals, True, pygame.sprite.collide_circle_ratio(0.7))
        for crystal in player_hits:
            self.apply_direct_crystal_reward(crystal)
            self.create_particles(crystal.rect.centerx, crystal.rect.centery, crystal.color)
        
        # Сбор звездочек способностей
        power_hits = pygame.sprite.spritecollide(self.player, self.power_stars, True, pygame.sprite.collide_circle_ratio(0.7))
        for star in power_hits:
            self.player.add_power(star.power_type, star.power_data['duration'])
            self.create_particles(star.rect.centerx, star.rect.centery, star.power_data['color'])

        # Сбор хилок (health pickups)
        health_hits = pygame.sprite.spritecollide(self.player, self.health_pickups, True, pygame.sprite.collide_circle_ratio(0.7))
        for pickup in health_hits:
            old_health = self.player.health
            self.player.health = min(self.player.max_health, self.player.health + pickup.heal_amount)
            healed = self.player.health - old_health
            if healed > 0:
                self.score += 10
            self.create_particles(pickup.rect.centerx, pickup.rect.centery, (255, 100, 100))
        
        # Сбор мега бомб
        bomb_hits = pygame.sprite.spritecollide(self.player, self.mega_bombs, True, pygame.sprite.collide_circle_ratio(0.7))
        for bomb in bomb_hits:
            self.trigger_mega_explosion()
        
        # Сбор монет
        coin_hits = pygame.sprite.spritecollide(self.player, self.coin_pickups, True, pygame.sprite.collide_circle_ratio(0.7))
        for coin in coin_hits:
            self.coins_earned += coin.value
            self.create_particles(coin.rect.centerx, coin.rect.centery, GOLD)
        
        # Столкновения пуль с UFO
        hits = pygame.sprite.groupcollide(self.bullets, self.ufos, False, False)
        for bullet, hit_ufos in hits.items():
            for ufo in hit_ufos:
                if not bullet.phase:
                    bullet.kill()
                if ufo.hit(bullet.damage):
                    self.combo += 1
                    self.max_combo = max(self.max_combo, self.combo)
                    self.combo_timer = 120
                    self.kills += 1
                    
                    self.score += 60
                    self.coins_earned += 5
                    
                    # UFO дропают больше монет
                    for _ in range(random.randint(2, 4)):
                        self.spawn_coin(ufo.rect.centerx + random.randint(-20, 20), 
                                       ufo.rect.centery + random.randint(-20, 20), 
                                       random.randint(3, 8))
                    
                    self.create_particles(ufo.rect.centerx, ufo.rect.centery, (100, 150, 255))
                    ufo.kill()
        
        # Столкновения пуль с бочками
        hits = pygame.sprite.groupcollide(self.bullets, self.barrels, True, True)
        for bullet, hit_barrels in hits.items():
            for barrel in hit_barrels:
                self.trigger_barrel_explosion(barrel.rect.centerx, barrel.rect.centery, barrel.explosion_radius)
                self.score += 30
        
        # Столкновения игрока с UFO
        hits = pygame.sprite.spritecollide(self.player, self.ufos, True, pygame.sprite.collide_circle_ratio(0.8))
        for ufo in hits:
            if self.player.take_damage(30):
                self.game_over = True
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
            self.create_particles(ufo.rect.centerx, ufo.rect.centery, (100, 150, 255))
            self.combo = 0
            self.screen_shake = 20
            self.damage_flash = 25
        
        # Вражеские пули попадают в игрока
        hits = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True, pygame.sprite.collide_circle_ratio(0.7))
        for bullet in hits:
            if self.player.take_damage(bullet.damage):
                self.game_over = True
                save_data.data['coins'] += self.coins_earned
                if self.score > save_data.data['high_score']:
                    save_data.data['high_score'] = self.score
                save_data.save()
            self.combo = 0
            self.screen_shake = 10
            self.damage_flash = 15
        
        # Проверка достижений
        if self.wave >= 5:
            self.check_achievement('wave_5')
        if self.wave >= 10:
            self.check_achievement('wave_10')
        if self.coins_earned >= 100:
            self.check_achievement('coins_100')
        if self.coins_earned >= 500:
            self.check_achievement('coins_500')
        if self.score >= 1000:
            self.check_achievement('score_1000')
        if self.score >= 5000:
            self.check_achievement('score_5000')
        if self.crystals_collected >= 50:
            self.check_achievement('crystals_50')

    def draw(self):
        # Эффект тряски экрана
        shake_offset_x = 0
        shake_offset_y = 0
        if self.screen_shake > 0:
            shake_offset_x = random.randint(-self.screen_shake, self.screen_shake)
            shake_offset_y = random.randint(-self.screen_shake, self.screen_shake)
            self.screen_shake -= 1
        
        # Создаём временную поверхность для тряски
        if shake_offset_x != 0 or shake_offset_y != 0:
            temp_surface = pygame.Surface((WIDTH, HEIGHT))
            old_screen = screen
        
        draw_gradient_background()
        draw_stars(self.time_played)
        
        # FPS display
        try:
            fps_text = FPS_FONT.render(f"FPS: {int(clock.get_fps())}", True, WHITE)
            screen.blit(fps_text, (10, 10))
        except Exception:
            pass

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
            elif 'magnet' in self.player.active_powers:
                pulse = (math.sin(self.time_played * 0.15) + 1) / 2
                alpha = int(15 + pulse * 20)
                overlay.fill((255, 215, 0, alpha))
            
            screen.blit(overlay, (0, 0))
        
        # Эффект красной вспышки при уроне
        if self.damage_flash > 0:
            flash_alpha = int(100 * (self.damage_flash / 30))
            flash_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash_overlay.fill((255, 0, 0, flash_alpha))
            screen.blit(flash_overlay, (0, 0))
            self.damage_flash -= 1
        
        self.all_sprites.draw(screen)
        
        scale = min(WIDTH/1280, HEIGHT/720)
        
        # Отсчет перед стартом
        if self.countdown > 0:
            countdown_text = self.font_large.render(str(self.countdown), True, SOFT_YELLOW)
            countdown_rect = countdown_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            
            # Эффект пульсации
            pulse = (self.countdown_timer % 30) / 30
            size_mult = 1 + pulse * 0.3
            font_size = int(72 * size_mult * min(WIDTH/1280, HEIGHT/720))
            countdown_font = pygame.font.Font(None, font_size)
            countdown_text = countdown_font.render(str(self.countdown), True, SOFT_YELLOW)
            countdown_rect = countdown_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(countdown_text, countdown_rect)
            
            ready_text = self.font_small.render("Get Ready!", True, LAVENDER)
            ready_rect = ready_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 100))
            screen.blit(ready_text, ready_rect)
            return
        
        # Интерфейс
        minutes = self.time_played // (60 * FPS)
        seconds = (self.time_played // FPS) % 60
        
        # Красивый счёт с тенью
        score_text = self.font_large.render(f"✨ {self.score}", True, SOFT_YELLOW)
        score_shadow = self.font_large.render(f"✨ {self.score}", True, (50, 50, 80))
        screen.blit(score_shadow, (int(42 * scale), int(42 * scale)))
        screen.blit(score_text, (int(40 * scale), int(40 * scale)))
        
        coins_text = self.font_small.render(f"💰 +{self.coins_earned}", True, GOLD)
        screen.blit(coins_text, (int(40 * scale), int(120 * scale)))
        
        # Волна и комбо
        wave_text = self.font_small.render(f"Wave {self.wave}", True, MINT)
        screen.blit(wave_text, (int(40 * scale), int(170 * scale)))
        
        if self.combo > 1:
            combo_color = GOLD if self.combo >= 10 else (RED if self.combo >= 20 else SOFT_YELLOW)
            combo_text = self.font_small.render(f"COMBO x{self.combo}!", True, combo_color)
            combo_rect = combo_text.get_rect(center=(WIDTH//2, int(100 * scale)))
            
            # Эффект пульсации комбо
            pulse = (self.combo_timer % 10) / 10
            offset = int(5 * pulse)
            combo_rect.y += offset
            
            screen.blit(combo_text, combo_rect)
        
        # Полоса здоровья
        health_bar_width = int(200 * scale)
        health_bar_height = int(20 * scale)
        health_x = int(40 * scale)
        health_y = int(220 * scale)  # ИЗМЕНЕНО: Ниже из-за волны
        
        health_ratio = self.player.health / self.player.max_health
        health_color = GREEN if health_ratio > 0.5 else (SOFT_YELLOW if health_ratio > 0.25 else RED)
        
        pygame.draw.rect(screen, (50, 50, 50), (health_x, health_y, health_bar_width, health_bar_height), border_radius=10)
        pygame.draw.rect(screen, health_color, (health_x, health_y, int(health_bar_width * health_ratio), health_bar_height), border_radius=10)
        pygame.draw.rect(screen, WHITE, (health_x, health_y, health_bar_width, health_bar_height), 2, border_radius=10)
        
        health_text = self.font_small.render(f"HP: {int(self.player.health)}/{self.player.max_health}", True, WHITE)
        screen.blit(health_text, (health_x + health_bar_width + 10, health_y - 5))
        
        # Активные способности
        power_y = int(260 * scale)  # ИЗМЕНЕНО: Ниже
        for power_type, time_left in self.player.active_powers.items():
            power_data = PowerStar.POWER_TYPES[power_type]
            seconds_left = time_left // FPS
            
            power_bg = pygame.Surface((int(250 * scale), int(30 * scale)), pygame.SRCALPHA)
            power_bg.fill((*power_data['color'], 80))
            screen.blit(power_bg, (int(35 * scale), power_y - int(5 * scale)))
            
            progress_width = int(200 * scale)
            progress = time_left / power_data['duration']
            pygame.draw.rect(screen, (50, 50, 50), (int(40 * scale), power_y, progress_width, int(20 * scale)), border_radius=5)
            pygame.draw.rect(screen, power_data['color'], (int(40 * scale), power_y, int(progress_width * progress), int(20 * scale)), border_radius=5)
            
            power_text = self.font_tiny.render(f"{power_data['icon']} {power_data['name']}: {seconds_left}s", True, WHITE)
            screen.blit(power_text, (int(45 * scale), power_y + int(2 * scale)))
            power_y += int(35 * scale)
        
        # Время игры
        time_text = self.font_small.render(f"Time: {minutes:02d}:{seconds:02d}", True, LAVENDER)
        time_rect = time_text.get_rect()
        screen.blit(time_text, (WIDTH - time_rect.width - int(40 * scale), int(40 * scale)))
        
        # Скин
        skin_name = SKINS[self.player.skin_id]['name']
        skin_text = self.font_small.render(f"Skin: {skin_name}", True, MINT)
        skin_rect = skin_text.get_rect()
        screen.blit(skin_text, (WIDTH - skin_rect.width - int(40 * scale), int(90 * scale)))
        
        # Кнопка паузы (только если игра активна)
        if self.countdown <= 0 and not self.game_over:
            self.pause_btn.text = "▶ Resume" if self.paused else "⏸ Pause"
            self.pause_btn.draw(screen)
        
        # НОВОЕ: Подсказка с комбо
        if not self.game_over and not self.paused:
            hint = self.font_tiny.render("SPACE - shoot • P - pause • ESC - menu • Keep combo!", True, WHITE)
            hint_rect = hint.get_rect(center=(WIDTH // 2, HEIGHT - int(40 * scale)))
            screen.blit(hint, hint_rect)
        
        # Пауза
        if self.paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            pause_text = self.font_large.render("PAUSED", True, SOFT_YELLOW)
            pause_rect = pause_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))
            screen.blit(pause_text, pause_rect)
            
            hint_text = self.font_small.render("Press P to continue • ESC for menu", True, WHITE)
            hint_rect = hint_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 20))
            screen.blit(hint_text, hint_rect)
        
        elif self.game_over:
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
            
            # Максимальное комбо
            if self.max_combo > 1:
                max_combo_text = self.font_small.render(f"Max Combo: x{self.max_combo}", True, MINT)
                max_combo_rect = max_combo_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
                screen.blit(max_combo_text, max_combo_rect)
            
            # Статистика
            stats_y = HEIGHT//2 + 80
            stats_text = self.font_tiny.render(f"Kills: {self.kills} | Crystals: {self.crystals_collected} | Wave: {self.wave}", True, LAVENDER)
            stats_rect = stats_text.get_rect(center=(WIDTH//2, stats_y))
            screen.blit(stats_text, stats_rect)
            
            # Новые достижения
            if self.new_achievements:
                ach_y = stats_y + 30
                ach_text = self.font_small.render("🏆 NEW ACHIEVEMENTS! 🏆", True, GOLD)
                ach_rect = ach_text.get_rect(center=(WIDTH//2, ach_y))
                screen.blit(ach_text, ach_rect)
                
                for i, ach_id in enumerate(self.new_achievements[:3]):  # Показываем макс 3
                    if ach_id in ACHIEVEMENTS:
                        ach = ACHIEVEMENTS[ach_id]
                        ach_line = self.font_tiny.render(f"{ach['icon']} {ach['name']}: {ach['desc']}", True, SOFT_YELLOW)
                        ach_line_rect = ach_line.get_rect(center=(WIDTH//2, ach_y + 25 + i * 20))
                        screen.blit(ach_line, ach_line_rect)
            
            restart_text = self.font_small.render("Press R to restart • ESC for menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 180))
            screen.blit(restart_text, restart_rect)

async def main():
    global WIDTH, HEIGHT, stars, GRADIENT_SURFACE, FPS_FONT, STAR_COUNT
    state = 'menu'
    menu = MainMenu()
    shop = None
    game = None

    running = True
    while running:
        await asyncio.sleep(0)  # Важно для браузера - в начале цикла
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            # Глобально: ESC всегда возвращает в меню
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                # Если сейчас игра — сохранение прогресса как при выходе в меню
                if state == 'game' and game is not None:
                    try:
                        save_data.data['coins'] += getattr(game, 'coins_earned', 0)
                        if getattr(game, 'score', 0) > save_data.data.get('high_score', 0):
                            save_data.data['high_score'] = game.score
                        # Сохраняем статистику
                        save_data.data['total_kills'] = save_data.data.get('total_kills', 0) + getattr(game, 'kills', 0)
                        save_data.data['total_crystals'] = save_data.data.get('total_crystals', 0) + getattr(game, 'crystals_collected', 0)
                        if getattr(game, 'wave', 1) > save_data.data.get('max_wave', 1):
                            save_data.data['max_wave'] = game.wave
                        if getattr(game, 'max_combo', 0) > save_data.data.get('max_combo', 0):
                            save_data.data['max_combo'] = game.max_combo
                        save_data.data['games_played'] = save_data.data.get('games_played', 0) + 1
                        save_data.save()
                    except Exception:
                        pass
                state = 'menu'
                menu = MainMenu()
                shop = None
                game = None
                continue

            if event.type == pygame.VIDEORESIZE:
                WIDTH, HEIGHT = event.w, event.h
                # regenerate stars and gradient surface on resize
                STAR_COUNT = max(60, min(240, STAR_COUNT))
                stars[:] = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2)) for _ in range(STAR_COUNT)]
                GRADIENT_SURFACE = pygame.Surface((WIDTH, HEIGHT))
                for y in range(HEIGHT):
                    ratio = y / HEIGHT
                    r = int(DEEP_BLUE[0] + (SOFT_PURPLE[0] - DEEP_BLUE[0]) * ratio)
                    g = int(DEEP_BLUE[1] + (SOFT_PURPLE[1] - DEEP_BLUE[1]) * ratio)
                    b = int(DEEP_BLUE[2] + (SOFT_PURPLE[2] - DEEP_BLUE[2]) * ratio)
                    pygame.draw.line(GRADIENT_SURFACE, (r, g, b), (0, y), (WIDTH, y))
                # recreate UI objects to match new sizes
                if state == 'menu':
                    menu = MainMenu()
                elif state == 'shop':
                    shop = Shop()
                elif state == 'game':
                    game = Game()
            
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
            
            elif state == 'shop' and shop is not None:
                result = shop.handle_event(event)
                if result == 'menu':
                    menu = MainMenu()
                    state = 'menu'
            
            elif state == 'game' and game is not None:
                result = game.handle_event(event)
                if result == 'menu':
                    menu = MainMenu()
                    state = 'menu'
        
        if state == 'menu':
            menu.update()
        elif state == 'shop' and shop is not None:
            shop.update()
        elif state == 'game' and game is not None:
            game.update()
        
        if state == 'menu':
            menu.draw()
        elif state == 'shop' and shop is not None:
            shop.draw()
        elif state == 'game' and game is not None:
            game.draw()
        
        pygame.display.flip()

    pygame.quit()

# Pygbag требует asyncio.run для веба
if __name__ == "__main__":
    asyncio.run(main())
