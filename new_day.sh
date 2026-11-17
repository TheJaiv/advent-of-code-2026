#!/usr/bin/env bash
# Create a new day folder from the templates.
# Usage: ./new_day.sh <day-number> [year]
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "usage: $0 <day-number> [year]" >&2
    exit 1
fi

day=$(printf "%02d" "$1")
year="${2:-2026}"
root="$(cd "$(dirname "$0")" && pwd)"
dir="$root/$year/day$day"

if [ -e "$dir" ]; then
    echo "$dir already exists" >&2
    exit 1
fi

mkdir -p "$dir"
cp "$root/templates/solution.py" "$dir/solution.py"
cp "$root/templates/solution.cpp" "$dir/solution.cpp"
sed -e "s/Day NN/Day $day/" -e "s#2026/day/N#$year/day/$1#" \
    "$root/templates/NOTES.md" > "$dir/NOTES.md"
touch "$dir/input.txt" "$dir/example.txt"

echo "Created $dir"
echo "Puzzle: https://adventofcode.com/$year/day/$1"
