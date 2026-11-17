// Advent of Code solution template.
// Build: g++ -O2 -std=c++17 solution.cpp -o sol
// Run:   ./sol input.txt
#include <bits/stdc++.h>
using namespace std;

using ll = long long;

static vector<string> read_lines(const string& path) {
    ifstream in(path);
    vector<string> lines;
    string line;
    while (getline(in, line)) lines.push_back(line);
    return lines;
}

ll part1(const vector<string>& data) {
    return 0;
}

ll part2(const vector<string>& data) {
    return 0;
}

int main(int argc, char** argv) {
    string path = argc > 1 ? argv[1] : "input.txt";
    auto data = read_lines(path);
    cout << "Part 1: " << part1(data) << "\n";
    cout << "Part 2: " << part2(data) << "\n";
    return 0;
}
