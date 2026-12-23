"""Сохранение и загрузка лабиринта в виде изображения."""

from typing import List, Optional, Tuple

from PIL import Image, ImageDraw
from math import gcd

Grid = List[List[int]]
Point = Tuple[int, int]

WALL_COLOR = (30, 30, 30)
PASS_COLOR = (245, 245, 245)
PATH_COLOR = (220, 60, 60)
START_COLOR = (60, 180, 75)
GOAL_COLOR = (50, 100, 220)


def save_maze_image(grid: Grid, path: str,
                    cell_size: int = 12,
                    solution: Optional[List[Point]] = None) -> None:
    """Сохраняет лабиринт как PNG/JPG."""
    rows, cols = len(grid), len(grid[0])
    img = Image.new("RGB", (cols * cell_size, rows * cell_size), PASS_COLOR)
    draw = ImageDraw.Draw(img)

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                draw.rectangle(
                    [c * cell_size, r * cell_size,
                     (c + 1) * cell_size - 1, (r + 1) * cell_size - 1],
                    fill=WALL_COLOR,
                )

    if solution:
        for (r, c) in solution:
            draw.rectangle(
                [c * cell_size, r * cell_size,
                 (c + 1) * cell_size - 1, (r + 1) * cell_size - 1],
                fill=PATH_COLOR,
            )
        sr, sc = solution[0]
        gr, gc = solution[-1]
        draw.rectangle([sc * cell_size, sr * cell_size,
                        (sc + 1) * cell_size - 1, (sr + 1) * cell_size - 1],
                       fill=START_COLOR)
        draw.rectangle([gc * cell_size, gr * cell_size,
                        (gc + 1) * cell_size - 1, (gr + 1) * cell_size - 1],
                       fill=GOAL_COLOR)

    img.save(path)


def _detect_scale(img: Image.Image) -> int:
    """Автоопределение масштаба клеток по изображению.

    Анализирует горизонтальные и вертикальные переходы цвета
    и берёт их наибольший общий делитель.
    """
    w, h = img.size
    if w < 2 or h < 2:
        return 1

    pixels = img.load()

    # Собираем расстояния между сменами цвета по строке y=0
    row_changes = []
    last = pixels[0, 0]
    run = 1
    for x in range(1, w):
        cur = pixels[x, 0]
        if cur == last:
            run += 1
        else:
            row_changes.append(run)
            run = 1
            last = cur
    row_changes.append(run)

    # По столбцу x=0
    col_changes = []
    last = pixels[0, 0]
    run = 1
    for y in range(1, h):
        cur = pixels[0, y]
        if cur == last:
            run += 1
        else:
            col_changes.append(run)
            run = 1
            last = cur
    col_changes.append(run)

    # Если все переходы имеют общий делитель > 1 — это масштаб
    all_runs = [r for r in row_changes + col_changes if r > 1]
    if not all_runs:
        return 1

    g = all_runs[0]
    for r in all_runs[1:]:
        g = gcd(g, r)
        if g == 1:
            return 1
    return max(1, g)


def _is_wall(pixel: Tuple[int, int, int], threshold: int = 128) -> bool:
    """Определяет, является ли пиксель стеной.

    Стена — тёмный и серый пиксель. Цветные пиксели (путь, старт, финиш)
    считаются проходами, даже если они тёмные.
    """
    r, g, b = pixel
    brightness = (r + g + b) / 3
    saturation = max(r, g, b) - min(r, g, b)
    # Тёмный и серый (низкая насыщенность) → стена
    return brightness < threshold and saturation < 40


def load_maze_image(path: str, threshold: int = 128,
                    scale: Optional[int] = None) -> Grid:
    """Загружает лабиринт из изображения (в т.ч. с нанесённым маршрутом)."""
    img = Image.open(path).convert("RGB")
    if scale is None:
        scale = _detect_scale(img)
    if scale > 1:
        img = img.resize((img.width // scale, img.height // scale),
                         Image.NEAREST)

    w, h = img.size
    if w == 0 or h == 0:
        raise ValueError("Пустое изображение")

    pixels = img.load()
    grid: Grid = []
    for y in range(h):
        row = []
        for x in range(w):
            row.append(1 if _is_wall(pixels[x, y], threshold) else 0)
        grid.append(row)
    return grid