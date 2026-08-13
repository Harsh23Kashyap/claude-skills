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
# DEFAULTS: model=opencode/big-pickle  timeout=420  variant=max
# (Panel mode — 4 models in parallel — is in scripts/opencode-panel.js.)
#
# Options:
#   --model <id>     model (default: opencode/big-pickle). aliases below.
#   --variant <lvl>  reasoning effort: minimal|low|medium|high|max  (default: max)
#   --timeout <sec>  hard cap (default: 420)
#   --pure           run without external plugins (default: on for read-only)
#   --auto           auto-approve non-denied permissions
#   --dir <path>     run in a specific directory
#   --raw            don't strip ANSI / banner lines (keep everything)
#   --thinking       include thinking blocks in output
#   --format json    emit raw JSON event stream (NDJSON) instead of text
#
# Exit: 0 ok; non-zero on timeout/error. A one-line meta note (model/variant/time) goes to stderr.
set -uo pipefail

# Resolve OpenCode binary (PATH, then the canonical install path).
OC="${OC_BIN:-$(command -v opencode 2>/dev/null || echo /Users/harshkashyap/.opencode/bin/opencode)}"
[ -x "$OC" ] || { echo "consult-kiro: opencode not found (expected at /Users/harshkashyap/.opencode/bin/opencode)" >&2; exit 127; }

MODEL="opencode/big-pickle"; VARIANT="max"; TIMEOUT=420; PURE=1; AUTO=0
RAW=0; THINKING=0; DIR=""; FORMAT="default"; PROMPT=""; FROM_FILE=""

# Friendly aliases → real model ids. Default to OpenCode free models; allow
# explicit provider/model passthrough (e.g. `minimax/MiniMax-M3`, `openai/gpt-5.2`).
resolve_model() {
  case "$1" in
    # OpenCode free models (no API key needed)
    pickle|big-pickle|bigpickle)  echo "opencode/big-pickle";;
    ds|deepseek|deepseek-free)    echo "opencode/deepseek-v4-flash-free";;
    hy3)                          echo "opencode/hy3-free";;
    laguna)                       echo "opencode/laguna-s-2.1-free";;
    mimo)                         echo "opencode/mimo-v2.5-free";;
    nemotron|ultra)               echo "opencode/nemotron-3-ultra-free";;
    lightning)                    echo "opencode/nemotron-3.5-lightning-free";;
    # MiniMax (Mavis) models
    m2|m2.1|m2.5|m2.7|m3)         echo "minimax/MiniMax-$(echo "$1" | tr '[:lower:]' '[:upper:]')";;
    m2.5-highspeed|m2.7-highspeed) echo "minimax/MiniMax-$(echo "$1" | tr '[:lower:]' '[:upper:]' | tr - _ )";;
    # OpenAI (needs API key)
    gpt4|gpt-4)                   echo "openai/gpt-4.1";;
    gpt4o|gpt-4o)                 echo "openai/gpt-4o";;
    gpt5|gpt-5)                   echo "openai/gpt-5";;
    gpt5.1|gpt-5.1)               echo "openai/gpt-5.1";;
    gpt5.2|gpt-5.2)               echo "openai/gpt-5.2";;
    # Local Ollama
    qwen|qwen-coder)              echo "ollama/qwen2.5-coder:14b-instruct";;
    auto)                         echo "auto";;
    *)                            echo "$1";;   # explicit provider/model passthrough
  esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --model)    MODEL="$(resolve_model "$2")"; shift 2;;
    --variant)  VARIANT="$2"; shift 2;;
    --timeout)  TIMEOUT="$2"; shift 2;;
    --pure)     PURE=1; shift;;
    --no-pure)  PURE=0; shift;;
    --auto)     AUTO=1; shift;;
    --dir)      DIR="$2"; shift 2;;
    --raw)      RAW=1; shift;;
    --thinking) THINKING=1; shift;;
    --format)   FORMAT="$2"; shift 2;;
    --file)     FROM_FILE="$2"; shift 2;;
    -)          PROMPT="$(cat)"; shift;;
    -h|--help)  sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)          PROMPT="$1"; shift;;
  esac
done
[ -n "$FROM_FILE" ] && PROMPT="$(cat "$FROM_FILE")"
if [ -z "${PROMPT//[[:space:]]/}" ]; then
  echo "consult-kiro: no prompt given (use --file <path> or pass as positional)" >&2
  exit 2
fi

