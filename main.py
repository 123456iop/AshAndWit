import pygame
from src.settings import *
from src.utils import load_orc_sprite


class Obstacle(pygame.sprite.Sprite):
    """Объект окружения (колонна, камень) с объёмом в 2.5D."""
    def __init__(self, x: int, y: int, width: int, height: int):
        super().__init__()
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        # Основное тело колонны
        pygame.draw.rect(self.image, PILLAR_COLOR, (0, 0, width, height), border_radius=6)
        # Светлая верхняя грань для эффекта 2.5D
        pygame.draw.rect(self.image, (120, 115, 128), (0, 0, width, 24), border_radius=6)

        self.rect = self.image.get_rect(topleft=(x, y))
        # Коллизия только у основания колонны (нижние 30% высоты)
        hitbox_h = int(height * 0.3)
        self.hitbox = pygame.Rect(x, y + height - hitbox_h, width, hitbox_h)


class Player(pygame.sprite.Sprite):
    """Управляемый Красный орк."""
    def __init__(self, x: int, y: int, obstacles: pygame.sprite.Group):
        super().__init__()
        self.image = load_orc_sprite("assets/orc.png", scale=SPRITE_SCALE, make_red=True)
        self.rect = self.image.get_rect(center=(x, y))

        # Хитбокс ног (уже и ниже, чем весь спрайт)
        self.hitbox = pygame.Rect(0, 0, self.rect.width * 0.5, self.rect.height * 0.25)
        self.hitbox.midbottom = self.rect.midbottom

        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.obstacles = obstacles

    def handle_input(self) -> pygame.math.Vector2:
        keys = pygame.key.get_pressed()
        direction = pygame.math.Vector2(0, 0)

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            direction.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            direction.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            direction.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            direction.x += 1

        if direction.length() > 0:
            direction = direction.normalize()
        return direction

    def move_and_collide(self, direction: pygame.math.Vector2, speed: float, dt: float):
        # Движение по X
        self.pos.x += direction.x * speed * dt
        self.hitbox.centerx = round(self.pos.x)
        for obs in self.obstacles:
            if self.hitbox.colliderect(obs.hitbox):
                if direction.x > 0:
                    self.hitbox.right = obs.hitbox.left
                elif direction.x < 0:
                    self.hitbox.left = obs.hitbox.right
                self.pos.x = self.hitbox.centerx

        # Движение по Y
        self.pos.y += direction.y * speed * dt
        self.hitbox.centery = round(self.pos.y)
        for obs in self.obstacles:
            if self.hitbox.colliderect(obs.hitbox):
                if direction.y > 0:
                    self.hitbox.bottom = obs.hitbox.top
                elif direction.y < 0:
                    self.hitbox.top = obs.hitbox.bottom
                self.pos.y = self.hitbox.centery

        # Синхронизируем визуальный спрайт с положением ног
        self.rect.midbottom = self.hitbox.midbottom

    def update(self, dt: float):
        keys = pygame.key.get_pressed()

        direction = self.handle_input()

        is_sprinting = keys[pygame.K_LSHIFT]
        is_crouching = keys[pygame.K_LCTRL]

        speed_factor = 1

        if is_sprinting:
            speed_factor = SPRINT_SCALE
        if is_crouching:
            speed_factor = CROUCHING_SCALE
        #Добавил изменение скорости персонажа
        current_speed = PLAYER_SPEED * speed_factor

        self.move_and_collide(direction, current_speed, dt)


class Camera25D(pygame.sprite.Group):
    """Камера с 2.5D Y-сортировкой и сеткой пола."""
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.math.Vector2()

    def draw_floor_grid(self):
        tile_size = 64
        start_x = -int(self.offset.x) % tile_size
        start_y = -int(self.offset.y) % tile_size

        for x in range(start_x, WIDTH, tile_size):
            pygame.draw.line(self.display_surface, GRID_COLOR, (x, 0), (x, HEIGHT))
        for y in range(start_y, HEIGHT, tile_size):
            pygame.draw.line(self.display_surface, GRID_COLOR, (0, y), (WIDTH, y))

    def custom_draw(self, target: Player):
        # Плавное следование камеры за игроком
        target_offset_x = target.rect.centerx - WIDTH // 2
        target_offset_y = target.rect.centery - HEIGHT // 2
        self.offset.x += (target_offset_x - self.offset.x) * 0.1
        self.offset.y += (target_offset_y - self.offset.y) * 0.1

        self.draw_floor_grid()

        # ГЛАВНОЕ ПРАВИЛО 2.5D: сортируем все спрайты по нижней границе хитбокса
        sorted_sprites = sorted(self.sprites(), key=lambda s: s.hitbox.bottom)

        for sprite in sorted_sprites:
            # Рисуем тень под персонажем
            if isinstance(sprite, Player):
                shadow_rect = pygame.Rect(0, 0, sprite.hitbox.width + 10, 14)
                shadow_rect.center = sprite.hitbox.midbottom - self.offset
                pygame.draw.ellipse(self.display_surface, SHADOW_COLOR, shadow_rect)

            offset_pos = sprite.rect.topleft - self.offset
            self.display_surface.blit(sprite.image, offset_pos)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    all_sprites = Camera25D()
    obstacles = pygame.sprite.Group()

    # Расставляем несколько колонн в шахте для проверки перекрытия
    pillar_coords = [(450, 250), (750, 250), (450, 520), (750, 520), (600, 380)]
    for x, y in pillar_coords:
        pillar = Obstacle(x, y, width=64, height=110)
        all_sprites.add(pillar)
        obstacles.add(pillar)

    player = Player(600, 200, obstacles)
    all_sprites.add(player)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        all_sprites.update(dt)

        screen.fill(BG_COLOR)
        all_sprites.custom_draw(player)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
