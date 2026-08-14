---
name: consult-kiro
description: Get a second opinion from another model via the local OpenCode CLI on any work — code reviews, LLD/HLD/design-doc reviews, writing/doc review, a tricky decision, or a sanity check. Runs OpenCode headless (read-only) from the Claude Code terminal and folds its take back in. Use when the user says "consult kiro", "consult opencode", "ask opencode", "second opinion", "what does another model think", "have opencode review this", or when a high-stakes artifact would benefit from an independent cross-model check. The skill NAME is preserved for compatibility; the engine is OpenCode (NOT Kiro) — see "Why the name" below.
---

# Consult OpenCode (skill: `consult-kiro`)

Get a **second, independent model** — running locally via the OpenCode CLI — from inside this Claude Code session, get its take, and fold it back into the work. Claude stays the primary; the consult is the second opinion you call when independence adds value.

> **Why the name is `consult-kiro` but the engine is OpenCode.** The original skill was a Kiro-CLI wrapper. The user migrated to OpenCode (local, free-tier friendly, no Midway auth, fast cold-boot). To preserve the slash-command muscle memory (`/consult-kiro`), the skill NAME is preserved. The scripts internally use `opencode run` (NOT `kiro-cli chat`). If you see anything reference Kiro, treat it as legacy.

## Help handler

If the input is `help` or `--help`, print this and stop:

```
  /consult-kiro · cross-model second opinion via OpenCode CLI (headless)
  ════════════════════════════════════════════════════════════════════════

  DEFAULTS   a bare "consult kiro" runs all of this automatically
  ──────────────────────────────────────────────────────────────────────
    mode       PANEL — 4 free OpenCode models, in parallel
    models     big-pickle · deepseek-v4-flash-free · hy3-free · mimo-v2.5-free
    variant    max
    trust      read-only   (no plugins, no MCP, no side effects)
    output     JSON envelope (per-model answer + key_points + meta);
               Claude reconciles → consensus, disagreements, recommendation

  FLAGS   override the defaults
  ──────────────────────────────────────────────────────────────────────
    --model <id>           one model instead of the panel
    --models a,b,c         change panel membership
    --variant <lvl>        minimal | low | medium | high | max   [max]
    --timeout <s>          per-model hard wall-clock cap  [420]  ALWAYS enforced
    --idle-timeout <s>     kill if no new output for N seconds AFTER first chunk
                           (panel: [90], two-source: [90]; 0 disables)
    --min-success <n>      min ok_count before warning  (panel: [2], two-source: [1])
    --no-retry             don't auto-retry on transient failures (default: 1 retry)
    --auto                 auto-approve non-denied permissions (rarely needed)
    --thinking             include thinking blocks in output
    --file <path>          read prompt from a file
    --dir <path>           run in a specific working directory
    --format json          emit raw JSON event stream instead of text
    --raw                  don't strip banner/ANSI from output

  ALIASES   pickle→opencode/big-pickle · ds→opencode/deepseek-v4-flash-free
            hy3→opencode/hy3-free · mimo→opencode/mimo-v2.5-free
            ultra→opencode/nemotron-3-ultra-free · lightning→opencode/nemotron-3.5-lightning-free
            m2/m2.1/m2.5/m2.7/m3 → minimax/MiniMax-M2..M3
            gpt5/gpt5.1/gpt5.2 → openai/gpt-5/5.1/5.2 (needs API key)
            gpt4o → openai/gpt-4o
            qwen → ollama/qwen2.5-coder:14b-instruct (local, no key)
            auto → use OpenCode's default router

  No flags? Intent is inferred from your ask — just run it.
```

## Defaults (what happens on a bare "consult kiro")

```
mode    = PANEL — 4 free OpenCode models, in parallel (different families for diversity)
models  = opencode/big-pickle · opencode/deepseek-v4-flash-free
          · opencode/hy3-free · opencode/mimo-v2.5-free
variant = max
trust   = read-only   (`--pure` flag — no plugins, no MCP, no shell)
runner  = scripts/opencode-panel.sh — parallel `opencode run` per model
timeout = 420s hard + 90s idle / model   (always enforced; see Fail-safe)
min_success = 2  (warn on degraded coverage, but still emit partial JSON)
```

