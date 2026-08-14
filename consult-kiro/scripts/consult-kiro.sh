#!/bin/bash
# consult-kiro.sh — one-shot, read-only OpenCode consult and clean output.
#
# Despite the script/skill name (preserved for slash-command compatibility),
# this uses the local **OpenCode CLI** (`/Users/harshkashyap/.opencode/bin/opencode`,
# v1.18.11+), NOT Kiro. OpenCode is a different model/engine that gives you a
# cross-model second opinion from inside this Claude Code session.
#
# Verified on this machine: `opencode run --model opencode/big-pickle` works,
# multiple free OpenCode models available, `--pure` strips plugins for a
# no-MCP side-effect-free consult.
#
# Usage:
#   consult-kiro.sh [options] "<prompt>"
#   consult-kiro.sh [options] --file <path>          # prompt is read from a file
#   echo "<prompt>" | consult-kiro.sh [options] -     # prompt from stdin
#
# DEFAULTS: model=opencode/big-pickle  timeout=420  idle-timeout=90  variant=max
# (Panel mode — N models in parallel — is in scripts/opencode-panel.sh.)
#
# Options:
#   --model <id>       model (default: opencode/big-pickle). aliases below.
#   --variant <lvl>    reasoning effort: minimal|low|medium|high|max  (default: max)
#   --timeout <sec>    hard wall-clock cap (default: 420). ALWAYS enforced.
#   --idle-timeout <s> kill if no new output bytes for this many seconds AFTER
#                      the first chunk. (default: 90; 0 disables)
#   --no-retry         do not auto-retry on transient failures
#   --pure             run without external plugins (default: on for read-only)
#   --auto             auto-approve non-denied permissions
#   --dir <path>       run in a specific directory
#   --raw              don't strip ANSI / banner lines (keep everything)
#   --thinking         include thinking blocks in output
#   --format json      emit raw JSON event stream (NDJSON) instead of text
#
# Fail-safe behavior:
#   - Hard timeout ALWAYS enforced via in-script polling + kill -TERM/-KILL.
#     Works on macOS even without `gtimeout` (the previous run() wrapper
#     silently dropped the timeout when neither `timeout` nor `gtimeout`
#     was installed — that was the cause of the 14-min "0 bytes" hang).
#   - Idle timeout fires only AFTER first non-trivial output. A `max`-variant
#     run on a 5000-line prompt can think for minutes before producing; the
#     hard timeout catches that, not the idle timeout.
#   - One-shot retry (3s backoff) on transient failures: database is locked,
#     empty answer with no stderr, temporary unavailability, connection reset.
#     Disable with --no-retry.
#   - Exit codes: 0 ok; 124 timeout (hard or idle); 3 empty answer.
#   - If killed mid-answer, the partial answer is returned with a trailing
#     "[truncated: ...-timeout at Ns; partial answer above]" marker so Claude
#     can see it's incomplete.
#   - The panel script (opencode-panel.sh) inherits all of this and ALWAYS
#     emits a JSON envelope with the surviving answers, even if N-1 failed.
set -uo pipefail

# Resolve OpenCode binary (PATH, then the canonical install path).
OC="${OC_BIN:-$(command -v opencode 2>/dev/null || echo /Users/harshkashyap/.opencode/bin/opencode)}"
[ -x "$OC" ] || { echo "consult-kiro: opencode not found (expected at /Users/harshkashyap/.opencode/bin/opencode)" >&2; exit 127; }

MODEL="opencode/big-pickle"; VARIANT="max"; TIMEOUT=420; IDLE_TIMEOUT=90
PURE=1; AUTO=0; RAW=0; THINKING=0; DIR=""; FORMAT="default"
PROMPT=""; FROM_FILE=""; RETRY=1

# Friendly aliases → real model ids. Default to OpenCode free models; allow
# explicit provider/model passthrough (e.g. `minimax/MiniMax-M3`, `openai/gpt-5.2`).
resolve_model() {
  case "$1" in
    pickle|big-pickle|bigpickle)  echo "opencode/big-pickle";;
    ds|deepseek|deepseek-free)    echo "opencode/deepseek-v4-flash-free";;
    hy3)                          echo "opencode/hy3-free";;
    laguna)                       echo "opencode/laguna-s-2.1-free";;
    mimo)                         echo "opencode/mimo-v2.5-free";;
    nemotron|ultra)               echo "opencode/nemotron-3-ultra-free";;
    lightning)                    echo "opencode/nemotron-3.5-lightning-free";;
    m2|m2.1|m2.5|m2.7|m3)         echo "minimax/MiniMax-$(echo "$1" | tr '[:lower:]' '[:upper:]')";;
    m2.5-highspeed|m2.7-highspeed) echo "minimax/MiniMax-$(echo "$1" | tr '[:lower:]' '[:upper:]' | tr - _ )";;
    gpt4|gpt-4)                   echo "openai/gpt-4.1";;
    gpt4o|gpt-4o)                 echo "openai/gpt-4o";;
    gpt5|gpt-5)                   echo "openai/gpt-5";;
    gpt5.1|gpt-5.1)               echo "openai/gpt-5.1";;
    gpt5.2|gpt-5.2)               echo "openai/gpt-5.2";;
    qwen|qwen-coder)              echo "ollama/qwen2.5-coder:14b-instruct";;
    auto)                         echo "auto";;
    *)                            echo "$1";;
  esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --model)        MODEL="$(resolve_model "$2")"; shift 2;;
    --variant)      VARIANT="$2"; shift 2;;
    --timeout)      TIMEOUT="$2"; shift 2;;
    --idle-timeout) IDLE_TIMEOUT="$2"; shift 2;;
    --pure)         PURE=1; shift;;
    --no-pure)      PURE=0; shift;;
    --no-retry)     RETRY=0; shift;;
    --auto)         AUTO=1; shift;;
    --dir)          DIR="$2"; shift 2;;
    --raw)          RAW=1; shift;;
    --thinking)     THINKING=1; shift;;
    --format)       FORMAT="$2"; shift 2;;
    --file)         FROM_FILE="$2"; shift 2;;
    -)              PROMPT="$(cat)"; shift;;
    -h|--help)      sed -n '2,52p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)              PROMPT="$1"; shift;;
  esac
