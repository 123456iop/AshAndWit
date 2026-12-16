import pygame
from src.settings import *
from src.utils import load_orc_sprite
from src.camera import Camera25D
from src.utils import moa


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
        self.animations = moa(
            assets_dir="assets",
            cols=6,
            rows=4,
            scale=SPRITE_SCALE,
            make_red=True,
        )
        self.row = 0
        self.frame_idx = 0
        self.anim_timer = 0.0
        self.frame_duration = 0.11

        self.hb_height_ratio = globals().get("PLAYER_HB_HEIGHT", 0.72)
        self.hb_offset_y = globals().get("PLAYER_HB_OFFSET_Y", -12)

        self.image = self.animations[self.row][self.frame_idx]
        self.rect = self.image.get_rect(center=(x, y))

        # Хитбокс по ширине уже кадра, но поднят на тело и голову орка
        hb_w = int(self.rect.width * PLAYER_HB_WIDTH)
        hb_h = int(self.rect.height * self.hb_height_ratio)
        self.hitbox = pygame.Rect(0, 0, hb_w, hb_h)
        self.hitbox.center = (
            self.rect.centerx,
            self.rect.centery + self.hb_offset_y,
        )
        self.pos = pygame.math.Vector2(self.hitbox.center)
        self.obstacles = obstacles

    def _sync_rect_to_hitbox(self):
        self.rect.center = (
            self.hitbox.centerx,
            self.hitbox.centery - self.hb_offset_y,
        )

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

    def animate(self, direction: pygame.math.Vector2, speed_factor: float, dt: float):
        is_moving = direction.length() > 0

        if is_moving:
            if abs(direction.y) >= abs(direction.x):
                self.row = 0 if direction.y > 0 else 1
            else:
                self.row = 2 if direction.x < 0 else 3

            self.anim_timer += dt * speed_factor
            if self.anim_timer >= self.frame_duration:
                self.anim_timer %= self.frame_duration
                self.frame_idx = (self.frame_idx + 1) % len(self.animations[self.row])
        else:
            self.frame_idx = 0
            self.anim_timer = 0.0

        self.image = self.animations[self.row][self.frame_idx]
        self._sync_rect_to_hitbox()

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

        self._sync_rect_to_hitbox()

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

        current_speed = PLAYER_SPEED * speed_factor

        self.move_and_collide(direction, current_speed, dt)
        self.animate(direction, speed_factor, dt)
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
