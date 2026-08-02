"""Allow `python -m mavis_knowledge` to work the same as the CLI entry point."""

from mavis_knowledge.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
