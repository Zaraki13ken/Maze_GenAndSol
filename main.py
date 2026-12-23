"""CLI утилита для генерации и решения лабиринтов."""

import argparse
import sys
from typing import List, Optional

from maze import generate_maze, bfs_solve
from file_io import save_maze_text, load_maze_text
from image_io import save_maze_image, load_maze_image

Grid = List[List[int]]


def _print_maze(grid: Grid, solution: Optional[List[tuple]] = None) -> None:
    """Печатает лабиринт в консоль."""
    sol_set = set(solution) if solution else set()
    start = solution[0] if solution else None
    goal = solution[-1] if solution else None

    for r, row in enumerate(grid):
        line = []
        for c, val in enumerate(row):
            if (r, c) == start:
                line.append("S")
            elif (r, c) == goal:
                line.append("E")
            elif (r, c) in sol_set:
                line.append("*")
            elif val == 1:
                line.append("#")
            else:
                line.append(".")
        print("".join(line))


def main() -> None:
    """Точка входа программы."""
    parser = argparse.ArgumentParser(
        description="Генерация и решение лабиринтов (Kruskal + BFS).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Примеры:\n"
            "  python main.py generate --width 10 --height 8 --output-text maze.txt --output-image maze.png\n"
            "  python main.py solve --input-text maze.txt --output-image solved.png\n"
            "  python main.py solve --input-image maze.png --output-image solved.png\n"
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- generate ---
    p_gen = sub.add_parser("generate", help="Сгенерировать лабиринт")
    p_gen.add_argument("--width", type=int, required=True)
    p_gen.add_argument("--height", type=int, required=True)
    p_gen.add_argument("--seed", type=int, default=None)
    p_gen.add_argument("--output-text")
    p_gen.add_argument("--output-image")
    p_gen.add_argument("--cell-size", type=int, default=12)

    # --- solve ---
    p_sol = sub.add_parser("solve", help="Решить лабиринт")
    p_sol.add_argument("--input-text")
    p_sol.add_argument("--input-image")
    p_sol.add_argument("--scale", type=int, default=None)
    p_sol.add_argument("--output-text")
    p_sol.add_argument("--output-image")
    p_sol.add_argument("--cell-size", type=int, default=12)

    args = parser.parse_args()

    if args.command == "generate":
        try:
            grid = generate_maze(args.width, args.height, seed=args.seed)
        except ValueError as exc:
            print(f"Ошибка: {exc}", file=sys.stderr)
            sys.exit(1)

        print(f"Сгенерирован лабиринт {args.width}x{args.height} "
              f"({len(grid)}x{len(grid[0])} ячеек сетки)")
        _print_maze(grid)

        if args.output_text:
            save_maze_text(grid, args.output_text)
            print(f"Текст сохранён: {args.output_text}")
        if args.output_image:
            save_maze_image(grid, args.output_image, cell_size=args.cell_size)
            print(f"Изображение сохранено: {args.output_image}")
        return

    # --- solve ---
    if args.input_text:
        try:
            grid = load_maze_text(args.input_text)
        except (OSError, ValueError) as exc:
            print(f"Ошибка загрузки текста: {exc}", file=sys.stderr)
            sys.exit(1)
    elif args.input_image:
        try:
            grid = load_maze_image(args.input_image, scale=args.scale)
        except (OSError, ValueError) as exc:
            print(f"Ошибка загрузки изображения: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Укажите --input-text или --input-image", file=sys.stderr)
        sys.exit(1)

    try:
        path = bfs_solve(grid)
    except ValueError as exc:
        print(f"Ошибка решения: {exc}", file=sys.stderr)
        sys.exit(1)

    if path is None:
        print("Путь не найден!")
        sys.exit(2)

    print(f"Найден путь длиной {len(path)} шагов")
    _print_maze(grid, path)

    if args.output_text:
        save_maze_text(grid, args.output_text)
        print(f"Сохранено в текст: {args.output_text}")
    if args.output_image:
        save_maze_image(grid, args.output_image,
                        cell_size=args.cell_size, solution=path)
        print(f"Сохранено изображение с решением: {args.output_image}")


if __name__ == "__main__":
    main()