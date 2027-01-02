#!/bin/bash
# MEQ-07.2 — copy tables and map layers (statistics only, no series) from the Swell to the repository.
# usage: fetch_results.sh <ssh host> <remote maps dir> <remote p1 dir> <remote mask dir> <remote clock dir>
set -euo pipefail
cd "$(dirname "$0")/../.."
T=results/resource_maps/meq07_2 L=results/report/assets/interactive/meq07_2
mkdir -p "$T" "$L"
rsync -a "$1:$2/*.csv" "$1:$2/layers.json" "$1:$3/*.csv" "$1:$4/*.csv" "$1:$4/local_geometry.json" "$1:$5/clock_*.csv" "$T/"
rsync -a "$1:$2/layers/" "$L/"
ls "$T" | wc -l; du -sh "$L"
