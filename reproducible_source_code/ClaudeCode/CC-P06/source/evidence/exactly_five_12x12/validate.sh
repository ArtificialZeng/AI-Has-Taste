#!/bin/bash
# Compare xsearch.c (threshold 2) with brute-force enumeration of all loops. About 8 minutes; 6x6 needs up to about 7 GB of memory.
cd "$(dirname "$0")"; c++ -O3 -o brute brute.cpp
while read r c; do ./brute $r $c; ./run.sh $r $c 2; done <<X
2 2
3 3
5 2
8 2
4 4
7 3
11 3
5 5
9 4
6 6
X
