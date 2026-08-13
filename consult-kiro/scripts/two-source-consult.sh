#!/bin/bash
# two-source-consult.sh — run BOTH consult-kiro (OpenCode) and consult-mmx
# (mmx-cli) in parallel, then emit a JSON envelope.
#
# The point of "two sources" is genuine cross-tool diversity: same model family
# is reachable through two completely different stacks (OpenCode's opencode run
# vs. mmx-cli's mmx text chat). Different system prompts, different framing,
# different reliability characteristics — when they agree, you have stronger
# signal; when they disagree, Claude has more to work with.
#
# Defaults:
#   Source A (OpenCode): openai/gpt-5 @ variant max
#   Source B (mmx-cli):   MiniMax-M3
#
# Output: a JSON envelope on stdout:
#   {
#     "sources": [
#       {"name": "opencode", "model": "openai/gpt-5", "answer": "...", "ok": true,  "error": null,  "time_s": 4},
#       {"name": "mmx",      "model": "MiniMax-M3",   "answer": "...", "ok": true,  "error": null,  "time_s": 6}
#     ]
#   }
#
# A two-line meta note per source goes to stderr.
#
# Reconciliation (consensus / disagreements / recommendation) is Claude's job.
# Pass the JSON envelope to Claude and ask for the merged synthesis.
set -uo pipefail

SK_DIR="${CONSULT_KIRO_DIR:-$HOME/.claude/skills/consult-kiro}"
WRAPPER_OC="$SK_DIR/scripts/consult-kiro.sh"
WRAPPER_MMX="$SK_DIR/scripts/consult-mmx.sh"
[ -x "$WRAPPER_OC" ]  || { echo "two-source: OpenCode wrapper not found at $WRAPPER_OC"  >&2; exit 127; }
[ -x "$WRAPPER_MMX" ] || { echo "two-source: mmx wrapper not found at $WRAPPER_MMX" >&2; exit 127; }

# Defaults: a deliberate cross-vendor pair.
OC_MODEL="openai/gpt-5"; OC_VARIANT="max"
MMX_MODEL="MiniMax-M3"
TIMEOUT=420; PURE=1
PROMPT=""; FROM_FILE=""

while [ $# -gt 0 ]; do
  case "$1" in
    --oc-model)   OC_MODEL="$2"; shift 2;;
    --mmx-model)  MMX_MODEL="$2"; shift 2;;
    --variant)    OC_VARIANT="$2"; shift 2;;
    --timeout)    TIMEOUT="$2"; shift 2;;
    --pure)       PURE=1; shift;;
    --no-pure)    PURE=0; shift;;
    --file)       FROM_FILE="$2"; shift 2;;
    -h|--help)    sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)            PROMPT="$1"; shift;;
  esac
done
[ -n "$FROM_FILE" ] && PROMPT="$(cat "$FROM_FILE")"
if [ -z "${PROMPT//[[:space:]]/}" ]; then
  echo "two-source: no prompt given" >&2; exit 2
fi

PURE_FLAG=""; [ "$PURE" -eq 1 ] && PURE_FLAG="--pure"
echo "two-source: opencode=$OC_MODEL · mmx=$MMX_MODEL · variant=$OC_VARIANT · timeout=${TIMEOUT}s" >&2

WORK="$(mktemp -d -t twosrc.XXXXXX)"
trap 'rm -rf "$WORK"' EXIT

run_source() {
  local label=$1 script=$2; shift 2
  local out_file="$WORK/${label}.out" err_file="$WORK/${label}.err" time_file="$WORK/${label}.time"
  local start end rc
  start=$(date +%s 2>/dev/null || echo 0)
  set +e
  bash "$script" --timeout "$TIMEOUT" "$@" "$PROMPT" >"$out_file" 2>"$err_file"
  rc=$?
  set -e
  end=$(date +%s 2>/dev/null || echo 0)
  echo $(( end - start )) > "$time_file"
  return $rc
}

# Spawn both in parallel.
run_source "opencode" "$WRAPPER_OC" --model "$OC_MODEL" --variant "$OC_VARIANT" $PURE_FLAG &
PID_OC=$!
run_source "mmx"      "$WRAPPER_MMX" --model "$MMX_MODEL" &
PID_MMX=$!
wait "$PID_OC" "$PID_MMX"

# Build JSON envelope via Python (cleaner than shell).
python3 - << EOF
import json, os, pathlib

work = pathlib.Path("$WORK")
def load(label, model):
    p = work / f"{label}.out"
    e = work / f"{label}.err"
    t = work / f"{label}.time"
    answer = p.read_text(errors="replace") if p.exists() else ""
    err = e.read_text(errors="replace") if e.exists() else ""
    time_s = int(t.read_text().strip()) if t.exists() and t.read_text().strip().isdigit() else 0
    ok = bool(answer.strip())
    return {
        "name": label,
        "model": model,
        "answer": answer.strip(),
        "ok": ok,
        "error": (err.strip().splitlines()[0] if err.strip() else None),
        "time_s": time_s,
    }

result = {
    "sources": [
        load("opencode", "$OC_MODEL"),
        load("mmx",      "$MMX_MODEL"),
    ]
}
print(json.dumps(result, indent=2))
EOF