Whenever the user asks to consult, **launch the panel via the bundled `opencode-panel.sh`** — do not run the four models one-by-one in the foreground. (max variant can take 1-3 min/model — serial would block the session.)

## Fail-safe behavior (the consult is fail-safe, not the model)

The single biggest failure mode is **one stuck model taking down the whole consult**: `--variant max` on a 5000-line prompt can think for 10+ minutes, and a missing `gtimeout` on macOS can silently drop the wrapper's timeout — that's how a single consult became a 14-min hang with 0 bytes of output. The skill is now structured so that can't happen again:

- **Hard timeout ALWAYS enforced**, regardless of platform. Both wrappers (`consult-kiro.sh`, `consult-mmx.sh`) use in-script polling + `kill -TERM` then `kill -KILL` — no `timeout`/`gtimeout` dependency. Default 420s; override with `--timeout <s>`.
- **Idle timeout fires only AFTER first non-trivial output** (≥ 50 bytes). This is the "started but stalled" failure mode, distinct from "never started". A `max`-variant thinking phase is NOT killed by the idle timeout — the hard timeout catches that. Default 90s; override with `--idle-timeout <s>` (set 0 to disable).
- **One-shot retry on transient failures**: `database is locked`, empty answer with no stderr, `temporarily unavailable`, `connection reset`. 3s backoff. Disable with `--no-retry`. (Cold-start flakes are common and the retry almost always succeeds.)
- **Truncation marker** on killed-mid-answer: a partial answer is returned with a trailing `[truncated: hard-timeout at Ns; partial answer above]` marker so Claude can see the answer is incomplete.
- **Exit codes**: `0` ok, `124` timeout (hard or idle), `3` empty answer.
- **Partial-success return**: `opencode-panel.sh` and `two-source-consult.sh` ALWAYS emit a JSON envelope with whatever survived, even if N-1 models failed. The envelope's `meta` block reports `ok_count`, `total`, `min_success`, and `degraded` (true if `ok_count < min_success`). Claude should still attempt a partial reconciliation but flag the degraded coverage in its synthesis.
- **Killed marker per result**: each result carries `"killed": null | "hard" | "idle"` so Claude can see exactly which model was timed out vs. genuinely failed.

> **MANDATORY (user rule).** Whenever the user asks to consult — "consult kiro", "second opinion", "ask opencode", "what does another model think", "have opencode review this", or any equivalent — run the **full 4-model panel in parallel via `opencode-panel.sh`** (`scripts/opencode-panel.sh`: `opencode/big-pickle`, `opencode/deepseek-v4-flash-free`, `opencode/hy3-free`, `opencode/mimo-v2.5-free`). Never satisfy such a request with a single model or a serial/foreground run. The only exception is when the user *explicitly* names a single model or asks for `--quick`/`--solo` in that same request — an unqualified "consult kiro" always spawns all four.

## When to use it

Reach for OpenCode when an independent opinion is worth ~10-60s and a few credits:
- **Code review second opinion** — after your own review, or before publishing a CR.
- **LLD / HLD / design-doc review** — architecture soundness, missing NFRs, failure modes, alternative approaches.
- **Writing / doc review** — clarity, gaps, tone, whether an argument lands.
- **A decision / trade-off** — "we're choosing X over Y — poke holes in that."
- **A sanity check / tie-breaker** — Claude proposed something and the user wants a cross-check before committing.
- **Anything a different model might frame differently** — deliberately use *another model* than the current session for genuine diversity.

Don't use it for trivial questions, things Claude is already confident on, or when the user hasn't asked for and wouldn't benefit from a second pass. Use it where independence matters.

## How it works

### Single-model mode
Run the wrapper directly with a single model:

```bash
SK="$HOME/.claude/skills/consult-kiro/scripts"
bash "$SK/consult-kiro.sh" [--model <id>] [--variant <lvl>] [--file <path>] "<prompt>"
```

