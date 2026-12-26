#!/usr/bin/env python3
"""Zero-dependency workspace symlink linker for an SDD knowledge base."""

from __future__ import annotations

import argparse
import os
import pathlib
import sys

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
