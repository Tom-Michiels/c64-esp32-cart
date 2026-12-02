#!/bin/sh
# Nanosecond timing bench on the circuit in ../netlist.py (or the directory given as $1).
#   ./run_timing.sh [netlist dir] [number of random-delay runs]
# Runs all-maximum delays, all-minimum delays, then N runs with every chip
# at a random point between its minimum and maximum. Prints one RESULT line
# per run and a count of VIOLATION lines by kind.
cd "$(dirname "$0")"
SRC=${1:-..}
N=${2:-8}
mkdir -p build
# GAL_GRADE_A / GAL_GRADE_B: speed grades of U21 and U22 in ns (20, 15, 10 or 7); default 20 and 10
python3 gen_verilog.py "$SRC" > build/cart.v || exit 1
iverilog -g2012 -o build/tb.vvp models.v build/cart.v tb.v || exit 1
echo "GAL speed grades: U21 ${GAL_GRADE_A:-20} ns, U22 ${GAL_GRADE_B:-10} ns"
: > build/timing.log
run() { vvp -n build/tb.vvp +seed=$1 +corner=$2 >> build/timing.log 2>&1; }
run 1 1; run 1 0
i=1; while [ $i -le $N ]; do run $((i + 10)) 2; i=$((i + 1)); done
grep RESULT build/timing.log | cut -c1-400
echo "--- violations by kind"
grep VIOLATION build/timing.log | sed -E 's/ at [0-9.]+//; s/[0-9a-fxX]{5} -> [0-9a-fxX]{5} //; s/[0-9.]+ ns/N ns/g; s/address [0-9a-fxX]+ \(row latched [0-9a-fxX]+\) data [0-9a-fxX]+/.../; s/: stray write to [0-9a-fxX]+//; s/wrote [0-9a-fxX]+ to [0-9a-fxX]+, expected [0-9a-fxX]+ to [0-9a-fxX]+/wrote the wrong byte or address/; s/only N ns/too short/' | sort | uniq -c | sort -rn | cut -c1-160
V=$(grep -c VIOLATION build/timing.log)
echo "total violations: $V"
[ "$V" = 0 ]
