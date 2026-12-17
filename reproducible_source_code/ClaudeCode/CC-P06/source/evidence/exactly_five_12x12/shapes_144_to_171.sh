#!/bin/bash
# Non-square shapes with 144 <= mn <= 171 and gcd(m+1,n+1) >= 4, both sweep directions, threshold 5.
cd "$(dirname "$0")"
while read a b; do ./run.sh $a $b 5; ./run.sh $b $a 5; done <<X
51 3
55 3
39 4
29 5
27 6
23 7
15 11
19 9
X