The wrapper shells out to `opencode run`, strips the banner + ANSI codes + status lines, and prints just the model's answer to STDOUT. A one-line meta note (`model=… variant=… time=…s rc=…`) goes to STDERR so the panel can aggregate cleanly. Verified on this machine with `opencode/big-pickle` and the other 3 free models; works for any model in `opencode models`.

### Panel mode (default for any unqualified "consult kiro")
Run `scripts/opencode-panel.sh` with the same prompt — it spawns one `opencode run` per model in parallel using bash `&` and `wait`, captures each stdout/stderr in a per-model temp file, then emits a **JSON envelope** on its own stdout:

```json
{
  "models":   ["opencode/big-pickle", "opencode/deepseek-v4-flash-free", ...],
  "results":  [
    {"model": "...", "answer": "the model text", "key_points": ["...","..."], "ok": true,  "error": null,   "time_s": 4,  "killed": null},
    {"model": "...", "answer": "",          "key_points": [],         "ok": false, "error": "...",  "time_s": 1,  "killed": null},
    {"model": "...", "answer": "partial…",  "key_points": [],         "ok": true,  "error": null,   "time_s": 420,"killed": "hard"}
  ],
  "failed":   ["..."],
  "meta":     {"ok_count": 2, "total": 4, "min_success": 2, "degraded": false}
}
```

Pass that JSON to Claude (your own session) and ask for **reconciliation**: consensus (what they all agree on), disagreements (which model said what, who's more convincing), unique insights (something only one raised), and a merged recommendation. Then **add your own (Claude's) take on top** — Claude stays primary.

### Two-source mode (OpenCode + mmx-cli)

A third path that gives you **genuine cross-tool diversity** — not just cross-model, but cross-STACK. The same prompt runs through two completely different runners, with two different system prompts, two different reliability characteristics, and two different vendors:

- **Source A — OpenCode** (`opencode run`): `openai/gpt-5` at `--variant max`, `--pure` (cross-vendor: OpenAI)
- **Source B — mmx-cli** (`mmx text chat`): `MiniMax-M3`, `--quiet --no-stream` (Mavis flagship, 1M ctx)

When they agree, you have stronger signal. When they disagree, the disagreement is meaningful — different stacks, different framings, different failure modes — not noise from N models that all run through the same harness.

```bash
SK="$HOME/.claude/skills/consult-kiro/scripts"
bash "$SK/two-source-consult.sh" \
  "Review this LLD for soundness, missing NFRs, and failure modes..."
# -> JSON envelope on stdout; pass to Claude for reconciliation.
```

Defaults (deliberate cross-vendor pair):
- OpenCode: `openai/gpt-5` at variant `max`, `--pure` (read-only)
- mmx-cli: `MiniMax-M3`, `--quiet --no-stream` (clean script output)

Override models / variant / timeout:
- `--oc-model <id>` — e.g. `minimax/MiniMax-M3`, `openai/gpt-5.1`, `opencode/big-pickle`
- `--mmx-model <id>` — e.g. `m2.7`, `m2.5`, `m2.1`, `M2-her`, or any full id
- `--variant <lvl>` — OpenCode reasoning effort (default `max`)
- `--timeout <s>` — per-source cap (default 420)
- `--no-pure` — only if you really need OpenCode to read/write (rare for a consult)

JSON envelope shape:
```json
{
  "sources": [
    {"name": "opencode", "model": "openai/gpt-5", "answer": "...", "ok": true, "error": null, "time_s": 14, "killed": null},
    {"name": "mmx",      "model": "MiniMax-M3",   "answer": "...", "ok": true, "error": null, "time_s":  5, "killed": null}
  ],
  "meta": {"ok_count": 2, "total": 2, "min_success": 1, "degraded": false}
}
```

Same reconciliation step as the 4-model panel: pass the JSON to Claude, ask for consensus / disagreements / unique insights / recommendation, add Claude's own take on top.

