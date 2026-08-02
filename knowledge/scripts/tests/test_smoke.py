"""Smoke tests: ensure the package imports and the CLI parses without error."""


def test_imports():
    import mavis_knowledge

    assert mavis_knowledge.__version__


def test_cli_help_runs(capsys):
    from mavis_knowledge.cli import _build_parser

    parser = _build_parser()
    with __import__("pytest").raises(SystemExit):
        parser.parse_args(["--help"])
    # argparse writes --help to stdout
    captured = capsys.readouterr()
    assert "usage:" in captured.out.lower() or "usage:" in captured.err.lower()


def test_cli_version_runs(capsys):
    from mavis_knowledge.cli import _build_parser

    parser = _build_parser()
    with __import__("pytest").raises(SystemExit):
        parser.parse_args(["--version"])
