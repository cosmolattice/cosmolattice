#!/usr/bin/env bash
# Preheating + GW q-scan in the T-model, k=4, kappa=1, alphaAtt=1 (models/parameter-files/attractorT_k4_a1.in).
# Near the minimum V ~ lambda_phi phi^4/4 with lambda_phi = 3 lambda c^4, c = 1/sqrt(6 alphaAtt), so preheating is
# the conformal lambda phi^4 + (1/2) g^2 phi^2 chi^2 system of Figueroa & Torrenti, arXiv:1707.04533 (Sec. 3.1).
# q is their Lame resonance parameter, q = g^2/lambda_phi (= 4 q0 of run_preheating_batch.sh), so
#   g = sqrt(q lambda) / (sqrt(12) alphaAtt).
# q values are centres of the main Lame band (q = 2 n^2, k=0 maximally unstable, mu_max = 0.238).
# Lattice per q (program units: k/omega_*, conformal time omega_* eta, as FT's kappa and z):
#   kIR so the main band (0 < k < 1.8, 4.5, 7.9) has >= 7 modes and the hunchback GW peak
#   kappa_hb = 8.5 (q/100)^0.54 sits below k_Nyq = N kIR/2; dt so that max(sqrt(q), k_diag) dt ~ 0.3.
#   q=2048 at N=64 is a compromise: the IR GW peaks (kappa ~ 2.4, 4.6) are only ~2-5 bins.
# Usage: runs/run_qscan_T_k4.sh [q ...] [-- key=value ...]   (default: 128 8 2048, in this order)
# Outputs in runs/qscan_T_k4/q<q>/ (q<q>_N<N>/ if N is overridden, e.g. "-- N=128").
# Finished runs (file "done") are skipped. Never run two batches at once.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IN="$ROOT/models/parameter-files/attractorT_k4_a1.in"
EXE="$ROOT/build_attractorT/attractorT"
OUT="$ROOT/runs/qscan_T_k4"

# q -> "kIR kCutOff dt"
declare -A LAT=(
    [8]="0.25 4 0.02"
    [128]="0.5 10 0.01"
    [2048]="1.0 16 0.005"
)

qs=(); extra=()
while [[ $# -gt 0 ]]; do
    if [[ "$1" == "--" ]]; then shift; extra=("$@"); break; fi
    qs+=("$1"); shift
done
[[ ${#qs[@]} -gt 0 ]] || qs=(128 8 2048)

[[ -x "$EXE" ]] || { echo "missing $EXE: build it first (cmake .. -DMODEL=attractorT)"; exit 1; }
THREADS="${THREADS:-$(lscpu -p=Core,Socket | grep -v '^#' | sort -u | wc -l)}"   # physical cores is fastest
lam=$(awk -F= '/^lambda[[:space:]]*=/{print $2+0}' "$IN")
alpha=$(awk -F= '/^alphaAtt[[:space:]]*=/{print $2+0}' "$IN")
mkdir -p "$OUT"
suffix=""
for kv in "${extra[@]}"; do [[ "$kv" == N=* ]] && suffix="_N${kv#N=}"; done

for q in "${qs[@]}"; do
    [[ -n "${LAT[$q]:-}" ]] || { echo "no lattice settings for q=$q"; exit 1; }
    read -r kIR kCut dt <<< "${LAT[$q]}"
    g=$(awk -v q="$q" -v l="$lam" -v a="$alpha" 'BEGIN{printf "%.4e", sqrt(q*l)/(sqrt(12)*a)}')
    d="$OUT/q$q$suffix"
    if [[ -f "$d/done" ]]; then echo "skip q=$q (done)"; continue; fi
    mkdir -p "$d"
    cp "$IN" "$d/run.in"
    for kv in "g=$g" "kIR=$kIR" "kCutOff=$kCut" "dt=$dt" "tMax=300" "tOutputInfreq=5" "withGWs=true" "${extra[@]}"; do
        key="${kv%%=*}"
        if grep -qE "^$key[[:space:]]*=" "$d/run.in"; then
            sed -i -E "s|^$key[[:space:]]*=.*|$kv # override|" "$d/run.in"
        else
            echo "$kv # override" >> "$d/run.in"
        fi
    done
    echo "$(date '+%F %T') start q=$q$suffix g=$g kIR=$kIR kCutOff=$kCut dt=$dt threads=$THREADS" | tee -a "$OUT/batch.log"
    start=$SECONDS
    (cd "$d" && OMP_NUM_THREADS="$THREADS" OMP_PROC_BIND=false "$EXE" input=run.in overwriteFiles=true > log.txt 2>&1)
    echo "$((SECONDS - start)) s" > "$d/done"
    echo "$(date '+%F %T') done  q=$q$suffix ($((SECONDS - start)) s)" | tee -a "$OUT/batch.log"
done