# Build the opencode run command. IMPORTANT ordering quirk from opencode-headless.md:
#   - `--file` is ARRAY-typed → it absorbs the next token. So put the prompt FIRST,
#     then `--file=path` (with equals), OR pass --file after a `=` to keep it atomic.
#   - We pass the prompt as the first positional arg, then all flags.
PURE_FLAG=""; [ "$PURE" -eq 1 ] && PURE_FLAG="--pure"
AUTO_FLAG=""; [ "$AUTO" -eq 1 ] && AUTO_FLAG="--auto"
THINKING_FLAG=""; [ "$THINKING" -eq 1 ] && THINKING_FLAG="--thinking"
DIR_FLAG=""; [ -n "$DIR" ] && DIR_FLAG="--dir $DIR"

# Soft model-existence check. `opencode models` is sometimes empty or slow
# under concurrent load (we run many in parallel for panel mode), so we WARN
# instead of fail. The actual `opencode run` will surface a clear error if the
# model id is genuinely invalid.
if [ "$MODEL" != "auto" ] && [ -z "${SKIP_MODEL_CHECK:-}" ]; then
  if ! "$OC" models 2>/dev/null | grep -qx "$MODEL" 2>/dev/null; then
    echo "[consult-kiro] note: '$MODEL' not in 'opencode models' output right now — proceeding anyway (opencode run will error if invalid). Run '$OC models' to list." >&2
  fi
fi

# Portable timeout (macOS lacks `timeout`; `gtimeout` from coreutils if installed).
run() {
  if command -v timeout >/dev/null 2>&1; then timeout "$TIMEOUT" "$@"
  elif command -v gtimeout >/dev/null 2>&1; then gtimeout "$TIMEOUT" "$@"
  else "$@"; fi
}

start=$(date +%s 2>/dev/null || echo 0)
ERR_FILE="$(mktemp -t consultoc.XXXXXX 2>/dev/null || echo /tmp/consultoc.$$.err)"

# Single attempt — OpenCode doesn't have the same transient-error pattern as Kiro;
# we just shell out and capture. Re-runs would create a fresh session anyway.
set +e
RAW_OUT="$(run "$OC" run $PURE_FLAG $AUTO_FLAG $THINKING_FLAG \
  --model "$MODEL" --variant "$VARIANT" --format "$FORMAT" \
  $DIR_FLAG \
  "$PROMPT" 2>"$ERR_FILE")"
rc=$?
ERR_TXT="$(cat "$ERR_FILE" 2>/dev/null)"
set -e
end=$(date +%s 2>/dev/null || echo 0)
rm -f "$ERR_FILE" 2>/dev/null

if [ "$FORMAT" = "json" ]; then
  # NDJSON: don't strip — caller wants the raw event stream.
  printf '%s\n' "$RAW_OUT"
  echo "[consult-kiro] model=$MODEL variant=$VARIANT time=$((end-start))s rc=$rc FORMAT=json" >&2
  exit $rc
fi

# Text output: strip ANSI + banner noise.
# OpenCode's text output: starts with banner lines like `   ▄`, `█▀▀█ …`, then
# `> build · big-pickle` prompt glyph, then the answer. `--pure` keeps it minimal.
CLEAN="$(printf '%s' "$RAW_OUT" | sed -E $'s/\x1b\\[[0-9;?]*[a-zA-Z]//g; s/\x1b\\][^\x07]*\x07//g')"

if [ "$RAW" -eq 0 ]; then
  # Drop banner + model-prompt glyph + status lines.
  # Banner glyphs (▄ █ ▀) live on their own lines near the top.
  CLEAN="$(printf '%s\n' "$CLEAN" \
    | sed -E '/^[[:space:]]*[▄█▀▌▐▝▘▚▞▟▖▗]{1,}$/d' \
    | sed -E 's/^> build · [^[:space:]]+[[:space:]]*//' \
    | sed -E '/^[[:space:]]*$/N;/^\n$/D' \
    | sed -n '/./,$p')"
  # Drop leading blank lines that survived.
  CLEAN="$(printf '%s\n' "$CLEAN" | awk 'NF{p=1} p')"
fi

# Empty-answer guard.
if [ -z "${CLEAN//[[:space:]]/}" ]; then
  echo "consult-kiro: no usable answer from $MODEL after $((end-start))s (rc=$rc)." >&2
  if [ -n "$ERR_TXT" ]; then
    echo "stderr: $(printf '%s' "$ERR_TXT" | head -3 | tr '\n' ' ')" >&2
  fi
  echo "[consult-kiro] model=$MODEL variant=$VARIANT time=$((end-start))s rc=$rc EMPTY" >&2
  [ $rc -eq 0 ] && rc=3
  exit $rc
fi

printf '%s\n' "$CLEAN"
echo "[consult-kiro] model=$MODEL variant=$VARIANT time=$((end-start))s rc=$rc" >&2
exit $rc
