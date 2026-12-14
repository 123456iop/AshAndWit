import pygame
from typing import TYPE_CHECKING # что бы не было цикличного импортирования файла в файл 
from src.settings import WIDTH, HEIGHT, GRID_COLOR, SHADOW_COLOR

if TYPE_CHECKING:
    from main import Player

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

    def custom_draw(self, target: "Player"):
        # Плавное следование камеры за игроком
        target_offset_x = target.rect.centerx - WIDTH // 2
        target_offset_y = target.rect.centery - HEIGHT // 2
        self.offset.x += (target_offset_x - self.offset.x) * 0.1
        self.offset.y += (target_offset_y - self.offset.y) * 0.1

        self.draw_floor_grid()

        # ГЛАВНОЕ ПРАВИЛО 2.5D: сортируем все спрайты по нижней границе хитбокса
        sorted_sprites = sorted(self.sprites(), key=lambda s: s.hitbox.bottom)

        for sprite in sorted_sprites:
            # Рисуем тень под персонажем (проверяем наличие признака игрока или класса)
            if hasattr(sprite, "handle_input"):
                shadow_rect = pygame.Rect(0, 0, sprite.hitbox.width + 10, 14)
                shadow_rect.center = sprite.hitbox.midbottom - self.offset
                pygame.draw.ellipse(self.display_surface, SHADOW_COLOR, shadow_rect)

            offset_pos = sprite.rect.topleft - self.offset
            self.display_surface.blit(sprite.image, offset_pos)
            pygame.draw.rect(self.display_surface, "red", sprite.hitbox.move(-self.offset), 2)