done
[ -n "$FROM_FILE" ] && PROMPT="$(cat "$FROM_FILE")"
if [ -z "${PROMPT//[[:space:]]/}" ]; then
  echo "consult-kiro: no prompt given (use --file <path> or pass as positional)" >&2
  exit 2
fi

PURE_FLAG=""; [ "$PURE" -eq 1 ] && PURE_FLAG="--pure"
AUTO_FLAG=""; [ "$AUTO" -eq 1 ] && AUTO_FLAG="--auto"
THINKING_FLAG=""; [ "$THINKING" -eq 1 ] && THINKING_FLAG="--thinking"
DIR_FLAG=""; [ -n "$DIR" ] && DIR_FLAG="--dir $DIR"

# Soft model-existence check. `opencode models` is sometimes empty or slow
# under concurrent load; warn but don't fail.
if [ "$MODEL" != "auto" ] && [ -z "${SKIP_MODEL_CHECK:-}" ]; then
  if ! "$OC" models 2>/dev/null | grep -qx "$MODEL" 2>/dev/null; then
    echo "[consult-kiro] note: '$MODEL' not in 'opencode models' output right now — proceeding anyway (opencode run will error if invalid). Run '$OC models' to list." >&2
  fi
fi

# Detect transient failure patterns. Empty stderr + rc=0 is treated as a
# cold-start flake and retried.
is_transient() {
  local err=$1 rc=$2
  [ -z "${err//[[:space:]]/}" ] && [ "$rc" -eq 0 ] && return 0
  echo "$err" | grep -qiE 'database is locked|database.*lock|temporarily|try again|unavailable|connection reset|empty.*response' && return 0
  return 1
}

# Run a single attempt with hard + idle timeout enforced via in-script polling.
# Sets globals: RAW_OUT, ERR_TXT, RC, KILLED, ATTEMPT_DURATION.
run_attempt() {
  local OUT_FILE ERR_FILE PID now cur_size last_size last_grow
  local start hard_deadline output_started idle_killed hard_killed
  
  OUT_FILE="$(mktemp -t consultoc.out.XXXXXX)"
  ERR_FILE="$(mktemp -t consultoc.err.XXXXXX)"
  start=$(date +%s 2>/dev/null || echo 0)
  ATTEMPT_START=$start
  hard_deadline=$((start + TIMEOUT))
  last_size=0
  last_grow=$start
  output_started=0
  idle_killed=0
  hard_killed=0
  
  set +e
  "$OC" run $PURE_FLAG $AUTO_FLAG $THINKING_FLAG \
    --model "$MODEL" --variant "$VARIANT" --format "$FORMAT" \
    $DIR_FLAG \
    "$PROMPT" >"$OUT_FILE" 2>"$ERR_FILE" &
  PID=$!
  
  # Watcher loop: kill on idle (after first output) or hard timeout.
  while kill -0 "$PID" 2>/dev/null; do
    sleep 3
    now=$(date +%s 2>/dev/null || echo 0)
    cur_size=$(wc -c < "$OUT_FILE" 2>/dev/null | awk '{print $1}')
    cur_size=${cur_size:-0}
    
    # Track first-non-trivial-output timestamp.
    if [ "$output_started" -eq 0 ] && [ "$cur_size" -ge 50 ]; then
      output_started=1
      last_grow=$now
    fi
    
    # Idle check (only after first output, only if --idle-timeout > 0).
    if [ "$output_started" -eq 1 ]; then
      if [ "$cur_size" -gt "$last_size" ]; then
        last_size=$cur_size
        last_grow=$now
      elif [ "$IDLE_TIMEOUT" -gt 0 ] && [ $((now - last_grow)) -ge "$IDLE_TIMEOUT" ]; then
        kill -TERM "$PID" 2>/dev/null
        sleep 2
        kill -KILL "$PID" 2>/dev/null
        idle_killed=1
        break
      fi
    fi
    
    # Hard timeout check (always).
    if [ "$now" -ge "$hard_deadline" ]; then
      kill -TERM "$PID" 2>/dev/null
      sleep 2
      kill -KILL "$PID" 2>/dev/null
      hard_killed=1
      break
    fi
  done
  wait "$PID" 2>/dev/null
  RC=$?
  set -e
  
  RAW_OUT="$(cat "$OUT_FILE" 2>/dev/null)"
  ERR_TXT="$(cat "$ERR_FILE" 2>/dev/null)"
  rm -f "$OUT_FILE" "$ERR_FILE" 2>/dev/null
  
  KILLED=""
  [ "$hard_killed" -eq 1 ] && KILLED="hard"
  [ "$idle_killed" -eq 1 ] && KILLED="idle"
  
  ATTEMPT_DURATION=$(( $(date +%s 2>/dev/null || echo 0) - start ))
}

