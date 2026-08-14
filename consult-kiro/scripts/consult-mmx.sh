#!/bin/bash
# consult-mmx.sh — one-shot, read-only mmx-cli consult and clean output.
#
# mmx-cli is the official MiniMax platform CLI (https://github.com/MiniMax-AI/cli).
# It exposes MiniMax's text/image/video/speech/music/vision models over a clean
# `mmx text chat --message "..."` interface. Verified on this machine:
# `mmx 1.0.18` at /opt/homebrew/bin/mmx, authenticated via `mmx auth login --api-key ...`
#
# Usage:
#   consult-mmx.sh [options] "<prompt>"
#   consult-mmx.sh [options] --file <path>
#   echo "<prompt>" | consult-mmx.sh [options] -
#
# DEFAULTS: model=MiniMax-M3  timeout=420  idle-timeout=90
#
# Options:
#   --model <id>       model (default: MiniMax-M3). aliases below.
#   --system <text>    system prompt
#   --max-tokens <n>   max tokens (default 4096)
#   --temperature <n>  sampling temperature
#   --top-p <n>        nucleus sampling
#   --timeout <sec>    hard wall-clock cap (default 420). ALWAYS enforced.
#   --idle-timeout <s> kill if no new output bytes for this many seconds AFTER
#                      the first chunk. (default 90; 0 disables)
#   --no-retry         do not auto-retry on transient failures
#   --raw              don't strip JSON wrapping
#   --file <path>      read prompt from file
#
# Fail-safe behavior mirrors consult-kiro.sh:
#   - Hard timeout ALWAYS enforced via in-script polling + kill -TERM/-KILL
#     (the previous run() wrapper relied on `timeout`/`gtimeout` and silently
#     dropped the timeout on macOS without gtimeout).
#   - Idle timeout fires only AFTER first non-trivial output.
#   - One-shot retry (3s backoff) on transient failures.
#   - Exit codes: 0 ok; 124 timeout; 3 empty answer.
#   - Killed-mid-answer is returned with a truncation marker.
set -uo pipefail

MMX_BIN="${MMX_BIN:-$(command -v mmx 2>/dev/null || echo /opt/homebrew/bin/mmx)}"
[ -x "$MMX_BIN" ] || { echo "consult-mmx: mmx not found (npm install -g mmx-cli)" >&2; exit 127; }

MODEL="MiniMax-M3"; SYSTEM=""; MAX_TOKENS=4096; TEMP=""; TOPP=""
TIMEOUT=420; IDLE_TIMEOUT=90; RETRY=1; RAW=0; PROMPT=""; FROM_FILE=""

resolve_model() {
  case "$1" in
    m3)        echo "MiniMax-M3";;
    m2.7)      echo "MiniMax-M2.7";;
    m2.7-highspeed|m2.7hs) echo "MiniMax-M2.7-highspeed";;
    m2.5)      echo "MiniMax-M2.5";;
    m2.5-highspeed) echo "MiniMax-M2.5-highspeed";;
    m2.1)      echo "MiniMax-M2.1";;
    m2)        echo "MiniMax-M2";;
    m2-her|her) echo "M2-her";;
    *)         echo "$1";;
  esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --model)        MODEL="$(resolve_model "$2")"; shift 2;;
    --system)       SYSTEM="$2"; shift 2;;
    --max-tokens)   MAX_TOKENS="$2"; shift 2;;
    --temperature)  TEMP="$2"; shift 2;;
    --top-p)        TOPP="$2"; shift 2;;
    --timeout)      TIMEOUT="$2"; shift 2;;
    --idle-timeout) IDLE_TIMEOUT="$2"; shift 2;;
    --no-retry)     RETRY=0; shift;;
    --raw)          RAW=1; shift;;
    --file)         FROM_FILE="$2"; shift 2;;
    -)              PROMPT="$(cat)"; shift;;
    -h|--help)      sed -n '2,40p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)              PROMPT="$1"; shift;;
  esac
done
[ -n "$FROM_FILE" ] && PROMPT="$(cat "$FROM_FILE")"
if [ -z "${PROMPT//[[:space:]]/}" ]; then
  echo "consult-mmx: no prompt given (use --file <path> or pass as positional)" >&2
  exit 2