When to prefer two-source over the 4-model panel:
- The question is **adversarial / opinionated** (X vs Y, "is this safe?", "is this fair?") — one OpenAI + one M3 with different framings surfaces more useful disagreement than 4 same-stack free models.
- You want a **cross-vendor check** (OpenAI vs MiniMax) without paying for 4 OpenAI calls.
- You're debugging a **prompt that one runner handles differently** — JSON-mode, refusal behavior, instruction-following — and want to know if the issue is the model or the harness.

When to prefer the 4-model panel:
- You want **breadth across model families** (Big-Pickle, DeepSeek, Hy3, MiMo all see the prompt).
- Cost matters and the local free models fit — 4 free models beats 1 GPT-5 + 1 M3.

Both modes are read-only by default. Two-source mode always uses `--pure` on the OpenCode side; `mmx text chat` is naturally no-side-effect (text-only subcommand, no plugins).

### Splitting a big task across the panel (subtask decomposition)

When a single consult is too large for one model to do well in one pass — a whole design doc, a multi-file diff, a task with several independent parts — **decompose it into subtasks and fan them out, then reconcile.** Don't cram everything into one prompt and hope.

- **Split by natural seam**, not arbitrarily: per-file / per-component for a diff, per-section for a doc, per-question for a multi-part ask. Give each subtask a stable label so you can trace which model covered which piece.
- **Assign and run in parallel** — one agent per subtask (use the panel shell with a subtask list, or spawn per-part agents). Each gets a self-contained prompt with only the slice it needs.
- **Reconcile at the end**: merge the per-subtask outputs into one coherent result — dedupe overlapping findings, resolve contradictions between parts, and produce a single verdict/recommendation. The reconcile step is Claude's job; don't just concatenate the pieces.
- Keep subtask count proportional to the work (2–6 is typical). Log which parts went to which model so the user can see coverage.

### Persisting intermediate work — `.claude/knowledge` scratch
Panels and subtask runs are stateless and can produce more text than fits comfortably in one turn. When you need to hold text across steps:
- Write it under **`.claude/knowledge/`** (create the dir if missing) — one file per subtask/model, clearly named (e.g. `consult-<topic>-big-pickle.md`).
- **Clean it up once the consult is done** — delete the scratch files (or the whole `consult-<topic>-*` set) after the reconciled answer is delivered.
- Never write secrets/credentials or sensitive internal artifacts to scratch; the same privacy boundary applies (see Boundaries).

## Workflow

1. **Confirm it's worth a consult.** If the user explicitly asked ("consult kiro / second opinion"), proceed. Otherwise, when you're about to hand off a high-stakes artifact, offer it: "Want a second opinion from OpenCode before we finalize?" Don't consult reflexively.

2. **Build a self-contained prompt.** OpenCode is **stateless and isolated by default** (with `--pure`): no session history, no MCPs, no shell, no plugins — put everything it needs *in the prompt*. For a review, include the artifact inline (or use `--file` with a path the wrapper reads into the prompt). Frame it as an independent reviewer, e.g.:
   > "You are a senior reviewer giving an independent second opinion. Here is a [CR diff / LLD / doc]. Point out correctness bugs, missed edge cases, design risks, and anything unclear. Be specific and blunt; it's fine to disagree with the author. \n\n<artifact>"
   For large artifacts, write the prompt to a temp file and pass `--file`.

3. **Model + variant** — defaults are the **4-model panel at `--variant max`**; keep them unless the user asks for quick/cheap. Only change models for diversity. Drop to `low`/`medium` + `--solo`/`--quick` only for a fast sanity check. Cost note: local OpenCode free models (big-pickle, deepseek-v4-flash-free, hy3-free, mimo-v2.5-free) are free; OpenAI/MiniMax models need API keys and credit.

4. **Trust / isolation** — default **`--pure`** (read-only, no plugins, no MCP, no shell). This is the safest read-only mode. Use `--no-pure` only when the model genuinely needs to read a file from disk (rare for a consult — pass it in the prompt instead). Use `--auto` only if the user explicitly wants OpenCode to perform actions.

