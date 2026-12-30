#!/bin/sh
# L1 lockstep over the corpus (every package in ../corpus, the user's own firmware files):
# <guest ms> (default 3000), logs/l1-corpus.<fw>.txt
cd "$(dirname "$0")/.."
MS=${1:-3000}
mkdir -p logs
for pkg in ../corpus/*.fwsc; do
  fw=$(basename "$pkg" .fwsc)
  ./target/release/lockstep "$pkg" $MS 10000 100 > logs/l1-corpus.$fw.txt 2>&1
done
