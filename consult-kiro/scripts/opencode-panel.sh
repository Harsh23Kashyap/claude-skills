#!/bin/bash
# opencode-panel.sh — run N OpenCode models in parallel, then emit a JSON
# summary that Claude can reconcile.
#
# Despite the parent skill name "consult-kiro", this uses OpenCode
# (NOT Kiro). Multiple models = independent cross-model second opinions.
#
# Usage:
#   opencode-panel.sh [options] "<prompt>"
#   opencode-panel.sh [options] --file <path>
#   opencode-panel.sh --models m1,m2,m3 --variant max --timeout 420 "<prompt>"
#
# Defaults: 4 free OpenCode models spanning different families:
#   - opencode/big-pickle         (the baseline)
#   - opencode/deepseek-v4-flash-free
#   - opencode/hy3-free
#   - opencode/mimo-v2.5-free
#
# Output: a JSON envelope to stdout:
#   {
#     "models": [..the 4..],
#     "results": [{"model":.., "answer":.., "key_points":[..], "ok":true,"error":null,"time_s":N,"killed":""},..],
#     "failed": [..model ids that errored..],
#     "meta": {"ok_count": 3, "total": 4, "min_success": 2, "degraded": false}
#   }
# A one-line meta note per model goes to stderr.
#
# Fail-safe behavior:
#   - Each model inherits consult-kiro.sh's hard + idle timeout + transient retry.
#   - This script ALWAYS emits the JSON envelope with whatever survived, even
#     if N-1 models failed. Surviving answers are usable; reconcile from them.
#   - `meta.degraded: true` is set when ok_count < min_success (default 2 for
#     panel). Claude should still attempt a partial reconciliation, but flag
#     the degraded coverage in the synthesis.
#
# Reconciliation (consensus / disagreements / recommendation) is Claude's job.
# Pass the JSON envelope to Claude and ask for the merged synthesis.
set -uo pipefail

SK_DIR="${CONSULT_KIRO_DIR:-$HOME/.claude/skills/consult-kiro}"
WRAPPER="$SK_DIR/scripts/consult-kiro.sh"
[ -x "$WRAPPER" ] || { echo "opencode-panel: wrapper not found at $WRAPPER" >&2; exit 127; }

# Default panel: 4 free OpenCode models, different families for diversity.
MODELS_DEFAULT="opencode/big-pickle,opencode/deepseek-v4-flash-free,opencode/hy3-free,opencode/mimo-v2.5-free"
MODELS="$MODELS_DEFAULT"
VARIANT="max"; TIMEOUT=420; IDLE_TIMEOUT=90; MIN_SUCCESS=2; PURE=1; RETRY=1; FROM_FILE=""

# Friendly model aliases (mirror consult-kiro.sh).
resolve_model() {
  case "$1" in
    pickle|big-pickle) echo "opencode/big-pickle";;
    ds|deepseek|deepseek-free) echo "opencode/deepseek-v4-flash-free";;
    hy3) echo "opencode/hy3-free";;
    laguna) echo "opencode/laguna-s-2.1-free";;
    mimo) echo "opencode/mimo-v2.5-free";;
    nemotron|ultra) echo "opencode/nemotron-3-ultra-free";;
    lightning) echo "opencode/nemotron-3.5-lightning-free";;
    m2|m2.1|m2.5|m2.7|m3) echo "minimax/MiniMax-$(echo "$1" | tr '[:lower:]' '[:upper:]')";;
    gpt4|gpt-4) echo "openai/gpt-4.1";;
    gpt4o|gpt-4o) echo "openai/gpt-4o";;
    gpt5|gpt-5) echo "openai/gpt-5";;
    gpt5.1|gpt-5.1) echo "openai/gpt-5.1";;
    gpt5.2|gpt-5.2) echo "openai/gpt-5.2";;
    qwen|qwen-coder) echo "ollama/qwen2.5-coder:14b-instruct";;
    auto) echo "auto";;
    *) echo "$1";;
  esac
}

resolve_csv() {
  IFS=',' read -r -a parts <<< "$1"
  out=()
  for m in "${parts[@]}"; do
    m_trim="$(echo "$m" | tr -d ' ')"
    [ -z "$m_trim" ] && continue
    out+=("$(resolve_model "$m_trim")")
  done
  IFS=','; echo "${out[*]}"
}

while [ $# -gt 0 ]; do
  case "$1" in
    --models)        MODELS="$(resolve_csv "$2")"; shift 2;;
    --variant)       VARIANT="$2"; shift 2;;
    --timeout)       TIMEOUT="$2"; shift 2;;
    --idle-timeout)  IDLE_TIMEOUT="$2"; shift 2;;
    --min-success)   MIN_SUCCESS="$2"; shift 2;;
    --pure)          PURE=1; shift;;
    --no-pure)       PURE=0; shift;;
    --no-retry)      RETRY=0; shift;;
    --file)          FROM_FILE="$2"; shift 2;;
    -h|--help)       sed -n '2,32p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)               PROMPT="$1"; shift;;
  esac
done
[ -n "$FROM_FILE" ] && PROMPT="$(cat "$FROM_FILE")"
if [ -z "${PROMPT//[[:space:]]/}" ]; then
  echo "opencode-panel: no prompt given" >&2; exit 2
fi

