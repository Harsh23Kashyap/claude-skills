# OpenCode Headless — Consult Reference

Verified against **OpenCode 1.18.11** at `/Users/harshkashyap/.opencode/bin/opencode` on this machine (2026-08-13). All claims below are derived from live runs unless marked **[UNVERIFIED]**.

This reference exists for the **`consult-kiro` skill** — read it when you need to understand or debug a specific consult failure, or when designing a non-default panel.

---

## 1. One-shot consult — minimum recipe

```bash
# Pure-reasoning second opinion (no plugins, no MCP, no shell — safest).
# Prompt goes FIRST as a positional arg; all flags come after.
opencode run "Review the following and list risks. Reason only from this text.

$(cat artifact.md)" --model opencode/big-pickle --variant max --pure
```

- `run` is the headless mode (no TUI). It always reads from STDIN if no prompt, but the wrapper passes the prompt as the first positional.
- `--pure` strips external plugins. This is the default in `consult-kiro.sh` (read-only, no side effects).
- `--model` MUST be in `provider/model` format. Aliases are resolved by the wrapper, not by OpenCode.
- `--variant` is reasoning effort (`minimal|low|medium|high|max`); `max` is default for consults.

## 2. Models available on this machine

`opencode models` lists them. As of 2026-08-13:

```
# OpenCode free models (no API key, no cost)
opencode/big-pickle                     # default for consult-kiro
opencode/deepseek-v4-flash-free         # deepseek family
opencode/hy3-free
opencode/laguna-s-2.1-free
opencode/mimo-v2.5-free
opencode/nemotron-3-ultra-free
opencode/nemotron-3.5-lightning-free

# MiniMax (Mavis) models
minimax/MiniMax-M2
minimax/MiniMax-M2.1
minimax/MiniMax-M2.5
minimax/MiniMax-M2.5-highspeed
minimax/MiniMax-M2.7
minimax/MiniMax-M2.7-highspeed
minimax/MiniMax-M3                      # Mavis's flagship

# OpenAI (need OPENAI_API_KEY)
openai/gpt-4.1, gpt-4o, gpt-4o-mini
openai/gpt-5, gpt-5-mini, gpt-5-nano, gpt-5-pro
openai/gpt-5.1, gpt-5.2, gpt-5.2-chat-latest, gpt-5.2-pro

# Local Ollama (no key)
ollama/qwen2.5-coder:14b-instruct
```

Default panel (4 free models, different families for diversity):
- `opencode/big-pickle` — baseline OpenCode free model
- `opencode/deepseek-v4-flash-free` — DeepSeek family
- `opencode/hy3-free` — Yandex/Hy3 family
- `opencode/mimo-v2.5-free` — Xiaomi MiMo family

`auto` (default if you omit `--model`) lets OpenCode route each turn to whatever it deems appropriate — fine for interactive use, but **pin an explicit model for deterministic cost/quality** in scripts.

## 3. Reasoning variants — `--variant`

Sets reasoning/thinking intensity. Higher = more reasoning tokens = more latency.

| Variant | Use for | Tradeoff |
|---|---|---|
| `minimal` | Trivial edits, formatting, yes/no | Fastest/cheapest |
| `low` | Quick lookups, batch | Fast |
| `medium` | Everyday questions | Balanced |
| `high` | Non-trivial reasoning, multi-step | Notable latency |
| `max` | Hardest reasoning, thorough reviews, gnarly bugs | Slowest, most tokens |

- **Quirk [PROVEN]:** `--variant BOGUS`, `--variant 5`, uppercase `--variant MAX` all ran a normal turn without error. A typo silently does the wrong thing — spell it exactly.
- `max` is the default for `consult-kiro`. Drop to `low` for sanity checks.
- For max variant on a 1M-ctx model, expect 30-90s per consult.

## 4. Output capture

Text output starts with banner glyphs and a `> build · <model>` prompt glyph, then the answer. `consult-kiro.sh` strips all of that and prints just the answer.