# Try up to 2 attempts (initial + 1 retry) for transient failures.
RAW_OUT=""; ERR_TXT=""; RC=0; KILLED=""
ATTEMPT_DURATION=0
attempt=1
while [ $attempt -le 2 ]; do
  run_attempt
  duration=$ATTEMPT_DURATION
  
  # Surface kill reason on stderr.
  if [ "$KILLED" = "hard" ]; then
    echo "[consult-kiro] hard-timeout: ${TIMEOUT}s exceeded for $MODEL (attempt $attempt, ${duration}s)" >&2
    [ -n "$ERR_TXT" ] && echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
    RC=124
  elif [ "$KILLED" = "idle" ]; then
    echo "[consult-kiro] idle-timeout: no output for ${IDLE_TIMEOUT}s for $MODEL (attempt $attempt, ${duration}s)" >&2
    [ -n "$ERR_TXT" ] && echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
    RC=124
  fi
  
  # Got non-empty output → success path.
  if [ -n "${RAW_OUT//[[:space:]]/}" ]; then
    break
  fi
  
  # Empty answer. Retry if transient and we haven't retried yet.
  if [ "$RETRY" -eq 1 ] && [ $attempt -eq 1 ] && is_transient "$ERR_TXT" "$RC"; then
    echo "[consult-kiro] transient failure (rc=$RC), retrying in 3s..." >&2
    sleep 3
    attempt=$((attempt + 1))
    continue
  fi
  
  # No retry / not transient / already retried.
  echo "consult-kiro: no usable answer from $MODEL after ${duration}s (rc=$RC)." >&2
  if [ -n "$ERR_TXT" ]; then
    echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
  fi
  if [ -n "$KILLED" ]; then
    echo "[consult-kiro] model=$MODEL variant=$VARIANT time=${duration}s rc=$RC KILLED=$KILLED" >&2
  else
    echo "[consult-kiro] model=$MODEL variant=$VARIANT time=${duration}s rc=$RC EMPTY" >&2
  fi
  [ "$RC" -eq 0 ] && RC=3
  exit $RC
done

# Got a non-empty RAW_OUT. Format and emit.
if [ "$FORMAT" = "json" ]; then
  printf '%s\n' "$RAW_OUT"
  if [ -n "$KILLED" ]; then
    echo "[consult-kiro] model=$MODEL variant=$VARIANT time=${duration}s rc=$RC FORMAT=json KILLED=$KILLED" >&2
  else
    echo "[consult-kiro] model=$MODEL variant=$VARIANT time=${duration}s rc=$RC FORMAT=json" >&2
  fi
  exit $RC
fi

# Text output: strip ANSI + banner noise.
CLEAN="$(printf '%s' "$RAW_OUT" | sed -E $'s/\x1b\\[[0-9;?]*[a-zA-Z]//g; s/\x1b\\][^\x07]*\x07//g')"

if [ "$RAW" -eq 0 ]; then
  CLEAN="$(printf '%s\n' "$CLEAN" \
    | sed -E '/^[[:space:]]*[▄█▀▌▐▝▘▚▞▟▖▗]{1,}$/d' \
    | sed -E 's/^> build · [^[:space:]]+[[:space:]]*//' \
    | sed -E '/^[[:space:]]*$/N;/^\n$/D' \
    | sed -n '/./,$p')"
  CLEAN="$(printf '%s\n' "$CLEAN" | awk 'NF{p=1} p')"
fi

# Truncation marker if we killed mid-answer so Claude can see it's partial.
if [ -n "$KILLED" ]; then
  CLEAN="${CLEAN}

[truncated: ${KILLED}-timeout at ${duration}s; partial answer above]"
fi

printf '%s\n' "$CLEAN"
if [ -n "$KILLED" ]; then
  echo "[consult-kiro] model=$MODEL variant=$VARIANT time=${duration}s rc=$RC KILLED=$KILLED" >&2
else
  echo "[consult-kiro] model=$MODEL variant=$VARIANT time=${duration}s rc=$RC" >&2
fi
exit $RC
