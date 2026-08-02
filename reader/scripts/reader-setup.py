#!/usr/bin/env python3
"""reader-setup.py — Setup and health check for /reader skill.

Usage:
  python3 reader-setup.py --setup     First-time install (venv + packages)
  python3 reader-setup.py --health    Check Python/system deps, output JSON for Claude

Run with system Python (not the venv), e.g.:
  python3.13 ~/.claude/skills/reader/scripts/reader-setup.py --setup
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).parent.parent
VENV = SKILL_ROOT / ".venv"
VENV_PY = VENV / "bin" / "python3"
VENV_PIP = VENV / "bin" / "pip"

GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
BOLD = "\033[1m"
RESET = "\033[0m"

# ── Package manifest ───────────────────────────────────────────────────────
PACKAGES = [
    # (import_name, pip_name, version_hint, what_breaks_without_it)
    ("fitz",      "pymupdf",      ">=1.20",  "PDF text extraction"),
    ("docx",      "python-docx",  ">=1.0",   ".docx → markdown conversion"),
    ("openpyxl",  "openpyxl",     ">=3.0",   ".xlsx/.numbers → markdown conversion"),
    ("pptx",      "python-pptx",  ">=1.0",   ".pptx → markdown conversion"),
    ("PIL",       "Pillow",       ">=9.0",   "Image metadata extraction (PNG/JPG/GIF/TIFF/BMP/WebP)"),
    ("py7zr",     "py7zr",        ">=0.20",  ".7z archive extraction"),
    ("fpdf",      "fpdf2",        ">=2.7",   "PDF test file generation (test only)"),
    ("yaml",      "PyYAML",       ">=6.0",   "YAML file pass-through validation"),
    ("tomlkit",   "tomlkit",      ">=0.11",  "TOML file pass-through validation"),
    ("whisper",   "openai-whisper", ">=20250625", "Audio/video transcription (small model)"),
]

# ── System tool manifest ────────────────────────────────────────────────────
SYSTEM_TOOLS = [
    # (name, expected_path, what_breaks_without_it)
    ("pandoc",    "/opt/homebrew/bin/pandoc",    "PDF fallback conversion; alternative text extraction"),
    ("sips",      "/usr/bin/sips",               "HEIC/HEIF → JPEG conversion before Pillow reads it"),
    ("textutil",  "/usr/bin/textutil",           ".doc/.ppt/.xls/.rtf legacy Office conversion"),
    ("mdls",      "/usr/bin/mdls",               "Media file metadata (.mp4/.mov/.mp3/.wav etc.)"),
    ("osascript", "/usr/bin/osascript",          ".pages/.key/.numbers iWork export via AppleScript"),
    ("security",  "/usr/bin/security",           ".mobileprovision certificate decode"),
    ("ffmpeg",    "/opt/homebrew/bin/ffmpeg",    "Video audio extraction for Whisper transcription"),
]

# ── MCP server manifest (checked by Claude, not Python) ────────────────────
MCP_SERVERS = [
    {
        "id":       "apple-fetch",
        "name":     "Apple Fetch",
        "modes":    "Mode 6 (URL fetching)",
        "impact":   "Cannot read URLs or Apple internal web pages",
        "install":  "claude mcp add apple-fetch",
        "doc":      "mcp.genai.apple.com → apple-fetch",
    },
    {
        "id":       "confluence-sd",
        "name":     "Confluence SD",
        "modes":    "Mode 7 (Confluence SD pages)",
        "impact":   "Cannot read confluence.sd.apple.com pages",
        "install":  "claude mcp add confluence",
        "doc":      "Auto-auth via Westgate for confluence.sd.apple.com",
    },
    {
        "id":       "confluence-corp",
        "name":     "Confluence Corp",
        "modes":    "Mode 8 (Confluence Corp pages)",
        "impact":   "Cannot read confluence.corp.apple.com pages",
        "install":  "claude mcp add confluence",
        "doc":      "Personal token required — see confluence-corp README",
    },
    {
        "id":       "radar-mcp-server",
        "name":     "Radar",
        "modes":    "Mode 9 (Radar tickets)",
        "impact":   "Cannot read or search Radar tickets",
        "install":  "claude mcp add radar",
        "doc":      "Requires Apple Connect credentials",
    },
    {
        "id":       "bandicoot",
        "name":     "Bandicoot",
        "modes":    "Mode 10 (.acp traces) + Mode 10a (crash/IPS)",
        "impact":   "Cannot decode ACP trace files or symbolicate crash dumps",
        "install":  "Provided by spark plugin — install via plugin marketplace",
        "doc":      "Three families: trace (bct_trace_*), crash (bct_crash_*), devito (bct_devito_*)",
    },
    {
        "id":       "swe-codesearch",
        "name":     "SWE Codesearch",
        "modes":    "Mode 11 (code search)",
        "impact":   "Cannot search Apple internal codebases",
        "install":  "claude mcp add swe-codesearch",
        "doc":      "Requires VPN + Apple internal access",
    },
]

# Coming soon (pending Apple approval) — not in health check yet
_COMING_SOON_MCPS = [
    {"name": "Webex MCP",  "why": "Webex meeting API — pending Apple approval"},
    {"name": "Slack MCP",  "why": "Slack channels/threads — pending Apple approval"},
    {"name": "Mail MCP",   "why": "Email threads — pending Apple approval"},
]


# ── Helpers ────────────────────────────────────────────────────────────────

def find_python() -> tuple[str, str]:
    """Find best Python 3.x (prefer 3.13, avoid 3.14 — broken ensurepip on macOS)."""
    for candidate in ["python3.13", "python3.12", "python3.11", "python3"]:
        path = shutil.which(candidate)
        if not path:
            continue
        result = subprocess.run([path, "--version"], capture_output=True, text=True)
        ver = result.stdout.strip() or result.stderr.strip()
        major, minor = [int(x) for x in ver.split()[1].split(".")[:2]]
        if major == 3 and minor == 14:
            print(f"{YELLOW}⚠  Skipping {candidate} ({ver}) — Python 3.14 has broken ensurepip on macOS{RESET}")
            continue
        if major == 3 and minor >= 11:
            return path, ver
    raise RuntimeError("No suitable Python found (need 3.11+, not 3.14)")


def check_tool(name: str, expected_path: str) -> tuple[bool, str]:
    """Check if a system tool exists at expected path or anywhere in PATH."""
    if Path(expected_path).exists():
        return True, expected_path
    found = shutil.which(name)
    if found:
        return True, found
    return False, ""


def check_package(import_name: str) -> tuple[bool, str]:
    """Check if a Python package is importable in the venv."""
    if not VENV_PY.exists():
        return False, "venv missing"
    result = subprocess.run(
        [str(VENV_PY), "-c",
         f"import {import_name}; import importlib.metadata as m\n"
         f"try: print(m.version('{import_name}'))\n"
         f"except: print('ok')"],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        return True, result.stdout.strip()
    return False, result.stderr.splitlines()[0] if result.stderr else "not found"


# ── Setup ──────────────────────────────────────────────────────────────────

def cmd(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    print(f"  {CYAN}$ {' '.join(args)}{RESET}")
    return subprocess.run(args, **kwargs)


def run_setup() -> int:
    print(f"\n{BOLD}Reader Skill — First-Time Setup{RESET}")
    print(f"Skill root: {SKILL_ROOT}\n")

    # ── Step 1: Find Python ─────────────────────────────────────────────
    print(f"{BOLD}Step 1: Locate Python{RESET}")
    try:
        py_path, py_ver = find_python()
        print(f"  {GREEN}✅ Using {py_path} ({py_ver}){RESET}")
    except RuntimeError as e:
        print(f"  {RED}❌ {e}{RESET}")
        print(f"  Install Python 3.13: brew install python@3.13")
        return 1

    # ── Step 2: Create venv ─────────────────────────────────────────────
    print(f"\n{BOLD}Step 2: Create dedicated venv{RESET}")
    print(f"  Target: {VENV}")
    if VENV.exists():
        print(f"  {YELLOW}⚠  Venv already exists — skipping creation{RESET}")
        print(f"  Run with --force to recreate: --setup --force")
    else:
        # NOTE: --system-site-packages is required at Apple because the fresh
        # venv pip points to pypi.apple.com which fails SSL cert verification
        # on a clean venv (no Apple CA bundle). Inheriting system site-packages
        # gives us pre-installed docx/Pillow and lets us install the rest with
        # --trusted-host pypi.apple.com.
        result = cmd(
            [py_path, "-m", "venv", "--system-site-packages", str(VENV)],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print(f"  {RED}❌ venv creation failed:{RESET}")
            print(f"     {result.stderr}")
            return 1
        print(f"  {GREEN}✅ Venv created{RESET}")

    # Verify pip works
    result = cmd([str(VENV_PIP), "--version"], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  {RED}❌ pip not working in venv:{RESET} {result.stderr}")
        return 1
    print(f"  {GREEN}✅ pip ready: {result.stdout.strip()}{RESET}")

    # ── Step 3: Install packages ────────────────────────────────────────
    print(f"\n{BOLD}Step 3: Install Python packages{RESET}")
    print(f"  {YELLOW}Note: Using --trusted-host pypi.apple.com to bypass SSL cert issue{RESET}")
    print(f"  {YELLOW}      (Apple's internal PyPI proxy uses a self-signed cert){RESET}")

    pip_names = [pkg for _, pkg, _, _ in PACKAGES]
    result = cmd(
        [str(VENV_PIP), "install", "--trusted-host", "pypi.apple.com", "-q"] + pip_names,
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        stderr = result.stderr
        print(f"  {RED}❌ pip install failed:{RESET}")
        # Show only the ERROR lines
        for line in stderr.splitlines():
            if "ERROR" in line or "error" in line.lower():
                print(f"     {line}")
        print(f"\n  {YELLOW}Troubleshooting:{RESET}")
        print(f"  1. Are you on Apple VPN/network? pypi.apple.com requires it.")
        print(f"  2. Try manually: {VENV_PIP} install --trusted-host pypi.apple.com pymupdf")
        print(f"  3. If SSL still fails, add to pip.conf: [global] trusted-host = pypi.apple.com")
        return 1

    print(f"  {GREEN}✅ All packages installed{RESET}")

    # ── Step 4: System tools check ──────────────────────────────────────
    print(f"\n{BOLD}Step 4: Check system tools{RESET}")
    missing = []
    for name, path, impact in SYSTEM_TOOLS:
        ok, found = check_tool(name, path)
        if ok:
            print(f"  {GREEN}✅ {name}{RESET} → {found}")
        else:
            print(f"  {YELLOW}⚠  {name}{RESET} → not found  ({impact})")
            missing.append(name)

    if missing:
        print(f"\n  {YELLOW}Missing tools (install if needed):{RESET}")
        if "pandoc" in missing:
            print(f"    brew install pandoc")
        if "ffmpeg" in missing:
            print(f"    brew install ffmpeg   ← required for video audio extraction (Whisper)")

    # ── Step 5: Whisper model check ─────────────────────────────────────
    print(f"\n{BOLD}Step 5: Whisper model (small){RESET}")
    whisper_cache = Path.home() / ".cache" / "whisper" / "small.pt"
    if whisper_cache.exists():
        size_mb = whisper_cache.stat().st_size / 1_048_576
        print(f"  {GREEN}✅ Model cached{RESET} → {whisper_cache} ({size_mb:.0f} MB)")
    else:
        print(f"  {YELLOW}⚠  Model not downloaded{RESET}")
        print(f"  The Whisper small model (~461MB) must be downloaded outside Apple's network")
        print(f"  (Azure CDN is blocked on Apple's internal proxy).\n")
        print(f"  {CYAN}Download command (run on non-Apple-proxied network or at home):{RESET}")
        print(f"    mkdir -p ~/.cache/whisper")
        print(f"    curl -L 'https://openaipublic.azureedge.net/main/whisper/models/")
        print(f"    9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt'")
        print(f"    -o ~/.cache/whisper/small.pt")
        print(f"\n  Or copy small.pt from another machine to ~/.cache/whisper/")
        print(f"  Without the model, media files fall back to mdls metadata only.")

    # ── Step 6: MCP setup guidance ──────────────────────────────────────
    print(f"\n{BOLD}Step 6: MCP Server Setup{RESET}")
    print(f"  Run the interactive MCP setup wizard:")
    print(f"  {CYAN}claude mcp-setup{RESET}")
    print(f"  Then select: apple-fetch, radar, swe-codesearch, confluence\n")
    print(f"  Or install individually:")
    for s in MCP_SERVERS:
        if s["id"] != "bandicoot":  # bandicoot is plugin-provided
            print(f"  {CYAN}{s['install']}{RESET}  ({s['name']})")
    print(f"\n  {YELLOW}Bandicoot:{RESET} provided by the spark plugin — install from the plugin marketplace")
    print(f"  {YELLOW}Confluence Corp:{RESET} requires a personal access token from confluence.corp.apple.com")
    print(f"\n  {YELLOW}Coming soon (pending Apple approval):{RESET} Webex, Slack, Mail MCP integrations")
    print(f"  Webex recordings today: download .mp4 from the Webex player → /reader meeting.mp4")
    print(f"\n  Verify: {CYAN}claude mcp list{RESET}")

    # ── Done ─────────────────────────────────────────────────────────────
    print(f"\n{BOLD}{'='*60}{RESET}")
    print(f"{GREEN}{BOLD}Setup complete!{RESET} Run health check: {CYAN}/reader --health{RESET}")
    return 0


# ── Health check ────────────────────────────────────────────────────────────

def _run_webex_version(bin_path: Path) -> str | None:
    try:
        r = subprocess.run([str(bin_path), "--version"], capture_output=True, text=True, timeout=5)
        return r.stdout.strip() or r.stderr.strip() or "ok"
    except Exception:
        return None


def run_health() -> int:
    """Check Python/system health. Outputs JSON consumed by Claude's --health mode."""
    results: dict = {
        "venv": {},
        "packages": {},
        "system_tools": {},
        "mcp_servers": MCP_SERVERS,  # Claude fills in connected status
    }

    # Venv
    venv_ok = VENV_PY.exists()
    results["venv"] = {
        "path": str(VENV),
        "ok": venv_ok,
        "python": str(VENV_PY) if venv_ok else None,
    }

    # Packages
    for import_name, pip_name, _, impact in PACKAGES:
        ok, ver = check_package(import_name)
        results["packages"][pip_name] = {
            "ok": ok,
            "version": ver if ok else None,
            "impact": impact,
        }

    # System tools
    for name, expected_path, impact in SYSTEM_TOOLS:
        ok, found = check_tool(name, expected_path)
        results["system_tools"][name] = {
            "ok": ok,
            "path": found if ok else None,
            "impact": impact,
        }

    # Whisper model — check bundled location first, then system cache
    whisper_bundled = SKILL_ROOT / "models" / "whisper" / "small.pt"
    whisper_cache = Path.home() / ".cache" / "whisper" / "small.pt"
    whisper_cache_exists = whisper_bundled.exists() or whisper_cache.exists()
    whisper_active = whisper_bundled if whisper_bundled.exists() else whisper_cache
    results["whisper_model"] = {
        "ok": whisper_cache_exists,
        "path": str(whisper_active) if whisper_cache_exists else None,
        "bundled": whisper_bundled.exists(),
        "size_mb": round(whisper_active.stat().st_size / 1_048_576) if whisper_cache_exists else None,
        "impact": "Audio/video transcription unavailable — media falls back to mdls metadata only",
        "download": (
            "mkdir -p ~/.cache/whisper && "
            "curl -L 'https://openaipublic.azureedge.net/main/whisper/models/"
            "9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt' "
            "-o ~/.cache/whisper/small.pt"
        ),
    }

    # Coming-soon MCPs (not yet approved)
    results["coming_soon"] = [{"name": m["name"], "why": m["why"]} for m in _COMING_SOON_MCPS]

    print(json.dumps(results, indent=2))
    return 0