fi

SYSTEM_FLAG=""; [ -n "$SYSTEM" ] && SYSTEM_FLAG="--system $SYSTEM"
TEMP_FLAG="";   [ -n "$TEMP" ]   && TEMP_FLAG="--temperature $TEMP"
TOPP_FLAG="";   [ -n "$TOPP" ]   && TOPP_FLAG="--top-p $TOPP"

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
  
  OUT_FILE="$(mktemp -t consultmmx.out.XXXXXX)"
  ERR_FILE="$(mktemp -t consultmmx.err.XXXXXX)"
  start=$(date +%s 2>/dev/null || echo 0)
  ATTEMPT_START=$start
  hard_deadline=$((start + TIMEOUT))
  last_size=0
  last_grow=$start
  output_started=0
  idle_killed=0
  hard_killed=0
  
  set +e
  "$MMX_BIN" text chat --quiet --no-stream \
    --model "$MODEL" --max-tokens "$MAX_TOKENS" \
    $SYSTEM_FLAG $TEMP_FLAG $TOPP_FLAG \
    --message "$PROMPT" >"$OUT_FILE" 2>"$ERR_FILE" &
  PID=$!
  
  while kill -0 "$PID" 2>/dev/null; do
    sleep 3
    now=$(date +%s 2>/dev/null || echo 0)
    cur_size=$(wc -c < "$OUT_FILE" 2>/dev/null | awk '{print $1}')
    cur_size=${cur_size:-0}
    
    if [ "$output_started" -eq 0 ] && [ "$cur_size" -ge 50 ]; then
      output_started=1
      last_grow=$now
    fi
    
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
  
  if [ "$KILLED" = "hard" ]; then
    echo "[consult-mmx] hard-timeout: ${TIMEOUT}s exceeded for $MODEL (attempt $attempt, ${duration}s)" >&2
    [ -n "$ERR_TXT" ] && echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
    RC=124
  elif [ "$KILLED" = "idle" ]; then
    echo "[consult-mmx] idle-timeout: no output for ${IDLE_TIMEOUT}s for $MODEL (attempt $attempt, ${duration}s)" >&2
    [ -n "$ERR_TXT" ] && echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
    RC=124
  fi
  
  if [ -n "${RAW_OUT//[[:space:]]/}" ]; then
    break
  fi
  
  if [ "$RETRY" -eq 1 ] && [ $attempt -eq 1 ] && is_transient "$ERR_TXT" "$RC"; then
    echo "[consult-mmx] transient failure (rc=$RC), retrying in 3s..." >&2
    sleep 3
    attempt=$((attempt + 1))
    continue
  fi
  
  echo "consult-mmx: no usable answer from $MODEL after ${duration}s (rc=$RC)." >&2
  if [ -n "$ERR_TXT" ]; then
    echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
  fi
  if [ -n "$KILLED" ]; then
    echo "[consult-mmx] model=$MODEL time=${duration}s rc=$RC KILLED=$KILLED" >&2
  else
    echo "[consult-mmx] model=$MODEL time=${duration}s rc=$RC EMPTY" >&2
  fi
  [ "$RC" -eq 0 ] && RC=3
  exit $RC
done

# Got a non-empty RAW_OUT. Format and emit.
CLEAN="$RAW_OUT"
if [ "$RAW" -eq 0 ]; then
  # --quiet gives plain text already; just trim blank lines.
  CLEAN="$(printf '%s' "$CLEAN" | sed -E '/./,$!d' | sed -E '/^[[:space:]]*$/d' | sed -E '/./,$!d')"
fi

if [ -n "$KILLED" ]; then
  CLEAN="${CLEAN}

[truncated: ${KILLED}-timeout at ${duration}s; partial answer above]"
fi

printf '%s\n' "$CLEAN"
if [ -n "$KILLED" ]; then
  echo "[consult-mmx] model=$MODEL time=${duration}s rc=$RC KILLED=$KILLED" >&2
else
  echo "[consult-mmx] model=$MODEL time=${duration}s rc=$RC" >&2
fi
exit $RC
