#!/usr/bin/env python3
"""Advent of Code solution template.

Usage:
    python3 solution.py example.txt
    python3 solution.py input.txt
"""
import sys


def parse(text: str):
    # Adjust to the puzzle's input format.
    return text.strip().splitlines()


def part1(data) -> int:
    return 0


def part2(data) -> int:
    return 0


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(path) as f:
        data = parse(f.read())
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))


if __name__ == "__main__":
    main()
