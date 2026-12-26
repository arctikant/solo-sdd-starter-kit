#!/usr/bin/env python3
"""Zero-dependency workspace symlink linker for an SDD knowledge base."""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import sys

ADR_FILE_RE = re.compile(r"^\d{4}-.+\.md$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
BOOTSTRAP_EXAMPLE_NOTE_RE = re.compile(r"\(Unconfigured\s*[—–-]\s*includes worked[^)]*\)")
SPEC_PLACEHOLDER_ROW = "| *(None yet — run `sdd-init` or copy `specs/template.md`)* | — | — | — |"
ADR_PLACEHOLDER_ROW = "| *(None yet)* | — | — |"

IGNORED_SIBLING_DIRS = {
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    "coverage",
    "target",
    "out",
    "vendor",
}


def discover_sibling_dirs(ws_root: pathlib.Path, exclude_name: str) -> list[str]:
    """Return sorted non-hidden sibling directory names under ws_root."""
    if not ws_root.is_dir():
        return []
    return sorted(
        child.name
        for child in ws_root.iterdir()
        if child.is_dir()
        and not child.name.startswith(".")
        and child.name != exclude_name
        and child.name not in IGNORED_SIBLING_DIRS
    )


def resolve_workspace_root(docs_root: pathlib.Path) -> pathlib.Path | None:
    """Resolve and safety-check the parent workspace root before writing symlinks."""
    if docs_root.name != "docs":
        print(
            f"Error: Expected this repository to be located at '<workspace>/docs' "
            f"(current folder name: '{docs_root.name}').\n"
            f"Move or clone it to '<workspace>/docs' and run 'python3 docs/scripts/bootstrap.py'.",
            file=sys.stderr,
        )
        return None

    return docs_root.parent


def create_relative_symlink(
    ws_root: pathlib.Path,
    name: str,
    rel_target: str,
    *,
    force: bool,
    dry_run: bool,
) -> tuple[bool, bool, bool]:
    """Create a relative symlink at ws_root/name -> rel_target.

    Returns (ok, warned, ready).
    """
    link_path = ws_root / name
    target_abs = (ws_root / rel_target).resolve()

    if not target_abs.exists():
        print(f"  [ERR]  {name}: target '{target_abs}' does not exist", file=sys.stderr)
        return False, False, False

    if os.path.lexists(link_path):
        if link_path.is_symlink():
            raw_existing = os.readlink(link_path)
            is_relative = not os.path.isabs(raw_existing)
            existing_abs = (
                (ws_root / raw_existing).resolve()
                if is_relative
                else pathlib.Path(raw_existing).resolve()
            )
            if is_relative and existing_abs == target_abs:
                print(f"  [OK]   {name} -> {raw_existing} (already linked)")
                return True, False, True
            if not is_relative and existing_abs == target_abs and not force:
                print(
                    f"  [WARN] {name} uses a non-portable absolute symlink ('{raw_existing}') and was left untouched "
                    f"(re-run with --force to convert to relative '{rel_target}')"
                )
                return True, True, True
        elif link_path.is_dir():
            print(
                f"  [WARN] {name} is a real directory at '{link_path}' and was left untouched "
                f"(merge or remove it manually, then re-run)"
            )
            return True, True, False

        if not force:
            print(
                f"  [WARN] {name} already exists at '{link_path}' and was left untouched "
                f"(re-run with --force to replace)"
            )
            return True, True, False

        if dry_run:
            print(f"  [DRY]  replace {name} -> {rel_target}")
            return True, False, True

        link_path.unlink()
        action_suffix = " (replaced)"
    else:
        if dry_run:
            print(f"  [DRY]  {name} -> {rel_target}")
            return True, False, True
        action_suffix = ""

    try:
        link_path.symlink_to(rel_target, target_is_directory=target_abs.is_dir())
    except OSError as exc:
        flag = " /D" if target_abs.is_dir() else ""
        print(f"  [ERR]  Failed to create symlink '{link_path}' -> '{rel_target}': {exc}", file=sys.stderr)
        print(
            f"         On Windows, enable Developer Mode or run in an elevated cmd prompt:\n"
            f'         mklink{flag} "{link_path}" "{rel_target}"',
            file=sys.stderr,
        )
        return False, False, False

    print(f"  [LINK] {name} -> {rel_target}{action_suffix}")
    return True, False, True


def clean_worked_examples(docs_root: pathlib.Path, *, dry_run: bool) -> None:
    """Remove starter worked-example spec/ADR files and reset their README.md rows."""
    specs_dir = docs_root / "specs"
    adrs_dir = docs_root / "adrs"
    example_specs = sorted(specs_dir.glob("example_*.md")) if specs_dir.is_dir() else []
    example_adrs = sorted(adrs_dir.glob("*-example-*.md")) if adrs_dir.is_dir() else []

    for example_path in example_specs + example_adrs:
        rel = example_path.relative_to(docs_root)
        if dry_run:
            print(f"  [DRY]  remove {rel}")
        else:
            example_path.unlink()
            print(f"  [CLEAN] removed {rel}")

    readme_path = docs_root / "README.md"
    readme_changed = False
    if readme_path.is_file():
        original = readme_path.read_text()
        has_trailing_newline = original.endswith("\n")
        lines = original.splitlines()

        has_real_specs = specs_dir.is_dir() and any(
            p.name != "template.md" and not p.name.startswith("example_")
            for p in specs_dir.glob("*.md")
        )
        has_real_adrs = adrs_dir.is_dir() and any(
            ADR_FILE_RE.match(p.name) and "-example-" not in p.name
            for p in adrs_dir.glob("*.md")
        )

        # Scan outside fenced blocks first to detect existing placeholder rows.
        fence_char = ""
        fence_len = 0
        non_fenced_lines: list[str] = []
        for line in lines:
            match = FENCE_RE.match(line)
            if match:
                marker = match.group(1)
                if not fence_char:
                    fence_char = marker[0]
                    fence_len = len(marker)
                    continue
                if marker[0] == fence_char and len(marker) >= fence_len and line.strip() == marker:
                    fence_char = ""
                    fence_len = 0
                    continue
            if not fence_char:
                non_fenced_lines.append(line)

        spec_placeholder_present = any(
            line.strip().startswith("| *(None yet") and "specs/template.md" in line
            for line in non_fenced_lines
        )
        adr_placeholder_present = any(
            line.strip() == ADR_PLACEHOLDER_ROW for line in non_fenced_lines
        )

        fence_char = ""
        fence_len = 0
        replaced_spec = False
        replaced_adr = False
        new_lines: list[str] = []
        for line in lines:
            match = FENCE_RE.match(line)
            if match:
                marker = match.group(1)
                if not fence_char:
                    fence_char = marker[0]
                    fence_len = len(marker)
                elif marker[0] == fence_char and len(marker) >= fence_len and line.strip() == marker:
                    fence_char = ""
                    fence_len = 0
                new_lines.append(line)
                continue

            if not fence_char and "**Bootstrap Status**:" in line and BOOTSTRAP_EXAMPLE_NOTE_RE.search(line):
                new_lines.append(BOOTSTRAP_EXAMPLE_NOTE_RE.sub("(Unconfigured)", line))
                readme_changed = True
                continue

            if not fence_char and "(./specs/example_" in line and line.lstrip().startswith("|"):
                readme_changed = True
                if not has_real_specs and not spec_placeholder_present and not replaced_spec:
                    new_lines.append(SPEC_PLACEHOLDER_ROW)
                    replaced_spec = True
                continue

            if not fence_char and "(./adrs/" in line and "-example-" in line and line.lstrip().startswith("|"):
                readme_changed = True
                if not has_real_adrs and not adr_placeholder_present and not replaced_adr:
                    new_lines.append(ADR_PLACEHOLDER_ROW)
                    replaced_adr = True
                continue

            new_lines.append(line)

        if readme_changed:
            if dry_run:
                print("  [DRY]  update README.md (clear example entries)")
            else:
                updated = "\n".join(new_lines) + ("\n" if has_trailing_newline else "")
                readme_path.write_text(updated)
                print("  [CLEAN] updated README.md (cleared example entries)")

    if not example_specs and not example_adrs and not readme_changed:
        print("  [OK]   Worked examples already clean")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create relative workspace root symlinks (AGENTS.md, .agents, and DESIGN.md when present) "
            "for SDD initialization and multi-repo workspace clones."
        )
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace existing files or symlinks pointing elsewhere (never deletes real directories).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned symlink actions without modifying the filesystem.",
    )
    parser.add_argument(
        "--clean-examples",
        action="store_true",
        help=(
            "Remove starter worked-example spec/ADR files (specs/example_*.md, adrs/*-example-*.md) "
            "and reset their README.md table entries."
        ),
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    docs_root = pathlib.Path(__file__).resolve().parents[1]
    ws_root = resolve_workspace_root(docs_root)
    if ws_root is None:
        return 1

    rel_docs = docs_root.name
    links = [
        ("AGENTS.md", f"{rel_docs}/AGENTS.md"),
        (".agents", f"{rel_docs}/.agents"),
    ]
    if (docs_root / "DESIGN.md").is_file():
        links.append(("DESIGN.md", f"{rel_docs}/DESIGN.md"))

    mode_label = " (dry run)" if args.dry_run else ""
    print(f"Bootstrapping SDD workspace links in '{ws_root}'{mode_label}:")

    warnings = 0
    ready_map: dict[str, bool] = {}
    for name, rel_target in links:
        ok, warned, ready = create_relative_symlink(
            ws_root,
            name,
            rel_target,
            force=args.force,
            dry_run=args.dry_run,
        )
        if not ok:
            return 1
        if warned:
            warnings += 1
        ready_map[name] = ready

    siblings = discover_sibling_dirs(ws_root, rel_docs)
    if siblings:
        print(f"Detected workspace directories: {', '.join(siblings)}")
    else:
        print("Detected workspace directories: (none yet)")

    if warnings:
        print(f"Completed with {warnings} warning(s). Review above before continuing.")

    if args.clean_examples:
        clean_worked_examples(docs_root, dry_run=args.dry_run)

    needs_init = (docs_root / ".agents" / "skills" / "sdd-init").is_dir()
    if needs_init:
        if ready_map.get(".agents", False):
            print(f'Next step: Start your AI coding agent in \'{ws_root}\' and prompt: "Run sdd-init"')
        else:
            print(
                f"Next step: Resolve the '.agents' conflict above and re-run, or start your AI coding agent "
                f'in \'{ws_root}\' and prompt: "Read and run docs/.agents/skills/sdd-init/SKILL.md"'
            )
    elif warnings == 0:
        print(f"Workspace symlinks ready in '{ws_root}'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
