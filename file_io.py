"""Сохранение и загрузка лабиринта в текстовом формате."""

from typing import List

Grid = List[List[int]]


def save_maze_text(grid: Grid, path: str) -> None:
    """Сохраняет лабиринт в текстовый файл (0/1 по строкам)."""
    with open(path, "w", encoding="utf-8") as f:
        for row in grid:
            f.write("".join(str(x) for x in row) + "\n")


def load_maze_text(path: str) -> Grid:
    """Загружает лабиринт из текстового файла."""
    with open(path, "r", encoding="utf-8") as f:
        lines = [line.rstrip("\n") for line in f if line.strip()]

    if not lines:
        raise ValueError("Файл пуст")

    width = len(lines[0])
    grid: Grid = []
    for i, line in enumerate(lines):
        if len(line) != width:
            raise ValueError(f"Строка {i} имеет длину {len(line)}, ожидалось {width}")
        row = []
        for ch in line:
            if ch in ("#", "1"):
                row.append(1)
            else:
                row.append(0)
        grid.append(row)
    return grid