# ── Pretty health report (for direct terminal use) ─────────────────────────

def print_health_report() -> int:
    """Human-readable health table (used when --health --pretty is passed)."""
    print(f"\n{BOLD}Reader Skill — Health Report{RESET}\n")

    all_ok = True

    # Venv
    print(f"{BOLD}Python Environment{RESET}")
    venv_ok = VENV_PY.exists()
    status = f"{GREEN}✅ OK{RESET}" if venv_ok else f"{RED}❌ MISSING{RESET}"
    print(f"  {status}  venv at {VENV}")
    if not venv_ok:
        print(f"         → Run: python3 {__file__} --setup")
        all_ok = False
    print()

    # Packages
    print(f"{BOLD}Python Packages  (venv: {VENV}){RESET}")
    header = f"  {'Package':<20} {'Status':<14} {'Version':<14} Impact"
    print(header)
    print("  " + "-" * 80)
    for import_name, pip_name, _, impact in PACKAGES:
        ok, ver = check_package(import_name)
        tag = f"{GREEN}✅ installed{RESET}" if ok else f"{RED}❌ missing  {RESET}"
        ver_str = ver[:12] if ok else ""
        print(f"  {pip_name:<20} {tag}  {ver_str:<14} {impact}")
        if not ok:
            all_ok = False
    print()

    # System tools
    print(f"{BOLD}System Tools{RESET}")
    print(f"  {'Tool':<14} {'Status':<14} {'Path':<32} Impact")
    print("  " + "-" * 80)
    for name, expected_path, impact in SYSTEM_TOOLS:
        ok, found = check_tool(name, expected_path)
        tag = f"{GREEN}✅ found   {RESET}" if ok else f"{YELLOW}⚠  missing {RESET}"
        path_str = (found[:30] + "..") if ok and len(found) > 30 else (found or "")
        print(f"  {name:<14} {tag}  {path_str:<32} {impact}")
        if not ok:
            all_ok = False
    print()

    # Whisper model — check bundled location first, then system cache
    print(f"{BOLD}Whisper Model (speech transcription){RESET}")
    whisper_bundled = SKILL_ROOT / "models" / "whisper" / "small.pt"
    whisper_cache = Path.home() / ".cache" / "whisper" / "small.pt"
    whisper_active = whisper_bundled if whisper_bundled.exists() else whisper_cache
    if whisper_active.exists():
        size_mb = whisper_active.stat().st_size / 1_048_576
        source = "bundled in skill ✔ ships with zip" if whisper_bundled.exists() else "system cache"
        print(f"  {GREEN}✅ small model ({source}){RESET}  ({size_mb:.0f} MB)  → {whisper_active}")
        print(f"  Audio/video: .mp3 .wav .m4a .aac .flac .ogg .mp4 .mov .avi .mkv .webex → full transcript")
    else:
        print(f"  {YELLOW}⚠  small.pt not found{RESET}  → media files fall back to mdls metadata only")
        print(f"  Download on a non-Apple-proxied network (Azure CDN blocked internally):")
        print(f"  {CYAN}mkdir -p ~/.cache/whisper{RESET}")
        print(f"  {CYAN}curl -L 'https://openaipublic.azureedge.net/main/whisper/models/")
        print(f"  9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt'")
        print(f"  -o ~/.cache/whisper/small.pt{RESET}")
        print(f"  Or copy small.pt into: {whisper_bundled}")
    print()

    # Coming soon
    print(f"{BOLD}Coming Soon (pending Apple approval){RESET}")
    for m in _COMING_SOON_MCPS:
        print(f"  {YELLOW}🔜  {m['name']:<20}{RESET}  {m['why']}")
    print(f"  Webex recordings today: download .mp4 → /reader meeting.mp4")
    print()
    print(f"{BOLD}MCP Servers{RESET}  {YELLOW}(connectivity checked by Claude at runtime){RESET}")
    print(f"  {'Server':<22} {'Modes':<28} Impact if missing")
    print("  " + "-" * 80)
    for s in MCP_SERVERS:
        print(f"  {s['name']:<22} {s['modes']:<28} {s['impact']}")
    print(f"\n  Check live status: run {CYAN}/reader --health{RESET} (Claude probes each MCP)")
    print()

    # Summary
    print("=" * 60)
    if all_ok:
        print(f"{GREEN}{BOLD}All local dependencies OK{RESET}")
    else:
        print(f"{YELLOW}{BOLD}Some dependencies missing — run /reader --setup{RESET}")

    return 0 if all_ok else 1


# ── Main ────────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Reader skill setup and health check")
    parser.add_argument("--setup",  action="store_true", help="First-time setup (venv + packages)")
    parser.add_argument("--health", action="store_true", help="Health check (JSON output for Claude)")
    parser.add_argument("--pretty", action="store_true", help="Human-readable health report (use with --health)")
    parser.add_argument("--force",  action="store_true", help="Force recreate venv even if it exists")
    args = parser.parse_args()

    if args.force and VENV.exists() and args.setup:
        import shutil as sh
        print(f"{YELLOW}Removing existing venv at {VENV}{RESET}")
        sh.rmtree(str(VENV))

    if args.setup:
        return run_setup()
    if args.health and args.pretty:
        return print_health_report()
    if args.health:
        return run_health()

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