5. **Run it**, then **synthesize — don't just paste.** Present OpenCode's take clearly attributed ("OpenCode (<model>) flagged:"), then give *your* assessment: where you agree, where you'd push back, and the merged recommendation. The user hired Claude as primary — add judgment on top of the second opinion, don't abdicate to it.

6. **Disagreements are the point.** If OpenCode contradicts you, surface it honestly and reason about who's right rather than defaulting either way. A consult that just rubber-stamps adds nothing.

## Decide from intent when no flags are given (DEFAULT PATH)

Most invocations will be bare — "consult kiro on this", "second opinion on the LLD", "ask opencode if this CR is ok". **Do not ask the user to pick flags.** Infer every setting from the request + the artifact, using this table, then say what you chose in one line ("Running a 4-model panel at max variant, read-only…") and proceed. The user can always override.

Baseline = **panel · all 4 · variant max · --pure** (the defaults). The table only shows where intent *shifts* something off baseline:

| What you infer from the ask | mode | model(s) | variant | Notes |
|---|---|---|---|---|
| Generic "consult kiro / second opinion" (no specifics) | **panel** | big-pickle, deepseek-v4-flash-free, hy3-free, mimo-v2.5-free | max | read-only |
| "is this CR ok / review this diff" | panel | (default 4) | max | inline the diff in the prompt |
| "review this LLD / HLD / architecture / design" | panel | (default 4) | max | inline the doc in the prompt |
| "review this doc / does this writing land" | panel | (default 4) | max | inline the doc in the prompt |
| "quick / gut check / sanity check / am I overthinking" | **solo** | big-pickle | low | single model, fast |
| "settle this / X vs Y / poke holes / tie-breaker" | panel | (default 4) | max | adversarial framing |
| "debate this with me / do you actually agree" | **panel** | (default 4) | max | Claude states view first, then OpenCode panel challenges |
| Artifact large (diff/doc > ~150 lines) | (any) | prefer 1M-ctx: gpt-5.x, mimo | max | put it in a `--file` |
| **Sensitive internal code / design / PII** | panel/solo of **Mavis/M2.x only** (the local free models) | — | max | see Privacy boundary |

## Flags (explicit overrides)

Panel is the default; these tune it or drop to a single model:

- **`--model <id>`** — one model instead of the panel. Aliases above.
- **`--models a,b,c`** — override the panel membership (default `opencode/big-pickle,opencode/deepseek-v4-flash-free,opencode/hy3-free,opencode/mimo-v2.5-free`).
- **`--variant minimal|low|medium|high|max`** — reasoning depth (**default `max`**; drop to `low`/`medium` only for a quick gut check).
- **`--timeout <s>`** — per-model hard wall-clock cap (default 420; ALWAYS enforced via in-script polling + kill -TERM/-KILL, no external `timeout`/`gtimeout` needed).
- **`--idle-timeout <s>`** — kill if no new output bytes for this many seconds AFTER the first chunk (default 90; 0 disables). Catches "started but stalled".
- **`--min-success <n>`** — minimum successful answers before the panel stops warning (panel default 2, two-source default 1). Always emits JSON either way; sets `meta.degraded: true` when below threshold.
- **`--no-retry`** — disable the 1-shot retry on transient failures (`database is locked`, empty answer, connection reset).
- **`--pure` / `--no-pure`** — run without external plugins (default `--pure` for read-only safety).
- **`--auto`** — auto-approve non-denied permissions.
- **`--thinking`** — include thinking blocks in output.
- **`--file <path>`** — put a large artifact (diff, LLD, doc) in a file; the wrapper reads it into the prompt.
- **`--dir <path>`** — run in a specific working directory.
- **`--format json`** — emit raw JSON event stream (NDJSON) instead of text (for piping).
- **`--raw`** — don't strip ANSI / banner lines from text output.
- **`--solo`** — force single-model (`opencode/big-pickle`, max variant).
- **`--quick`** — fastest gut check: shorthand for `--solo --variant low`.
- Implicit: **cost awareness** — the local OpenCode free models cost nothing; OpenAI/MiniMax (non-Mavis) models need API keys + credits.

