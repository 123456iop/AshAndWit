import os
import pygame


def recolor_green_to_red(surface: pygame.Surface) -> pygame.Surface:
    """Меняет зелёную кожу орка на красную, сохраняя тени и обводку."""
    new_surf = surface.copy()
    width, height = new_surf.get_size()

    new_surf.lock()
    for x in range(width):
        for y in range(height):
            r, g, b, a = new_surf.get_at((x, y))
            # Если пиксель непрозрачный и зелёный канал доминирует над красным и синим
            if a > 0 and g > r + 10 and g > b + 10:
                new_r = min(255, int(g * 1.15))
                new_g = int(r * 0.65)
                new_b = int(b * 0.65)
                new_surf.set_at((x, y), (new_r, new_g, new_b, a))
    new_surf.unlock()
    return new_surf


def load_orc_sprite(path: str, scale: int = 2, make_red: bool = True) -> pygame.Surface:
    """Загружает спрайт орка или создаёт заглушку, если файл не найден."""
    if os.path.exists(path):
        image = pygame.image.load(path).convert_alpha()
        if make_red:
            image = recolor_green_to_red(image)
        w, h = image.get_size()
        return pygame.transform.scale(image, (w * scale, h * scale))

    # Заглушка (если файл orc.png ещё не добавлен в assets)
    surf = pygame.Surface((32 * scale, 48 * scale), pygame.SRCALPHA)
    color = (195, 65, 55) if make_red else (75, 165, 75)
    pygame.draw.rect(surf, color, (4 * scale, 8 * scale, 24 * scale, 38 * scale), border_radius=6)
    pygame.draw.rect(surf, (255, 220, 180), (10 * scale, 14 * scale, 12 * scale, 6 * scale))
    return surf
