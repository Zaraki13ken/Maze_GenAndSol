"""Сохранение и загрузка лабиринта в виде изображения."""

from typing import List, Optional, Tuple

from PIL import Image, ImageDraw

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
    """Сохраняет лабиринт как PNG/JPG (масштабируя каждый пиксель в cell_size)."""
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

    Смотрит на блок однородных пикселей в левом верхнем углу
    (обычно это стена), считает его ширину и высоту.
    """
    w, h = img.size
    if w == 0 or h == 0:
        return 1

    pixels = img.load()
    first = pixels[0, 0]

    # Размер по горизонтали
    scale_x = 1
    while scale_x < w and pixels[scale_x, 0] == first:
        scale_x += 1

    # Размер по вертикали
    scale_y = 1
    while scale_y < h and pixels[0, scale_y] == first:
        scale_y += 1

    return min(scale_x, scale_y)


def load_maze_image(path: str, threshold: int = 128,
                    scale: Optional[int] = None) -> Grid:
    """Загружает лабиринт из изображения.
    Тёмные пиксели считаются стенами, светлые — проходами.
    """
    img = Image.open(path).convert("L")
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
            row.append(1 if pixels[x, y] < threshold else 0)
        grid.append(row)
    return grid