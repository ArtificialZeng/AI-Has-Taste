#!/bin/sh
# Rebuild both counts in a separate working directory. Run from the supplement.
set -eu
cd "$(dirname "$0")"
source_dir=$(pwd)
work=$(mktemp -d "${TMPDIR:-/tmp}/weak-12.XXXXXXXX")
echo "Recomputing in $work"
cp *.cpp *.py subset.inc "$work/"
cp -R examples "$work/"
cd "$work"
python3 -c 'import sys, pysat; assert __debug__ and sys.version_info >= (3,9)'
python3 verify.py > rows.log
python3 crosscheck.py > verified.log
python3 diffsets.py 12 10 3 > candidates.log
test -f sets-12-3-10.txt && test ! -s sets-12-3-10.txt || exit 1
cmp candidates.log "$source_dir/logs/candidates.log"
"${CXX:-clang++}" -std=c++17 -O3 survey.cpp -o survey
./survey sets-12-3-5.txt sets-12-3-6.txt > survey.log 2> progress.log
for file in examples/example-12-*.txt; do cmp "$file" "${file#examples/}"; done
python3 audit.py > audit.log
python3 compare.py survey.log audit.log > comparison.log
for file in rows.log verified.log survey.log audit.log comparison.log; do
    cmp "$file" "$source_dir/logs/$file"
done
cat comparison.log
