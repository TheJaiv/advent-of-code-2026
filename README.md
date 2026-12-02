# Advent of Code 2026

My solutions for [Advent of Code 2026](https://adventofcode.com/2026) (12 days, Dec 1-12).
Each day is solved in **Python first**, then re-implemented in **C++** where it is worth it.

## Progress

| Day | Part 1 | Part 2 | Python | C++ | Notes |
|----:|:------:|:------:|:------:|:---:|-------|
| 01 | ⭐ | ⭐ |  | ✅ | C++ solutions in `2026/day01/` |
| 02 | ⭐ | ⭐ |  | ✅ | C++ solutions in `2026/day02/` |
| 03 |  |  |  |  |  |
| 04 |  |  |  |  |  |
| 05 |  |  |  |  |  |
| 06 |  |  |  |  |  |
| 07 |  |  |  |  |  |
| 08 |  |  |  |  |  |
| 09 |  |  |  |  |  |
| 10 |  |  |  |  |  |
| 11 |  |  |  |  |  |
| 12 |  |  |  |  |  |

**Stars this year: 4 / 24**

## Past years (practice)

| Year | Stars |
|-----:|------:|
| 2025 |  |

## Layout

```
2026/
  day01/
    solution.py     # Python solution
    solution.cpp    # C++ solution (optional)
    input.txt       # puzzle input (gitignored)
    example.txt     # example from the puzzle text
    NOTES.md        # approach, complexity, what I learned
templates/          # copied by new_day.sh
new_day.sh          # creates the next day folder
```

## Usage

```bash
./new_day.sh 1                      # create 2026/day01 from templates
cd 2026/day01
python3 solution.py example.txt     # test on the example
python3 solution.py input.txt       # run on the real input
g++ -O2 -std=c++17 solution.cpp -o sol && ./sol input.txt
```

## Rules I follow

- Read the whole puzzle, write the model in `NOTES.md` before coding.
- Test on the example first, then the real input.
- After solving, read other approaches (r/adventofcode) and note one thing I learned.
- Puzzle inputs are not committed, per the AoC request.
