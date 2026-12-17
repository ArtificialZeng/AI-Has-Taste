#!/bin/bash
# usage: run.sh R C P [split]   (R = long side = sweep direction)
cd "$(dirname "$0")"; d=$(python3 -I -c "from math import gcd;print(gcd($1+1,$2+1)-1)")
clang -O3 -mcpu=native -w -DR=$1 -DC=$2 -DDIM=$d -DP=$3 -o x_$1_$2_$3 xsearch.c 2>/dev/null ||
clang -O3 -w -DR=$1 -DC=$2 -DDIM=$d -DP=$3 -o x_$1_$2_$3 xsearch.c || exit 1
s=$(date +%s); ./x_$1_$2_$3 o_$1_$2_$3.txt $4 2>/dev/null || echo "FAILED $1 $2 rc=$?"; echo "   elapsed $(( $(date +%s)-s ))s"