PURE_FLAG=""; [ "$PURE" -eq 1 ] && PURE_FLAG="--pure"
RETRY_FLAG=""; [ "$RETRY" -eq 1 ] || RETRY_FLAG="--no-retry"
IFS=',' read -r -a MODEL_ARR <<< "$MODELS"
NMODELS=${#MODEL_ARR[@]}
echo "opencode-panel: launching $NMODELS models in parallel · variant=$VARIANT · timeout=${TIMEOUT}s · idle=${IDLE_TIMEOUT}s · min_success=$MIN_SUCCESS" >&2

# Per-model temp dir for parallel output.
WORK="$(mktemp -d -t ocpanel.XXXXXX)"
trap 'rm -rf "$WORK"' EXIT

launch_one() {
  local i=$1 model=$2
  local out_file="$WORK/m${i}.out" err_file="$WORK/m${i}.err" time_file="$WORK/m${i}.time" killed_file="$WORK/m${i}.killed"
  local start end rc
  start=$(date +%s 2>/dev/null || echo 0)
  set +e
  bash "$WRAPPER" --model "$model" --variant "$VARIANT" --timeout "$TIMEOUT" \
    --idle-timeout "$IDLE_TIMEOUT" $RETRY_FLAG $PURE_FLAG \
    "$PROMPT" >"$out_file" 2>"$err_file"
  rc=$?
  set -e
  end=$(date +%s 2>/dev/null || echo 0)
  echo $(( end - start )) > "$time_file"
  # Extract killed= field from stderr meta line if present.
  if [ -f "$err_file" ]; then
    killed="$(grep -oE 'KILLED=(hard|idle)' "$err_file" | tail -1 | cut -d= -f2 || true)"
    echo "${killed:-}" > "$killed_file"
  fi
  return $rc
}

# Spawn all in parallel.
for i in "${!MODEL_ARR[@]}"; do
  launch_one "$i" "${MODEL_ARR[$i]}" &
done
wait

# Build JSON envelope.
echo "{"
echo '  "models": ['
first=1
for m in "${MODEL_ARR[@]}"; do
  if [ $first -eq 1 ]; then first=0; else echo ","; fi
  printf '    %s' "$(printf '%s' "$m" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')"
done
echo ""
echo "  ],"
echo '  "results": ['

first=1
failed_models=()
ok_count=0
for i in "${!MODEL_ARR[@]}"; do
  model="${MODEL_ARR[$i]}"
  out_file="$WORK/m${i}.out"
  err_file="$WORK/m${i}.err"
  time_file="$WORK/m${i}.time"
  killed_file="$WORK/m${i}.killed"
  answer="$(cat "$out_file" 2>/dev/null || true)"
  err="$(cat "$err_file" 2>/dev/null || true)"
  time_s="$(cat "$time_file" 2>/dev/null || echo 0)"
  killed="$(cat "$killed_file" 2>/dev/null || true)"
  # ok = non-empty trimmed answer
  if [ -n "${answer//[[:space:]]/}" ]; then ok=1; else ok=0; fi
  # Track failed models for the failed list
  if [ "$ok" -eq 0 ]; then failed_models+=("$model"); else ok_count=$((ok_count + 1)); fi
  # Build key_points: first 5 non-trivial lines (>= 12 chars), strip leading whitespace.
  if [ "$first" -eq 1 ]; then first=0; else echo ","; fi
  echo "    {"
  printf '      "model": %s,\n' "$(printf '%s' "$model" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')"
  printf '      "answer": %s,\n' "$(printf '%s' "$answer" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))')"
  # Drop the trailing truncation marker from key_points (it's noise for a summary).
  answer_for_kp="$(printf '%s' "$answer" | sed -E '/^\[truncated:.*$/d')"
  key_points_json="$(printf '%s' "$answer_for_kp" | awk 'length($0) >= 12' | head -5 | awk '{ gsub(/^[[:space:]]+/, ""); print }' \
    | python3 -c 'import json,sys; print(json.dumps([l for l in sys.stdin if l.strip()]))')"
  printf '      "key_points": %s,\n' "$key_points_json"
  printf '      "ok": %s,\n' "$([ "$ok" -eq 1 ] && echo true || echo false)"
  # error: only meaningful on failure. On success, set null. On failure, take
  # the first non-meta stderr line (the meta line is just bookkeeping).
  if [ "$ok" -eq 1 ]; then
    printf '      "error": null,\n'
  else
    error_text="$(printf '%s' "$err" | grep -v '^\[consult-kiro\]' | grep -v '^$' | head -3)"
    error_json="$(printf '%s' "$error_text" | python3 -c 'import json,sys; e=sys.stdin.read().strip(); print(json.dumps(e if e else None))')"
    printf '      "error": %s,\n' "$error_json"
  fi
  printf '      "time_s": %s,\n' "$time_s"
  printf '      "killed": %s\n' "$(printf '%s' "$killed" | python3 -c 'import json,sys; v=sys.stdin.read().strip(); print(json.dumps(v if v else None))')"
  echo -n "    }"
done
echo ""
echo "  ],"

# failed list — build cleanly via Python to avoid newline-in-string bugs.
failed_json="$(printf '%s\n' "${failed_models[@]+"${failed_models[@]}"}" | python3 -c '
import json, sys
lines = [l.strip() for l in sys.stdin if l.strip()]
print(json.dumps(lines))
')"
printf '  "failed": %s,\n' "$failed_json"

# meta block — always emit. degraded: ok_count < min_success.
degraded=0
[ "$ok_count" -lt "$MIN_SUCCESS" ] && degraded=1
if [ "$degraded" -eq 1 ]; then
  echo "  meta: opencode-panel WARNING: ok_count=$ok_count < min_success=$MIN_SUCCESS — partial coverage, reconcile with care" >&2
fi
printf '  "meta": {"ok_count": %s, "total": %s, "min_success": %s, "degraded": %s}\n' \
  "$ok_count" "$NMODELS" "$MIN_SUCCESS" "$([ "$degraded" -eq 1 ] && echo true || echo false)"
echo "}"
