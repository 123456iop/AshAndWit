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

def slsh( # режет файлы пнг на спрайты
        path: str,
        cols: int = 6,
        rows: int = 4,
        scale: int = 2,
        make_red: bool = False,
) -> list[list[pygame.Surface]] | None:
  # режем пнг файлы спрайтов на отдельные картинки. если пнг нет, то тогда возвращает None
    if not os.path.exists(path):
        return None

    sheet = pygame.image.load(path).convert_alpha()
    if make_red:
        sheet = recolor_green_to_red(sheet)

    sheet_w, sheet_h = sheet.get_size()
    frame_w = sheet_w // cols
    frame_h = sheet_h // rows

    grid: list[list[pygame.Surface]] = []
    for r in range(rows):
        row_frames: list[pygame.Surface] = []
        for c in range(cols):
            rect = pygame.Rect(c * frame_w, r * frame_h, frame_w, frame_h)
            frame = sheet.subsurface(rect).copy()
            if scale != 1:
                frame = pygame.transform.scale(frame, (frame_w * scale, frame_h * scale))
            row_frames.append(frame)
        grid.append(row_frames)
    return grid

def moa( #метод анимации орков 
        assets_dir: str = "assets",
        cols: int = 6,
        rows: int = 4,
        scale: int = 2,
        make_red: bool = True,
        # with_weapon: bool = True, ## закомментил пока, что бы не ломало игру. сделаем поэтапно кажду анимку, что бы не было всё навалено в кучу
        # with_shadow: bool = True, 
) -> list[list[pygame.Surface]]:
    # собирает анимированные кадры. если нет слоёв, то юзает основной пнг орков orc1_walk_full.png. если ничего нет, то ебашит заглушки 
    shadow_grid = slsh(os.path.join(assets_dir, "orc1_walk_shadow.png"), cols, rows, scale, False) # if with_shadow else None
    body_grid = slsh(os.path.join(assets_dir, "orc1_walk_body.png"), cols, rows, scale, make_red)
    head_grid = slsh(os.path.join(assets_dir, "orc1_walk_head.png"), cols, rows, scale, make_red)
    sword_back_grid = slsh(os.path.join(assets_dir, "orc1_walk_sword_back.png"), cols, rows, scale, False) # if with_weapon else None
    sword_front_grid = slsh(os.path.join(assets_dir, "orc1_rwalk_sword_front.png"), cols, rows, scale, False) # if with_weapon else None

    if body_grid and head_grid:
        w = body_grid[0][0].get_width()
        h = body_grid[0][0].get_height()
        result: list[list[pygame.Surface]] = []
        for r in range(rows):
            row_frames: list[pygame.Surface] = []
            for c in range(cols):
                combined = pygame.Surface((w, h), pygame.SRCALPHA)
                for layer in (shadow_grid, sword_back_grid, body_grid, head_grid, sword_front_grid):
                    if layer is not None:
                        combined.blit(layer[r][c], (0, 0))
                row_frames.append(combined)
            result.append(row_frames)
        return result

    full_grid = slsh(os.path.join(assets_dir, "orc1_walk_full.png"), cols, rows, scale, make_red)
    if full_grid:
        return full_grid