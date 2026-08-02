"""mavis-knowledge: persistent codebase memory.

Companion to the `knowledge` skill. Builds and queries a local index of a
repository (chunks, embeddings, symbols, imports) so the assistant can resume
understanding without rereading the whole tree.

Subcommands are dispatched by `cli.main()`. Each subcommand is implemented in
its own module: `storage`, `scanner`, `ignore`, `config`, `status`, ...
"""

__version__ = "0.1.0"
