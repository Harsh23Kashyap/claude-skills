# mavis_knowledge (skill-internal)

Python implementation of the `knowledge` skill. NOT a separate installable
package — lives entirely under `~/.claude/skills/knowledge/`.

## Run

```sh
# Easiest — works from any directory after first run:
mavis-knowledge status

# Or the full path (always works):
~/.claude/skills/knowledge/bin/mavis-knowledge status

# Or directly via Python:
cd ~/.claude/skills/knowledge/scripts
python3 -m mavis_knowledge status
```

## First-run bootstrap

On first invocation the bin script:

1. Detects missing deps (rich, tree-sitter, sentence-transformers, torch,
   sqlite-vec, etc.)
2. `pip install`s them into the user's Python environment
3. Creates a symlink at `~/.local/bin/mavis-knowledge` (if `~/.local/bin`
   exists and is on PATH)
4. Runs the requested command

Subsequent runs are no-ops for the bootstrap. To skip the auto-install:
`MAVIS_KNOWLEDGE_SKIP_INSTALL=1 mavis-knowledge ...`

Explicit commands:

```sh
mavis-knowledge doctor          # show what's installed
mavis-knowledge install         # force re-bootstrap
```

## Layout

```
mavis_knowledge/
  cli.py         argparse dispatch
  bootstrap.py   first-run dep install + symlink
  storage.py     .claude/knowledge/ dir + sqlite connection
  config.py      config.json load/save
  ignore.py      gitignore + ignore.txt + built-in defaults
  scanner.py     walk files, apply ignore
  status.py      status command
  ignore_cmd.py  ignore add/remove/list/reset
  map.py         repo map generator
  register.py    AGENTS.md / HANDOFF.md pointer writer
  chunk.py       tree-sitter chunking
  embed.py       sentence-transformers wrapper
  indexer.py     full + delta index orchestration
  search.py      hybrid retrieval (RRF over vec + BM25)
  symbols.py     symbol table extraction
  imports.py     import extraction
  symbol_lookup.py  exact symbol lookup
  graph.py       deps / impact queries
  pack.py        context pack builder
  read_repo.py   high-level "understand X" command
  schema.py      sqlite schema + migrations
  eval.py        eval set runner
```

## Tests

```sh
cd ~/.claude/skills/knowledge/scripts
python3 -m pytest tests/ -q
```
