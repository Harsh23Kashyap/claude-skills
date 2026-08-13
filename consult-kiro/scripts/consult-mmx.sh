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
# DEFAULTS: model=MiniMax-M3  timeout=420
#
# Options:
#   --model <id>     model (default: MiniMax-M3). aliases below.
#   --system <text>  system prompt
#   --max-tokens <n> max tokens (default 4096)
#   --temperature <n> sampling temperature
#   --top-p <n>      nucleus sampling
#   --timeout <sec>  hard cap (default 420)
#   --raw            don't strip JSON wrapping
#   --file <path>    read prompt from file
set -uo pipefail

MMX_BIN="${MMX_BIN:-$(command -v mmx 2>/dev/null || echo /opt/homebrew/bin/mmx)}"
[ -x "$MMX_BIN" ] || { echo "consult-mmx: mmx not found (npm install -g mmx-cli)" >&2; exit 127; }

MODEL="MiniMax-M3"; SYSTEM=""; MAX_TOKENS=4096; TEMP=""; TOPP=""
TIMEOUT=420; RAW=0; PROMPT=""; FROM_FILE=""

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
    *)         echo "$1";;   # pass through any explicit id
  esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --model)      MODEL="$(resolve_model "$2")"; shift 2;;
    --system)     SYSTEM="$2"; shift 2;;
    --max-tokens) MAX_TOKENS="$2"; shift 2;;
    --temperature) TEMP="$2"; shift 2;;
    --top-p)      TOPP="$2"; shift 2;;
    --timeout)    TIMEOUT="$2"; shift 2;;
    --raw)        RAW=1; shift;;
    --file)       FROM_FILE="$2"; shift 2;;
    -)            PROMPT="$(cat)"; shift;;
    -h|--help)    sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)            PROMPT="$1"; shift;;
  esac
done
[ -n "$FROM_FILE" ] && PROMPT="$(cat "$FROM_FILE")"
if [ -z "${PROMPT//[[:space:]]/}" ]; then
  echo "consult-mmx: no prompt given (use --file <path> or pass as positional)" >&2
  exit 2
fi

# Build the mmx text chat command. Always use --quiet to strip JSON wrapping.
# (mmx text chat defaults to JSON; --quiet gives just the content text.)
SYSTEM_FLAG=""; [ -n "$SYSTEM" ] && SYSTEM_FLAG="--system $SYSTEM"
TEMP_FLAG=""; [ -n "$TEMP" ] && TEMP_FLAG="--temperature $TEMP"
TOPP_FLAG=""; [ -n "$TOPP" ] && TOPP_FLAG="--top-p $TOPP"

# Portable timeout (macOS lacks `timeout`).
run() {
  if command -v timeout >/dev/null 2>&1; then timeout "$TIMEOUT" "$@"
  elif command -v gtimeout >/dev/null 2>&1; then gtimeout "$TIMEOUT" "$@"
  else "$@"; fi
}

start=$(date +%s 2>/dev/null || echo 0)
ERR_FILE="$(mktemp -t consultmmx.XXXXXX 2>/dev/null || echo /tmp/consultmmx.$$.err)"

# --quiet: drop JSON wrapping, print only the content text
# --no-stream: wait for full response (cleaner for script capture)
# We add --no-stream ourselves to avoid mid-stream partial output.
set +e
RAW_OUT="$(run "$MMX_BIN" text chat --quiet --no-stream \
  --model "$MODEL" --max-tokens "$MAX_TOKENS" \
  $SYSTEM_FLAG $TEMP_FLAG $TOPP_FLAG \
  --message "$PROMPT" 2>"$ERR_FILE")"
rc=$?
ERR_TXT="$(cat "$ERR_FILE" 2>/dev/null)"
set -e
end=$(date +%s 2>/dev/null || echo 0)
rm -f "$ERR_FILE" 2>/dev/null

if [ "$RAW" -eq 0 ]; then
  # --quiet gives plain text already; just trim.
  CLEAN="$(printf '%s' "$RAW_OUT" | sed -E '/./,$!d' | sed -E '/^[[:space:]]*$/d' | sed -E '/./,$!d')"
else
  CLEAN="$RAW_OUT"
fi

# Empty-answer guard.
if [ -z "${CLEAN//[[:space:]]/}" ]; then
  echo "consult-mmx: no usable answer from $MODEL after $((end-start))s (rc=$rc)." >&2
  if [ -n "$ERR_TXT" ]; then
    echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
  fi
  echo "[consult-mmx] model=$MODEL time=$((end-start))s rc=$rc EMPTY" >&2
  [ $rc -eq 0 ] && rc=3
  exit $rc
fi

printf '%s\n' "$CLEAN"
echo "[consult-mmx] model=$MODEL time=$((end-start))s rc=$rc" >&2
exit $rc
