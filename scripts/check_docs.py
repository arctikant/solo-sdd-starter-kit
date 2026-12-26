#!/usr/bin/env python3
"""Deterministic hygiene & link checker for an SDD knowledge base."""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

SOFT_SPEC_LINE_CAP = 300
VALID_STATUSES = {"active", "draft", "deprecated"}
DEFAULT_CODE_ROOTS = {"backend", "frontend"}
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
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ADR_FILE_RE = re.compile(r"^(\d{4})-.+\.md$")
ARCHIVE_NAME_RE = re.compile(r"^(\d{4}-\d{2})-\d{2}_.+\.md$")
DATED_STEM_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_.+$")
MONTH_DIR_RE = re.compile(r"^\d{4}-\d{2}$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
CODE_PATH_ANCHOR_RE = re.compile(r"(?:::.*|#.*|:\d+(?:[:-]\d+)*)$")


def strip_fenced_blocks(text: str) -> list[tuple[int, str]]:
    """Return (lineno, line) pairs outside fenced code blocks."""
    kept: list[tuple[int, str]] = []
    fence_char = ""
    fence_len = 0
    for lineno, line in enumerate(text.splitlines(), 1):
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
            kept.append((lineno, line))
    return kept


def strip_inline_code(line: str) -> str:
    """Remove CommonMark inline backtick code spans, keeping unclosed backticks intact."""
    if "`" not in line:
        return line
    runs: list[tuple[int, int]] = []
    pos = 0
    length = len(line)
    while pos < length:
        if line[pos] == "`":
            end = pos
            while end < length and line[end] == "`":
                end += 1
            runs.append((pos, end))
            pos = end
        else:
            pos += 1
    by_len: dict[int, list[int]] = {}
    for run_idx, (start, end) in enumerate(runs):
        by_len.setdefault(end - start, []).append(run_idx)
    cursor: dict[int, int] = {k: 0 for k in by_len}

    out: list[str] = []
    char_pos = 0
    run_idx = 0
    while run_idx < len(runs):
        start, end = runs[run_idx]
        out.append(line[char_pos:start])
        tick_len = end - start
        positions = by_len[tick_len]
        c_idx = cursor[tick_len]
        while c_idx < len(positions) and positions[c_idx] <= run_idx:
            c_idx += 1
        cursor[tick_len] = c_idx
        if c_idx < len(positions):
            close_run_idx = positions[c_idx]
            _, close_end = runs[close_run_idx]
            cursor[tick_len] = c_idx + 1
            char_pos = close_end
            run_idx = close_run_idx + 1
        else:
            out.append(line[start:end])
            char_pos = end
            run_idx += 1
    out.append(line[char_pos:])
    return "".join(out)


def normalize_code_path(raw: str) -> str:
    """Strip trailing punctuation and line/symbol anchors from a backticked code path."""
    cleaned = raw.rstrip(".,:;)")
    return CODE_PATH_ANCHOR_RE.sub("", cleaned)


def parse_frontmatter(text: str) -> tuple[dict[str, object] | None, str | None]:
    """Parse minimal 4-field YAML frontmatter without third-party dependencies."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening '---' YAML frontmatter"

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, "unclosed YAML frontmatter"

    data: dict[str, object] = {}
    current_list_key: str | None = None
    for raw in lines[1:end_idx]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw.startswith("  - ") or raw.startswith("- "):
            if current_list_key is None or not isinstance(data.get(current_list_key), list):
                return None, f"unexpected list item in frontmatter: {stripped}"
            item = stripped[2:].strip().strip('"').strip("'")
            cast_list = data[current_list_key]
            assert isinstance(cast_list, list)
            cast_list.append(item)
            continue

        current_list_key = None
        if ":" not in stripped:
            return None, f"invalid frontmatter line: {stripped}"
        key, val = stripped.split(":", 1)
        key = key.strip()
        val = val.strip()
        if not val:
            data[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            items = [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()] if inner else []
            data[key] = items
        else:
            data[key] = val.strip('"').strip("'")
    return data, None


def collect_active_markdown(docs_root: pathlib.Path) -> list[pathlib.Path]:
    """Collect active markdown files excluding archive/ and notes/."""
    files: list[pathlib.Path] = []
    for p in sorted(docs_root.glob("*.md")):
        files.append(p)
    for sub in ("specs", "adrs", "proposals", "plans", "designs"):
        sub_dir = docs_root / sub
        if sub_dir.exists():
            files.extend(sorted(sub_dir.rglob("*.md")))
    skills_dir = docs_root / ".agents" / "skills"
    if skills_dir.exists():
        files.extend(sorted(skills_dir.rglob("*.md")))
    return files


def collect_template_markdown(docs_root: pathlib.Path) -> list[pathlib.Path]:
    """Collect optional staged template markdown files under templates/."""
    templates_dir = docs_root / "templates"
    if not templates_dir.exists():
        return []
    return sorted(templates_dir.rglob("*.md"))


def discover_sibling_dirs(ws_root: pathlib.Path, exclude_name: str) -> set[str]:
    """Return non-hidden sibling directory names under ws_root."""
    if not ws_root.is_dir():
        return set()
    return {
        child.name
        for child in ws_root.iterdir()
        if child.is_dir()
        and not child.name.startswith(".")
        and child.name != exclude_name
        and child.name not in IGNORED_SIBLING_DIRS
    }


def resolve_workspace(
    docs_root: pathlib.Path,
    ws_root_arg: str | None,
    code_roots_arg: list[str] | None,
    skip_code_paths: bool,
) -> tuple[pathlib.Path | None, list[str]]:
    """Resolve optional workspace root and component prefixes for code-path validation."""
    if skip_code_paths:
        return None, []

    ws_root: pathlib.Path | None = None
    if ws_root_arg is not None:
        ws_root = pathlib.Path(ws_root_arg).resolve()
    elif docs_root.name == "docs":
        siblings = discover_sibling_dirs(docs_root.parent, docs_root.name)
        if siblings:
            ws_root = docs_root.parent

    if ws_root is None:
        return None, []

    if code_roots_arg:
        code_roots = sorted({root.strip("/") for root in code_roots_arg if root.strip("/")})
    else:
        siblings = discover_sibling_dirs(ws_root, docs_root.name)
        code_roots = sorted(siblings | DEFAULT_CODE_ROOTS)

    return ws_root, code_roots


def build_backtick_path_re(code_roots: list[str]) -> re.Pattern[str] | None:
    if not code_roots:
        return None
    joined = "|".join(re.escape(root) for root in code_roots)
    return re.compile(rf"`((?:{joined})/[^`\s]+)`")


def check_ignore_file(docs_root: pathlib.Path, errors: list[str]) -> None:
    ignore_path = docs_root / ".ignore"
    if not ignore_path.is_file():
        errors.append(".ignore is missing")
        return
    entries = {
        line.strip()
        for line in ignore_path.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    }
    for required in ("archive/", "notes/"):
        if required not in entries:
            errors.append(f".ignore must include '{required}'")


def check_links_and_uris(
    docs_root: pathlib.Path, active_files: list[pathlib.Path], errors: list[str]
) -> None:
    for md_path in active_files:
        rel = md_path.relative_to(docs_root)
        text = md_path.read_text()
        for lineno, line in enumerate(text.splitlines(), 1):
            if "file:///" in line:
                errors.append(f"{rel}:{lineno}: forbidden file:/// URI")

        for lineno, line in strip_fenced_blocks(text):
            for raw_target in LINK_RE.findall(strip_inline_code(line)):
                target = raw_target.strip().split()[0]
                if target.startswith(("http://", "https://", "mailto:", "#", "file:")):
                    continue
                target_file = target.split("#", 1)[0]
                if not target_file:
                    continue
                resolved = (md_path.parent / target_file).resolve()
                if not resolved.exists():
                    errors.append(f"{rel}:{lineno}: broken relative link '{raw_target}'")


def check_specs(
    ws_root: pathlib.Path | None,
    docs_root: pathlib.Path,
    backtick_path_re: re.Pattern[str] | None,
    errors: list[str],
    warnings: list[str],
) -> None:
    specs_dir = docs_root / "specs"
    if not specs_dir.exists():
        return

    adrs_dir = docs_root / "adrs"
    adr_ids = (
        {
            m.group(1)
            for p in adrs_dir.glob("*.md")
            if (m := ADR_FILE_RE.match(p.name)) is not None
        }
        if adrs_dir.exists()
        else set()
    )

    for spec in sorted(specs_dir.glob("*.md")):
        if spec.name == "template.md":
            continue

        is_worked_example = spec.name.startswith("example_")
        rel = spec.relative_to(docs_root)
        text = spec.read_text()
        line_count = len(text.splitlines())
        if line_count > SOFT_SPEC_LINE_CAP:
            warnings.append(
                f"{rel}: {line_count} lines exceeds {SOFT_SPEC_LINE_CAP}-line soft cap"
            )

        fm, parse_err = parse_frontmatter(text)
        if parse_err or fm is None:
            errors.append(f"{rel}: {parse_err}")
            continue

        domain = fm.get("domain")
        if not isinstance(domain, str) or not domain:
            errors.append(f"{rel}: frontmatter missing non-empty 'domain'")

        status = fm.get("status")
        if not isinstance(status, str) or status not in VALID_STATUSES:
            errors.append(f"{rel}: frontmatter 'status' must be one of {sorted(VALID_STATUSES)}")

        code_paths = fm.get("code_paths")
        if (
            not isinstance(code_paths, list)
            or not code_paths
            or not all(isinstance(cp, str) and cp for cp in code_paths)
        ):
            errors.append(f"{rel}: frontmatter missing non-empty 'code_paths' list")
        elif ws_root is not None and not is_worked_example:
            for cp in code_paths:
                assert isinstance(cp, str)
                if not (ws_root / cp).exists():
                    if status == "draft":
                        warnings.append(
                            f"{rel} (draft): frontmatter code_path does not exist yet: '{cp}'"
                        )
                    else:
                        errors.append(f"{rel}: frontmatter code_path does not exist: '{cp}'")

        spec_adrs = fm.get("adrs")
        if not isinstance(spec_adrs, list):
            errors.append(f"{rel}: frontmatter missing 'adrs' list")
        else:
            for adr_id in spec_adrs:
                if not isinstance(adr_id, str) or not re.fullmatch(r"\d{4}", adr_id) or adr_id not in adr_ids:
                    errors.append(f"{rel}: frontmatter references unknown ADR ID '{adr_id}'")

        if ws_root is not None and backtick_path_re is not None and status != "draft" and not is_worked_example:
            for lineno, line in strip_fenced_blocks(text):
                for match in backtick_path_re.finditer(line):
                    candidate = normalize_code_path(match.group(1))
                    if not candidate or any(ch in candidate for ch in "*<>{}$()") or "..." in candidate:
                        continue
                    if not (ws_root / candidate).exists():
                        errors.append(f"{rel}:{lineno}: backticked code path missing: '{candidate}'")


def check_readme_sync(docs_root: pathlib.Path, errors: list[str]) -> None:
    readme = docs_root / "README.md"
    if not readme.is_file():
        errors.append("README.md is missing")
        return

    text = readme.read_text()
    archive_root = (docs_root / "archive").resolve()
    resolved_targets: set[pathlib.Path] = set()
    for lineno, line in strip_fenced_blocks(text):
        for raw_target in LINK_RE.findall(strip_inline_code(line)):
            target = raw_target.strip().split()[0]
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "file:")):
                continue
            target_file = target.split("#", 1)[0]
            if not target_file:
                continue
            resolved = (docs_root / target_file).resolve()
            resolved_targets.add(resolved)
            if "archive/" in target_file or resolved.is_relative_to(archive_root):
                errors.append(f"README.md:{lineno}: must not link to archived plan '{target_file}'")

    specs_dir = docs_root / "specs"
    if specs_dir.exists():
        for spec in sorted(specs_dir.glob("*.md")):
            if spec.name == "template.md":
                continue
            if spec.resolve() not in resolved_targets:
                errors.append(f"README.md: missing Router Table link './specs/{spec.name}'")

    adrs_dir = docs_root / "adrs"
    if adrs_dir.exists():
        for adr in sorted(adrs_dir.glob("*.md")):
            if not ADR_FILE_RE.match(adr.name):
                continue
            if adr.resolve() not in resolved_targets:
                errors.append(f"README.md: missing ADR Table link './adrs/{adr.name}'")


def check_active_work_layout(docs_root: pathlib.Path, errors: list[str]) -> None:
    proposals_dir = docs_root / "proposals"
    if proposals_dir.exists():
        for md in sorted(proposals_dir.rglob("*.md")):
            rel = md.relative_to(proposals_dir)
            if md.parent != proposals_dir:
                errors.append(
                    f"proposals/{rel}: proposals must live directly under proposals/YYYY-MM-DD_<name>.md"
                )
                continue
            if not ARCHIVE_NAME_RE.match(md.name):
                errors.append(f"proposals/{rel}: filename must match YYYY-MM-DD_<name>.md")

    designs_dir = docs_root / "designs"
    if designs_dir.exists():
        for md in sorted(designs_dir.glob("*.md")):
            errors.append(
                f"designs/{md.name}: UI design bundles must live under designs/YYYY-MM-DD_<name>/"
            )
        for child in sorted(designs_dir.iterdir()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            if not DATED_STEM_RE.match(child.name):
                errors.append(f"designs/{child.name}: folder name must match YYYY-MM-DD_<name>")

    plans_dir = docs_root / "plans"
    if plans_dir.exists():
        for md in sorted(plans_dir.rglob("*.md")):
            rel = md.relative_to(plans_dir)
            if md.parent != plans_dir or md.name != "active_plan.md":
                errors.append(
                    f"plans/{rel}: only singleton plans/active_plan.md is allowed (archive completed plans to archive/YYYY-MM/)"
                )


def check_archive_layout(docs_root: pathlib.Path, errors: list[str]) -> None:
    archive_dir = docs_root / "archive"
    if not archive_dir.exists():
        return

    for direct_md in sorted(archive_dir.glob("*.md")):
        errors.append(f"archive/{direct_md.name}: archived plans must live under archive/YYYY-MM/")

    for child in sorted(archive_dir.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        if not MONTH_DIR_RE.match(child.name):
            errors.append(f"archive/{child.name}: unexpected folder name (expected YYYY-MM)")
            continue
        for md in sorted(child.rglob("*.md")):
            rel = md.relative_to(archive_dir)
            if md.parent != child:
                errors.append(f"archive/{rel}: nested too deeply (expected archive/YYYY-MM/<file>.md)")
                continue
            match = ARCHIVE_NAME_RE.match(md.name)
            if not match:
                errors.append(f"archive/{rel}: filename must match YYYY-MM-DD_<name>.md")
            elif match.group(1) != child.name:
                errors.append(
                    f"archive/{rel}: date prefix '{match.group(1)}' does not match folder '{child.name}'"
                )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministic hygiene & link checker for an SDD knowledge base."
    )
    parser.add_argument(
        "--ws-root",
        help="Explicit workspace root containing sibling component directories (or monorepo root).",
    )
    parser.add_argument(
        "--code-roots",
        nargs="+",
        help="Component directory prefixes to check in backticked code paths (e.g. backend frontend).",
    )
    parser.add_argument(
        "--skip-code-paths",
        action="store_true",
        help="Skip filesystem existence checks for frontmatter and backticked code paths.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    docs_root = pathlib.Path(__file__).resolve().parents[1]
    ws_root, code_roots = resolve_workspace(
        docs_root=docs_root,
        ws_root_arg=args.ws_root,
        code_roots_arg=args.code_roots,
        skip_code_paths=args.skip_code_paths,
    )
    backtick_path_re = build_backtick_path_re(code_roots)

    errors: list[str] = []
    warnings: list[str] = []

    active_files = collect_active_markdown(docs_root)
    template_files = collect_template_markdown(docs_root)
    check_ignore_file(docs_root, errors)
    check_links_and_uris(docs_root, active_files + template_files, errors)
    check_specs(ws_root, docs_root, backtick_path_re, errors, warnings)
    check_readme_sync(docs_root, errors)
    check_active_work_layout(docs_root, errors)
    check_archive_layout(docs_root, errors)

    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  [WARN] {w}")
    if errors:
        print("Errors:")
        for e in errors:
            print(f"  [ERR]  {e}")

    template_note = f" (+ {len(template_files)} template docs)" if template_files else ""
    summary = (
        f"Checked {len(active_files)} active docs{template_note} | "
        f"Warnings: {len(warnings)} | Errors: {len(errors)}"
    )
    if args.skip_code_paths:
        summary += " | Note: code-path filesystem check skipped (--skip-code-paths)"
    elif ws_root is None:
        summary += " | Note: code-path filesystem check skipped (standalone mode)"
    print(summary)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
