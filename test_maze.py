"""Тесты для генерации и решения лабиринтов."""

import unittest

from maze import generate_maze, bfs_solve, DSU


class TestDSU(unittest.TestCase):
    def test_union_find(self):
        dsu = DSU(5)
        self.assertTrue(dsu.union(0, 1))
        self.assertTrue(dsu.union(2, 3))
        self.assertFalse(dsu.union(0, 1))
        self.assertTrue(dsu.union(1, 2))
        self.assertEqual(dsu.find(0), dsu.find(3))


class TestGenerate(unittest.TestCase):
    def test_dimensions(self):
        grid = generate_maze(5, 4, seed=1)
        self.assertEqual(len(grid), 2 * 4 + 1)
        self.assertEqual(len(grid[0]), 2 * 5 + 1)

    def test_passages_open(self):
        grid = generate_maze(5, 5, seed=2)
        # Все "комнаты" в нечётных координатах должны быть проходами
        for cy in range(5):
            for cx in range(5):
                self.assertEqual(grid[2 * cy + 1][2 * cx + 1], 0)

    def test_borders_walls(self):
        grid = generate_maze(6, 6, seed=3)
        self.assertTrue(all(x == 1 for x in grid[0]))
        self.assertTrue(all(x == 1 for x in grid[-1]))
        self.assertTrue(all(row[0] == 1 and row[-1] == 1 for row in grid))

    def test_connectivity(self):
        """Сгенерированный лабиринт связен: из (1,1) достижима любая комната."""
        w, h = 7, 7
        grid = generate_maze(w, h, seed=4)
        start = (1, 1)
        path_to_end = bfs_solve(grid, start, (2 * h - 1, 2 * w - 1))
        self.assertIsNotNone(path_to_end)

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            generate_maze(0, 5)
        with self.assertRaises(ValueError):
            generate_maze(5, 0)

    def test_deterministic_with_seed(self):
        g1 = generate_maze(6, 6, seed=42)
        g2 = generate_maze(6, 6, seed=42)
        self.assertEqual(g1, g2)


class TestSolve(unittest.TestCase):
    def test_simple_path(self):
        grid = generate_maze(5, 5, seed=10)
        path = bfs_solve(grid)
        self.assertIsNotNone(path)
        # Путь начинается в (1,1) и заканчивается в (9,9)
        self.assertEqual(path[0], (1, 1))
        self.assertEqual(path[-1], (9, 9))
        # Каждый следующий шаг — сосед по стороне
        for (r1, c1), (r2, c2) in zip(path, path[1:]):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)

    def test_no_path(self):
        grid = [
            [1, 1, 1],
            [1, 0, 1],
            [1, 1, 1],
        ]
        with self.assertRaises(ValueError):
            bfs_solve(grid, start=(1, 1), goal=(0, 0))

    def test_start_on_wall(self):
        grid = [
            [1, 0, 1],
            [0, 0, 0],
            [1, 0, 1],
        ]
        with self.assertRaises(ValueError):
            bfs_solve(grid, start=(0, 0), goal=(1, 1))


if __name__ == "__main__":
    unittest.main()