#!/bin/bash
# The 12x12 search with the referee's program, split into 120 jobs on 12 processes (17 minutes on an Apple M3 Pro).
cd "$(dirname "$0")"; cc -O3 -w -o msearch4 ../referee/msearch4.c; mkdir -p jobs
seq 0 119 | xargs -P 12 -I{} sh -c './msearch4 12 12 4 45 120 {} > jobs/{}.out || echo "JOB {} FAILED"'
for j in $(seq 0 119); do cat jobs/$j.out; done > referee_search_rerun.log
echo "jobs ended: $(grep -c '^END$' referee_search_rerun.log)/120"