## Recipes

**Code-review second opinion** (after your own review):
```bash
SK="$HOME/.claude/skills/consult-kiro/scripts"
PROMPT="You are a senior code reviewer. Review the diff/file below for correctness,
edge cases, error handling, and security. List findings most-severe first with file:line
and a concrete failure scenario. Do not use tools.

$(cat /tmp/cr.diff)"
bash "$SK/consult-kiro.sh" --model opencode/big-pickle --variant max "$PROMPT"
```

**LLD / HLD / design-doc review** — max variant:
```bash
bash "$SK/consult-kiro.sh" --model minimax/MiniMax-M3 --variant max \
  --file /tmp/lld.md
# prompt read from --file: "Senior architect second opinion on this LLD..."
```

**Panel mode** (default for any unqualified "consult kiro"):
```bash
bash "$SK/opencode-panel.sh" --variant max --timeout 420 \
  "Review this diff for correctness, edge cases, and security. Be specific.

$(cat /tmp/cr.diff)"
# -> JSON envelope on stdout; pass to Claude for reconciliation.
```

**Quick tie-breaker / sanity check:**
```bash
bash "$SK/consult-kiro.sh" --model opencode/big-pickle --variant low \
  "We're choosing X over Y because Z. Poke holes in that."
```

## Boundaries

- **Read-only by default.** Consulting = getting advice; `--pure` strips plugins/MCP/shell. Pass everything in the prompt; do not let the model touch anything.
- **OpenCode is stateless & isolated** — no session history, no MCP, no files unless you read them into the prompt via `--file`. Always put context in the prompt.
- **Claude stays primary.** Always add your own synthesis and recommendation on top; attribute OpenCode's view clearly; never silently adopt it.
- **Costs credits + time** (for non-free models). Local OpenCode free models (big-pickle, deepseek-v4-flash-free, hy3-free, mimo-v2.5-free) are free and fast. OpenAI/MiniMax-non-Mavis models need API keys + credit. A max-variant premium panel is the priciest combo — consult where independence genuinely helps, not by reflex.
- **If a consult fails/stalls** (`database is locked`, timeout, empty answer), the wrapper retries once automatically (3s backoff). If it still fails, the panel still emits a JSON envelope with the surviving answers and a `meta.degraded: true` flag — Claude can still reconcile from what survived. `opencode run` may transiently fail under concurrent load (the panel script runs N in parallel; first run after cold start may flake); the in-script retry handles most of this.
- **Privacy — sensitive internal artifacts.** The local OpenCode free models are Mavis-managed; the OpenAI models route through OpenAI's servers. For **confidential internal code, unreleased designs, security details, or anything PII/ITAR**, prefer **Mavis/M2.x models only** (the local free models) and say so; never put secrets/credentials in a prompt regardless of model; when unsure whether an artifact is sensitive, default to Mavis-local and flag it to the user.
- **Requires `opencode` binary at `/Users/harshkashyap/.opencode/bin/opencode`** (v1.18.11+). Verify with `opencode --version`. Run `$OC models` to list available models on this machine.
- **CLI quirk to remember:** `--file` is array-typed; the wrapper reads the file into the prompt and passes the prompt as the first positional, so this is handled correctly.
- **Why the name is "consult-kiro":** preserved for slash-command muscle memory. The original skill wrapped Kiro CLI; the user migrated to OpenCode. The scripts internally use `opencode run`, not `kiro-cli chat`.

## File layout

```
consult-kiro/
├── SKILL.md                              ← this file
├── scripts/
│   ├── consult-kiro.sh                   ← single-model wrapper (opencode run)
│   ├── opencode-panel.sh                 ← N-model parallel panel (JSON envelope)
│   ├── consult-mmx.sh                    ← single-model mmx-cli wrapper
│   └── two-source-consult.sh             ← parallel OpenCode + mmx-cli (JSON envelope)
└── references/
    └── opencode-headless-reference.md    ← full OpenCode + mmx-cli flag/model/quirk reference
```
