#!/usr/bin/env bash
# run_edge_sampling_eicu.sh — edge-level patient sampling on eICU (A1 partition).
#
# Re-runs the private arm of the eICU headline configurations with
# `--sampling edge` (one Poisson sample per edge over the union of its
# hospitals' patients, one noise draw per edge step; see hfl_trainer.py).
# Every other flag is taken from the recorded argv of the matching headline
# run, so the only change is the sampling unit. The non-private reference does
# not depend on the sampling rule, so the existing non-private runs are linked
# for the paired comparison rather than retrained.
#
#   bash SIMULATORS/scripts/run_edge_sampling_eicu.sh          # transcript, then end to end
#
# Resumable: a seed with run_test.json is skipped. Waits while another
# training job holds the GPU.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
ROOT="$PWD"; SIM="$ROOT/SIMULATORS"
source "$ROOT/hfl_env/bin/activate"
cd "$SIM"
SEEDS=(42 43 44 45 46)
stamp() { date '+%Y-%m-%d %H:%M:%S'; }

while ps -eo args | grep -E "[h]fl_trainer\.py|[k]_scaling\.py|[l]ira_attack\.py" | grep -v "$$" >/dev/null; do
  echo "[$(stamp)] another training job is running; waiting"; sleep 300
done

recipe() {   # recipe <source run dir> <new out dir>
  python - "$1" "$2" <<'EOF'
import glob, json, sys
src, dst = sys.argv[1:3]
m = sorted(glob.glob(f"{src}/run_metadata_*.json"))
if not m:
    sys.exit(f"[FAIL] no run metadata in {src}")
toks = json.load(open(m[-1]))["argv"]
toks = toks if isinstance(toks, list) else toks.split()
drop = {"--output", "--save_checkpoint", "--sampling"}
out, i = [], 1
while i < len(toks):
    if toks[i] in drop:
        i += 2; continue
    out.append(toks[i]); i += 1
out += ["--sampling", "edge", "--save_checkpoint", f"{dst}/ckpt.pt", "--output", f"{dst}/run.csv"]
print(" ".join(out))
EOF
}

for SRCARM in eicu_a1 eicu_a1_poolnorm; do
  SRC="$SIM/results/phase5/o2b_system/$SRCARM"
  O="$SIM/results/phase5/o2b_system/${SRCARM}_edge"
  mkdir -p "$O"
  [[ -f "$O/runs.tsv" ]] || printf "run\tstart\tend\texit\n" > "$O/runs.tsv"
  for sd in "${SEEDS[@]}"; do
    [[ -e "$O/nodp_s$sd" ]] || ln -s "../$SRCARM/nodp_s$sd" "$O/nodp_s$sd"
    R="$O/dp_s$sd"; mkdir -p "$R"
    [[ -f "$R/run_test.json" ]] && continue
    ARGS=$(recipe "$SRC/dp_s$sd" "$R") || { echo "$ARGS"; exit 1; }
    t0=$(stamp); echo "[$t0] ${SRCARM}_edge dp seed $sd"
    # shellcheck disable=SC2086
    python -u model/training/hfl_trainer.py $ARGS > "$R/train.log" 2>&1
    rc=$?
    printf "%s\t%s\t%s\t%s\n" "dp_s$sd" "$t0" "$(stamp)" "$rc" >> "$O/runs.tsv"
    if [[ $rc -ne 0 || ! -f "$R/run_test.json" ]]; then
      echo "[FAIL] ${SRCARM}_edge seed $sd exit $rc (see $R/train.log)"; exit 1
    fi
    grep -E "EDGE-level|Final Test|TOTAL reportable" "$R/train.log"
  done
  python -u scripts/o2b_system_collect.py eicu --tag "${SRCARM#eicu}_edge" \
    && python -u scripts/o2b_paired_summary.py "${SRCARM}_edge" --root "$SIM/results/phase5/o2b_system" \
    || { echo "[FAIL] summary ${SRCARM}_edge"; exit 1; }
done
echo "[$(stamp)] EDGE-SAMPLING RUNS DONE"
