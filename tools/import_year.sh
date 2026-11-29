#!/bin/sh
# Copy one year of M1 bid/ask from a local clone of the source dataset into this repo's layout.
# Usage: tools/import_year.sh <source-clone> <year>
set -e
SRC=$1; Y=$2; ROOT=$(cd "$(dirname "$0")/.." && pwd)
for S in bid ask; do
  mkdir -p "$ROOT/xauusd/m1/$S/$Y"
  FILES=$(git -C "$SRC" -c gc.auto=0 ls-tree --name-only HEAD "xauusd/$S/m1/" | grep "_m1_${Y}_")
  git -C "$SRC" -c gc.auto=0 checkout -q HEAD -- $FILES
  for F in $FILES; do cp "$SRC/$F" "$ROOT/xauusd/m1/$S/$Y/"; done
done