```bash
# Raw text (default) — human-readable, has banner + prompt glyph
opencode run --model opencode/big-pickle --pure "Hello"
# output: "[0m\n> build · big-pickle\n[0m\nHello\n"

# JSON event stream (NDJSON) — for piping / parsing
opencode run --model opencode/big-pickle --pure --format json "Hello"
# output: {"type":"step_start",...}{"type":"text","text":"Hello",...}{"type":"step_finish","tokens":{...},"cost":0,...}
```

`--format json` emits **NDJSON** (one event per line) — useful for token counts, cost, and structured parsing. The wrapper uses `--format default` and strips the banner; use `--format json` directly if you need the structured stream.

## 5. Permissions / plugins / MCP

- **`--pure` (default for consult-kiro):** no external plugins. Safest. No MCP servers loaded.
- **`--auto`:** auto-approve permissions that are not explicitly denied.
- **MCP servers** are loaded from `~/.opencode/mcp.json` (or equivalent). With `--pure`, they are NOT loaded. This is what you want for a consult.
- **Shell / write tools** are exposed by default in interactive mode. With `--pure`, they are not exposed. With `--auto`, they may be auto-approved. For a consult, **always use `--pure`**.

## 6. Quirks / gotchas (worth knowing)

1. **`--file` is array-typed** → if you use `opencode run --file PATH "prompt"`, the prompt is absorbed as a file path. Always put the prompt FIRST, or use `--file=PATH` with `=`. The wrapper reads the file content into the prompt and passes it as the first positional, so this is handled correctly. **[PROVEN]**
2. **`opencode run --attach http://localhost:4096` may produce no visible reply** in some races — prefer the HTTP API directly. The wrapper does not use `--attach`. **[UNVERIFIED live, observed once]**
3. **First call after cold start can flake** with `database is locked` or empty stdout under concurrent load. The wrapper auto-retries once with 3s backoff (disable with `--no-retry`). **[PROVEN]**
4. **`opencode models` is unreliable under concurrent load** — multiple parallel `opencode models` calls can return empty. The wrapper uses a soft check (warn, don't fail) so the actual `opencode run` surfaces the real error if a model is genuinely invalid. **[PROVEN]**
5. **`opencode run` exits non-zero** on model failure, refusal, or no text. Check `$?` in CI. The wrapper reports this as a non-`ok` result in the panel JSON.
6. **`--pure` is the only flag you really need** for consults. `--auto` and `--no-pure` are escape hatches for cases where the model genuinely needs to read or write.
7. **macOS without `gtimeout` = NO timeout on a naive `run()` wrapper.** This was the cause of the 14-min "0 bytes" panel hang. `timeout` is a Linux command; macOS doesn't ship it. `gtimeout` (coreutils via brew) is sometimes installed, often not. The wrappers now use **in-script polling + kill -TERM/-KILL** so the timeout is enforced regardless of platform. **Do not reintroduce a `timeout`/`gtimeout` wrapper** — see section 8 (Fail-safe behavior). **[PROVEN — production incident 2026-08-13]**

## 7. Auth / scheduling

- **No auth by default.** `opencode run` works without any API key for the local free models. OpenAI and MiniMax-non-Mavis models need `OPENAI_API_KEY` and `MINIMAX_API_KEY` respectively in the environment.
- **Background `opencode serve`** for repeated runs: `opencode serve --port 4096 --hostname 127.0.0.1 &`, then `opencode run --attach http://localhost:4096 "..."`. Avoids cold-boot per call. The wrapper does NOT use `serve` (it shells out to `run` directly); if you have a long pipeline, start `serve` once and drive the HTTP API directly.
- **Scheduling:** a cron pipeline that calls the wrapper needs no auth refresh (local free models). If you mix in OpenAI/MiniMax, you need API keys stable in the env.

## 8. Fail-safe behavior (the consult is fail-safe, not the model)

The single biggest failure mode is **one stuck model taking down the whole consult** — `--variant max` on a 5000-line prompt can think for 10+ minutes, and a missing `gtimeout` on macOS can silently drop the wrapper's timeout. That combination caused a 14-minute hang with 0 bytes of output in production. The wrappers are now designed so that can't happen.

**Both wrappers** (`consult-kiro.sh`, `consult-mmx.sh`) implement:

### Hard timeout (always enforced)
- **Mechanism**: in-script polling loop (3s interval) that watches the child PID via `kill -0`, plus a `kill -TERM` followed 2s later by `kill -KILL`. **No external `timeout`/`gtimeout` dependency** — works on macOS, Linux, anywhere bash + standard unix tools are available.
- **Default**: 420s wall clock. Override with `--timeout <s>`. The polling interval adds at most ~3s of overshoot.
- **Why the old `run()` wrapper was wrong**: it did
  ```bash
  run() {
    if   command -v timeout  >/dev/null 2>&1; then timeout  "$TIMEOUT" "$@"
    elif command -v gtimeout >/dev/null 2>&1; then gtimeout "$TIMEOUT" "$@"
    else "$@"; fi   # <-- silent no-op on macOS without gtimeout
  }
  ```
  On macOS without `gtimeout` (coreutils via brew; not always installed), the timeout was silently dropped, and `--variant max` would run until the user killed it. The 14-min hang is this bug.

### Idle timeout (catches "started but stalled")
- **Mechanism**: polls the output file's byte count every 3s. Once the file has ≥ 50 bytes (the first non-trivial output has been seen), a timer starts; if no new bytes arrive for `--idle-timeout` seconds, the process is killed.
- **Default**: 90s. Override with `--idle-timeout <s>`. Set 0 to disable.
- **Why it only fires AFTER first output**: `--variant max` can legitimately spend minutes "thinking" before producing any text. Killing during the thinking phase would be a false positive. The hard timeout catches the never-output case; the idle timeout catches the started-but-stalled case.

### One-shot transient retry
- **Mechanism**: on empty answer, check stderr for known transient patterns. If matched (or empty stderr with rc=0), sleep 3s and retry once.
- **Patterns detected**: `database is locked`, `database.*lock`, `temporarily`, `try again`, `unavailable`, `connection reset`, `empty.*response`, empty-stderr-with-rc=0 (cold-start flake).
- **Disable** with `--no-retry`.

### Truncation marker
- If a process is killed mid-answer, the partial answer is returned with a trailing marker:
  ```
  [truncated: hard-timeout at 423s; partial answer above]
  ```
  Claude can see the answer is incomplete and either re-asks with a shorter prompt or a lower variant, or trusts the partial.

### Exit codes
| Code | Meaning |
|---|---|
| 0 | ok |
| 124 | hard or idle timeout (standard `timeout` rc) |
| 3 | empty answer after retry (non-transient) |
| 1+ | preserved from the underlying process |

### Partial-success return (panel/two-source)
- `opencode-panel.sh` and `two-source-consult.sh` ALWAYS emit a JSON envelope with whatever survived, even if N-1 models failed. Each result carries `"killed": null | "hard" | "idle"` and the envelope has a `meta` block:
  ```json
  "meta": {"ok_count": 2, "total": 4, "min_success": 2, "degraded": false}
  ```
- `meta.degraded: true` is set when `ok_count < min_success` (panel default 2, two-source default 1). A stderr warning also fires. **The JSON is still emitted** — Claude should still attempt reconciliation from the survivors, but flag the degraded coverage.

### Why this design
- **Always emit** is the right default for a consult. The cost of a false negative (silently losing the surviving answers) is much higher than the cost of a degraded-coverage warning that Claude might have to acknowledge.
- **Hard + idle, not one or the other**: hard catches "never started", idle catches "started but stalled". Together they cover the two distinct stuck-model failure modes.
- **One retry, not more**: cold-start flakes (the common case) clear in one retry. More retries waste budget on the rare hard failures.
- **In-script polling, not `timeout`**: the platform-portability wins, and the polling loop doubles as the idle-detector — one mechanism, two jobs.

## 9. The model-existence check — why it's soft

`consult-kiro.sh` runs:

```bash
if [ "$MODEL" != "auto" ]; then
  if ! "$OC" models 2>/dev/null | grep -qx "$MODEL" 2>/dev/null; then
    echo "[consult-kiro] note: '$MODEL' not in 'opencode models' output right now — proceeding anyway..." >&2
  fi
fi
```

This is a soft check — it warns but proceeds. Why? Because under concurrent load (panel mode runs N `opencode models` calls in parallel), the output can be empty or slow. The actual `opencode run` will error clearly if the model is invalid, and that error gets captured in the panel's `error` field.

## 10. Panel JSON envelope — schema

`opencode-panel.sh` emits this on stdout:

```json
{
  "models":   ["model1", "model2", "model3", "model4"],
  "results":  [
    {
      "model":      "opencode/big-pickle",
      "answer":     "the model's full text response (banner stripped)",
      "key_points": ["first 3-5 non-trivial lines of the answer"],
      "ok":         true,
      "error":      null,
      "time_s":     4,
      "killed":     null
    },
    {
      "model":      "opencode/deepseek-v4-flash-free",
      "answer":     "",
      "key_points": [],
      "ok":         false,
      "error":      "consult-kiro: no usable answer from ... after 3s (rc=1).",
      "time_s":     0,
      "killed":     null
    }
  ],
  "failed":   ["opencode/deepseek-v4-flash-free"],
  "meta":     {"ok_count": 3, "total": 4, "min_success": 2, "degraded": false}
}
```

Pass this to Claude (your own session) and ask for reconciliation: consensus, disagreements (who said what, who's more convincing), unique insights, recommendation. Add your own (Claude's) take on top.

**On `meta.degraded`**: if true, the surviving answers are still usable but the coverage is thinner than the threshold. Surface this in the reconciliation ("only 1 of 4 models answered; treat as a sanity check, not a full panel review").

**On `killed`**: when a model was killed by the fail-safe timeout, `killed` is `"hard"` or `"idle"`, and the answer is either empty (killed before any output) or partial (killed mid-answer with a truncation marker). The `time_s` is close to the timeout cap.

## 11. mmx-cli — second source (cross-tool consult)

`mmx-cli` is the official MiniMax platform CLI — a separate runner that exposes the same MiniMax model family through a completely different stack. Combining it with OpenCode gives you **cross-tool diversity**, not just cross-model. Verified on this machine: `mmx 1.0.18` at `/opt/homebrew/bin/mmx`, authenticated via `mmx auth login --api-key ...`.

### Install + auth
```bash
npm install -g mmx-cli
mmx auth login --api-key "your-minimax-key"
mmx --version   # verify
```

### One-shot consult (minimum recipe)
```bash
mmx text chat --quiet --no-stream \
  --model MiniMax-M3 --max-tokens 4096 \
  --message "Your prompt here"
```

- `--quiet` strips the JSON wrapping (default output is JSON; `--quiet` gives plain content text).
- `--no-stream` waits for the full response (without it, you get mid-stream partials that break line-based parsers).
- **`--message "<text>"` is REQUIRED** — mmx's argument parser does NOT accept a positional prompt in non-interactive mode. Passing a positional prompt silently returns empty. This is the single most common scripting bug. **[PROVEN]**

### Available models (as of 2026-08-13)
```
MiniMax-M3                # default — Mavis flagship, 1M ctx
MiniMax-M2.7
MiniMax-M2.7-highspeed
MiniMax-M2.5
MiniMax-M2.5-highspeed
MiniMax-M2.1
MiniMax-M2
M2-her                    # creative / character model
```

`consult-mmx.sh` resolves aliases (`m3`, `m2.7`, `m2.7hs`, `m2.5`, `m2.5hs`, `m2.1`, `m2`, `m2-her|her`); `mmx text chat` itself accepts full IDs only.

### All flags
| Flag | Purpose | Default |
|---|---|---|
| `--model <id>` | model id (or alias via wrapper) | `MiniMax-M3` |
| `--message <text>` | **REQUIRED** prompt (NOT positional) | — |
| `--system <text>` | system prompt | — |
| `--max-tokens <n>` | cap output tokens | 4096 |
| `--temperature <n>` | sampling temperature | — |
| `--top-p <n>` | nucleus sampling | — |
| `--quiet` | strip JSON wrapping to plain text | off (JSON) |
| `--no-stream` | wait for full response (clean for scripts) | off (streaming) |
| `--file <path>` | attach a file to the prompt | — |

`consult-mmx.sh` adds: `--timeout <s>`, `--raw` (don't strip JSON wrapping), stdin support (`-`).

### Output shape
- Default: `mmx text chat` emits JSON, one event per line (similar to OpenCode's NDJSON).
- With `--quiet`: plain text content only — exactly what scripts want.
- Errors: come as JSON on stderr/stdout with `{ "error": { "code": 2, "message": "..." } }`. Always check stderr even on success — mmx may emit a "task submitted" event with no content for empty/invalid prompts.

### Wrappers in the skill
- `scripts/consult-mmx.sh` — single-model mmx wrapper, mirrors `consult-kiro.sh`'s flag shape.
- `scripts/two-source-consult.sh` — runs both `consult-kiro.sh` and `consult-mmx.sh` in parallel, emits a JSON envelope with both sources' answers.

### Quirks / gotchas
1. **`--message` is REQUIRED** — positional prompt silently returns empty. **[PROVEN]** This is the single most common scripting bug.
2. **No built-in `timeout` flag** — `consult-mmx.sh` wraps the call with the portable timeout (Linux `timeout` or macOS `gtimeout`); on macOS without `gtimeout`, no timeout is enforced.
3. **`--quiet` + `--no-stream` is the right pair for scripts** — `--quiet` strips JSON, `--no-stream` avoids mid-stream partials.
4. **Aliases** (`m3`, `m2.7`, …) are resolved by `consult-mmx.sh`; `mmx text chat` itself accepts full IDs only.
5. **mmx is naturally no-side-effect** — unlike `opencode run` which can carry plugins, `mmx text chat` is a pure chat subcommand. No `--pure` equivalent needed.

### Two-source JSON envelope schema
`two-source-consult.sh` emits:
```json
{
  "sources": [
    {
      "name":   "opencode",
      "model":  "openai/gpt-5",
      "answer": "Go, because maintainability matters most here: ...",
      "ok":     true,
      "error":  null,
      "time_s": 14,
      "killed": null
    },
    {
      "name":   "mmx",
      "model":  "MiniMax-M3",
      "answer": "Pick: **Go**.\nMain reason: **Maintenance velocity** — ...",
      "ok":     true,
      "error":  null,
      "time_s": 5,
      "killed": null
    }
  ],
  "meta": {"ok_count": 2, "total": 2, "min_success": 1, "degraded": false}
}
```

Pass this to Claude for reconciliation — same as the 4-model panel. `meta.degraded: true` means one or both sources failed; still usable but flag the degraded coverage.

## 12. Source map

| Source | Type | Date | Key insight |
|---|---|---|---|
| `/Users/harshkashyap/.minimax/v2/assets/.../opencode-headless.md` | Live verification doc | 2026-08-13 | This machine's opencode 1.18.11 behavior — `run` flag set, `serve` API, quirks |
| `mmx --help` / `mmx text chat --help` | Local binary | 2026-08-13 | Current flag set, including the `--message` requirement |
| `opencode run --help` | Local binary | 2026-08-13 | Current flag set |
| `opencode --help` | Local binary | 2026-08-13 | Subcommand inventory |
| `opencode models` | Local binary | 2026-08-13 | Currently available models on this machine |
| Live panel runs (4 free models in parallel) | Empirical | 2026-08-13 | All 4 succeed in 4-7s each at `--variant max` |
| Live two-source run (gpt-5 + MiniMax-M3, Go-vs-Rust) | Empirical | 2026-08-13 | Both succeed, 14s + 5s, both picked Go with different framings |
| Fail-safe test: 4-model panel with 2 bogus models | Empirical | 2026-08-13 | 2 ok + 2 failed in 9s + 3s; partial JSON envelope emitted; `meta.degraded: true` set |
| Fail-safe test: panel with `--timeout 3` (forces hard kill) | Empirical | 2026-08-13 | 2 models killed at 3-5s; `killed: "hard"` set; panel returns in 14s wall (not 14 min) |
| Fail-safe test: two-source with bogus OC model | Empirical | 2026-08-13 | 1 ok + 1 failed in 7s + 3s; partial envelope; meta.ok_count=1 |
