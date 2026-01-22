try:
    import pygame
except ImportError:
    print("Модуль pygame не установлен!")
    print("Установите его командой: pip install pygame")
    import sys
    sys.exit(1)

import random
import math

# Цвета
SKY_BLUE = (135, 206, 250)
GRASS_GREEN = (124, 252, 0)
PLATFORM_BROWN = (139, 69, 19)
PLAYER_PINK = (255, 182, 193)
COIN_GOLD = (255, 215, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)

class JumperPlayer(pygame.sprite.Sprite):
    def __init__(self, x, y, width):
        super().__init__()
        self.size = 40
        self.screen_width = width
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(self.image, PLAYER_PINK, (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, WHITE, (self.size//2, self.size//2), self.size//3)
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.vel_y = 0
        self.vel_x = 0
        self.on_ground = False
        self.jump_power = -18  # УВЕЛИЧЕНО: Прыжок выше
        self.gravity = 0.8
        self.max_speed = 8

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        
        # Движение влево-вправо
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -self.max_speed
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = self.max_speed
        else:
            self.vel_x *= 0.8  # Плавное замедление
        
        # Прыжок
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vel_y = self.jump_power
            self.on_ground = False
        
        # Применяем гравитацию
        self.vel_y += self.gravity
        
        # Обновляем позицию
        self.rect.x += int(self.vel_x)
        self.rect.y += int(self.vel_y)
        
        # Ограничение по бокам экрана
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > self.screen_width:
            self.rect.right = self.screen_width
        
        # Проверка столкновений с платформами
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                # Если падаем сверху
                if self.vel_y > 0 and self.rect.bottom <= platform.rect.top + 15:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True

class JumperPlatform(pygame.sprite.Sprite):
    def __init__(self, x, y, width, moving=False):
        super().__init__()
        self.width = width
        self.height = 20
        self.image = pygame.Surface((width, self.height))
        self.image.fill(PLATFORM_BROWN)
        pygame.draw.rect(self.image, (100, 50, 10), (0, 0, width, self.height), 3)
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.moving = moving
        if moving:
            self.vel_x = random.choice([-2, 2])
            self.start_x = x
            self.range = 100

    def update(self):
        if self.moving:
            self.rect.x += self.vel_x
            if abs(self.rect.x - self.start_x) > self.range:
                self.vel_x *= -1

class JumperCoin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.size = 25
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COIN_GOLD, (self.size//2, self.size//2), self.size//2)
        pygame.draw.circle(self.image, (255, 255, 150), (self.size//2, self.size//2), self.size//3)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.float_offset = random.uniform(0, math.pi * 2)

    def update(self):
        self.float_offset += 0.1
        self.rect.y += math.sin(self.float_offset) * 0.5

class JumperGame:
    def __init__(self, width, height, screen, save_data):
        self.WIDTH = width
        self.HEIGHT = height
        self.screen = screen
        self.save_data = save_data
        
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        
        # ИЗМЕНЕНО: Сначала создаем стартовую платформу
        self.start_platform = JumperPlatform(width//2 - 100, height - 150, 200)
        self.platforms.add(self.start_platform)
        self.all_sprites.add(self.start_platform)
        
        # Затем создаем игрока НА этой платформе
        self.player = JumperPlayer(width//2, height - 150 - 40, width)
        self.all_sprites.add(self.player)
        
        # Создаем остальные платформы
        self.generate_platforms()
        
        self.score = 0
        self.coins_collected = 0
        self.camera_y = 0
        self.game_over = False
        
        self.font_large = pygame.font.Font(None, 72)
        self.font_small = pygame.font.Font(None, 36)

    def generate_platforms(self):
        # Земля убрана - теперь стартовая платформа
        
        # Генерируем платформы вверх от стартовой
        y = self.HEIGHT - 150 - 100  # Начинаем выше стартовой
        last_x = self.WIDTH // 2  # Запоминаем позицию последней платформы
        
        for i in range(25):
            # УЛУЧШЕНО: Платформы ближе друг к другу
            max_distance = 180  # Максимальное горизонтальное расстояние
            min_distance = 80   # Минимальное расстояние
            
            # Генерируем X так, чтобы до него можно было допрыгнуть
            if random.random() > 0.5:
                x = last_x + random.randint(min_distance, max_distance)
            else:
                x = last_x - random.randint(min_distance, max_distance)
            
            # Ограничиваем по краям экрана
            x = max(50, min(self.WIDTH - 200, x))
            
            width = random.randint(120, 180)  # Платформы чуть шире
            moving = random.random() > 0.75   # Меньше движущихся платформ
            
            platform = JumperPlatform(x, y, width, moving)
            self.platforms.add(platform)
            self.all_sprites.add(platform)
            
            # Добавляем монеты на каждую вторую платформу
            if i % 2 == 0:
                coin = JumperCoin(x + width // 2, y - 30)
                self.coins.add(coin)
                self.all_sprites.add(coin)
            
            last_x = x + width // 2  # Центр текущей платформы
            y -= random.randint(70, 100)  # ИЗМЕНЕНО: Вертикальное расстояние меньше

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.save_data.data['coins'] += self.coins_collected
                self.save_data.save()
                return 'menu'
            if event.key == pygame.K_r and self.game_over:
                # Полный рестарт
                self.__init__(self.WIDTH, self.HEIGHT, self.screen, self.save_data)
        return None

    def update(self):
        if self.game_over:
            return
        
        self.player.update(self.platforms)
        
        # Камера следует за игроком
        if self.player.rect.top < self.HEIGHT // 3:
            offset = self.HEIGHT // 3 - self.player.rect.top
            self.camera_y += offset
            self.player.rect.y += offset
            
            for sprite in self.all_sprites:
                if sprite != self.player:
                    sprite.rect.y += offset
            
            self.score = max(self.score, int(self.camera_y // 10))
            
            # Генерируем новые платформы сверху
            if self.camera_y % 100 < 5:
                self.generate_new_platform()
        
        # Обновляем платформы
        self.platforms.update()
        self.coins.update()
        
        # Сбор монет
        collected = pygame.sprite.spritecollide(self.player, self.coins, True)
        self.coins_collected += len(collected)
        
        # Проверка падения
        if self.player.rect.top > self.HEIGHT:
            self.game_over = True
            self.save_data.data['coins'] += self.coins_collected
            if self.score > self.save_data.data.get('jumper_high_score', 0):
                self.save_data.data['jumper_high_score'] = self.score
            self.save_data.save()
        
        # Удаляем платформы за экраном
        for platform in list(self.platforms):
            if platform.rect.top > self.HEIGHT + 100:
                platform.kill()

    def generate_new_platform(self):
        # УЛУЧШЕНО: Новые платформы тоже генерируются с учетом досягаемости
        existing_platforms = list(self.platforms)
        if existing_platforms:
            # Берем самую высокую платформу
            highest = min(existing_platforms, key=lambda p: p.rect.y)
            last_x = highest.rect.centerx
            
            # Генерируем близко к ней
            max_distance = 180
            min_distance = 80
            
            if random.random() > 0.5:
                x = last_x + random.randint(min_distance, max_distance)
            else:
                x = last_x - random.randint(min_distance, max_distance)
            
            x = max(50, min(self.WIDTH - 200, x))
        else:
            x = random.randint(50, self.WIDTH - 200)
        
        width = random.randint(120, 180)
        y = -50
        moving = random.random() > 0.7
        
        platform = JumperPlatform(x, y, width, moving)
        self.platforms.add(platform)
        self.all_sprites.add(platform)
        
        if random.random() > 0.5:
            coin = JumperCoin(x + width // 2, y - 30)
            self.coins.add(coin)
            self.all_sprites.add(coin)

    def draw(self):
        # Фон
        self.screen.fill(SKY_BLUE)
        
        # Рисуем все спрайты
        self.all_sprites.draw(self.screen)
        
        # Интерфейс
        score_text = self.font_small.render(f"Height: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        coins_text = self.font_small.render(f"💰 {self.coins_collected}", True, COIN_GOLD)
        self.screen.blit(coins_text, (20, 60))
        
        hint = self.font_small.render("WASD/Arrows - Move • SPACE - Jump • ESC - Menu", True, WHITE)
        hint_rect = hint.get_rect(center=(self.WIDTH // 2, self.HEIGHT - 30))
        self.screen.blit(hint, hint_rect)
        
        if self.game_over:
            overlay = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font_large.render("GAME OVER", True, RED)
            game_over_rect = game_over_text.get_rect(center=(self.WIDTH//2, self.HEIGHT//2 - 100))
            self.screen.blit(game_over_text, game_over_rect)
            
            final_score = self.font_small.render(f"Final Height: {self.score}", True, WHITE)
            final_rect = final_score.get_rect(center=(self.WIDTH//2, self.HEIGHT//2 - 30))
            self.screen.blit(final_score, final_rect)
            
            high_score = self.save_data.data.get('jumper_high_score', 0)
            high_text = self.font_small.render(f"Best: {high_score}", True, COIN_GOLD)
            high_rect = high_text.get_rect(center=(self.WIDTH//2, self.HEIGHT//2 + 20))
            self.screen.blit(high_text, high_rect)
            
            restart_text = self.font_small.render("Press R to restart • ESC for menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(self.WIDTH//2, self.HEIGHT//2 + 80))
            self.screen.blit(restart_text, restart_rect)
