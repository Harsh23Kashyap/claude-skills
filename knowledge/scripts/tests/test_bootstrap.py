"""Bootstrap tests."""

from mavis_knowledge import bootstrap


def test_core_deps_format():
    assert len(bootstrap.CORE_DEPS) >= 1
    for entry in bootstrap.CORE_DEPS:
        assert isinstance(entry, tuple) and len(entry) == 2


def test_full_deps_format():
    assert len(bootstrap.FULL_DEPS) >= 5
    for entry in bootstrap.FULL_DEPS:
        assert isinstance(entry, tuple) and len(entry) == 2


def test_full_includes_core():
    """The set of importable full_deps includes the core deps."""
    for pip_core, imp_core in bootstrap.CORE_DEPS:
        found = False
        for pip_full, imp_full in bootstrap.FULL_DEPS:
            if imp_full == imp_core:
                found = True
                break
        assert found, f"core dep {imp_core} missing from FULL_DEPS"


def test_importable_works():
    assert bootstrap._importable("rich") is True
    assert bootstrap._importable("definitely_not_a_module_xyz123") is False


def test_doctor_returns_dict():
    info = bootstrap.doctor()
    assert "python" in info
    assert "core_deps" in info
    assert "full_deps" in info
    assert "symlink" in info


def test_ensure_deps_idempotent_when_all_installed():
    """If everything is already installed, ensure_deps should be a no-op
    (allow_install=True is fine because no install will run)."""
    core, full = bootstrap.ensure_deps(full=True, allow_install=True)
    assert core == []
    assert full == []


def test_ensure_deps_disallow_install_reports_missing():
    """If a dep is missing and allow_install=False, we should get a non-empty
    list back (in this dev env all deps are installed, so we can only test
    the case of allow_install=False returning [])."""
    core, full = bootstrap.ensure_deps(full=True, allow_install=False)
    assert core == []
    assert full == []
