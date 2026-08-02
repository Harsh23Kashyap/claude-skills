---
name: sync-skills
description: Keep the skill folders for Cursor, Claude Code, Gemini, OpenCode, and Codex in sync with a single master at ~/.local/share/ai-skills. Use when the user asks to sync skills, mirror skills across tools, update all skill folders, fix out-of-sync skills, or set up a shared skill library.
---

# sync-skills

One master, five mirrors. The source of truth lives at `~/.local/share/ai-skills`. Whenever a skill is added or edited there, the same content is pushed to every tool folder.

## When to use

Trigger this skill when the user says any of:

- "sync skills across cursor/claude/gemini/opencode/codex"
- "update all skill folders"
- "my skills are out of sync"
- "mirror skills to other tools"
- "create a new skill" (use `sync-skills add <name>`)

## Workflow

1. Run a status check first to surface drift:

   ```bash
   sync-skills status
   ```

2. If anything is `drifted` or `missing`, push the master to all mirrors:

   ```bash
   sync-skills sync
   ```

3. On a brand-new machine (or first time), seed the master from whatever skills already exist in any tool folder, then sync:

   ```bash
   sync-skills doctor        # interactive; add -y to skip the prompt
   ```

4. To scaffold a new skill:

   ```bash
   sync-skills add my-new-skill --force
   sync-skills sync
   ```

5. The watcher is auto-installed via launchd. To debug:

   ```bash
   sync-skills-watch --foreground
   tail -f ~/.local/share/ai-skills/.watcher.log
   ```

## Scope

| Tool      | Mirror path                  |
|-----------|------------------------------|
| Cursor    | `~/.cursor/skills`           |
| Claude    | `~/.claude/skills`           |
| Gemini    | `~/.gemini/skills`           |
| OpenCode  | `~/.opencode/skills`         |
| Codex     | `~/.codex/skills`            |
| Master    | `~/.local/share/ai-skills`   |

## Conflict policy

When the same skill exists in multiple tools, the version with the newest modification time wins during the first import (`sync-skills doctor`). After that, the master wins unconditionally.

Tool-specific overrides via `*.local.md` files are preserved (never overwritten or copied).

## Out of scope

This skill only syncs the `skills/` folders. It does not touch:

- `.cursor/skills-cursor/` (Cursor-internal skills)
- `.minimax/.builtin-skills/`
- `.browseros/skills/builtin/`
- Plugins, agents, harnesses, or memory folders

Use the original per-tool mechanisms for those.
