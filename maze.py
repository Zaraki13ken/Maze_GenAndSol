"""Модуль генерации и решения лабиринтов.
Генерация: алгоритм Крускала.
Решение: поиск в ширину (BFS) — кратчайший путь.
"""

import random
from collections import deque
from typing import List, Tuple, Optional, Dict

Grid = List[List[int]]
Point = Tuple[int, int]


class DSU:
    """Система непересекающихся множеств (Union-Find) с эвристиками."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        """Находит корень множества с сжатием путей."""
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        """Объединяет два множества. Возвращает False, если уже в одном."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def generate_maze(width: int, height: int, seed: Optional[int] = None) -> Grid:
    """Генерирует лабиринт алгоритмом Крускала."""
    if width < 1 or height < 1:
        raise ValueError("Размеры лабиринта должны быть >= 1")

    if seed is not None:
        random.seed(seed)

    rows, cols = 2 * height + 1, 2 * width + 1
    grid: Grid = [[1] * cols for _ in range(rows)]

    # Открываем все "комнаты" в нечётных координатах
    for cy in range(height):
        for cx in range(width):
            grid[2 * cy + 1][2 * cx + 1] = 0

    # Список всех внутренних стен между соседними комнатами
    edges = []
    for cy in range(height):
        for cx in range(width):
            cell_id = cy * width + cx
            if cx + 1 < width:  # стена справа
                edges.append((cell_id, cell_id + 1, 2 * cy + 1, 2 * cx + 2))
            if cy + 1 < height:  # стена снизу
                edges.append((cell_id, cell_id + width, 2 * cy + 2, 2 * cx + 1))

    random.shuffle(edges)

    dsu = DSU(width * height)
    for c1, c2, wall_y, wall_x in edges:
        if dsu.union(c1, c2):
            # Если комнаты в разных множествах — сносим стену
            grid[wall_y][wall_x] = 0

    return grid


def bfs_solve(grid: Grid,
              start: Optional[Point] = None,
              goal: Optional[Point] = None) -> Optional[List[Point]]:
    """Находит кратчайший путь в лабиринте поиском в ширину."""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if rows < 3 or cols < 3:
        raise ValueError(f"Лабиринт слишком маленький: {rows}x{cols}, нужно минимум 3x3")

    if start is None:
        start = (1, 1)
    if goal is None:
        goal = (rows - 2, cols - 2)

    def _check(p: Point, name: str) -> None:
        r, c = p
        if not (0 <= r < rows and 0 <= c < cols):
            raise ValueError(f"{name} вне лабиринта: {p}")
        if grid[r][c] != 0:
            raise ValueError(f"{name} стоит на стене: {p}")

    _check(start, "start")
    _check(goal, "goal")

    queue: deque[Point] = deque([start])
    visited: Dict[Point, Optional[Point]] = {start: None}

    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            path: List[Point] = []
            cur: Optional[Point] = goal
            while cur is not None:
                path.append(cur)
                cur = visited[cur]
            path.reverse()
            return path

        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                if (nr, nc) not in visited:
                    visited[(nr, nc)] = (r, c)
                    queue.append((nr, nc))

    return None