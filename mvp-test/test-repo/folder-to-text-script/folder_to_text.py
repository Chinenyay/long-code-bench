#!/usr/bin/env python3
"""Traverse code files in a directory and concatenate them into a single text file.

Usage:
    python3 folder_to_text.py                  # defaults: reads ../ComfyUI, writes ./comfyui_code.txt
    python3 folder_to_text.py <dir>            # custom source directory, default output
    python3 folder_to_text.py <dir> <output>   # custom source directory and output file
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# Extensions considered "code"
CODE_EXTENSIONS = {
    ".py", ".pyi",
    ".js", ".jsx", ".ts", ".tsx",
    ".json",
    ".yaml", ".yml",
    ".toml", ".ini",
    ".sh", ".bat",
    ".frag",  # shader files in ComfyUI
    ".mako",
    ".gitignore", ".gitattributes",
}

# Filenames to always skip (case-insensitive)
SKIP_FILENAMES = {
    "contributing.md",
    "license",
    "licence",
    "readme.md",
    "quantization.md",
    "codeowners",
    "code_of_conduct.md",
    "changelog.md",
}

# Directories to skip
SKIP_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "output",
    "input",
    "models",
}


def is_code_file(path: Path) -> bool:
    name_lower = path.name.lower()
    if name_lower in SKIP_FILENAMES:
        return False
    if path.suffix.lower() in CODE_EXTENSIONS:
        return True
    # Include extensionless files that look like config (e.g. Makefile, Dockerfile)
    if not path.suffix and name_lower in {"makefile", "dockerfile", "vagrantfile"}:
        return True
    return False


def should_skip_dir(dirname: str) -> bool:
    return dirname in SKIP_DIRS or dirname.startswith(".")


def collect_code_files(root: Path) -> list[Path]:
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        # Filter out skipped directories in-place so os.walk doesn't descend into them
        dirnames[:] = sorted(d for d in dirnames if not should_skip_dir(d))
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if is_code_file(fpath):
                files.append(fpath)
    return files


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "ComfyUI"
    output_file = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "comfyui_code.txt"

    root = root.resolve()
    if not root.is_dir():
        print(f"Error: {root} is not a directory", file=sys.stderr)
        sys.exit(1)

    files = collect_code_files(root)
    print(f"Found {len(files)} code files in {root}")

    with open(output_file, "w", encoding="utf-8") as out:
        for i, fpath in enumerate(files, 1):
            rel = fpath.relative_to(root)
            header = f"{'=' * 80}\n# File: {rel}\n{'=' * 80}\n"
            out.write(header)
            try:
                content = fpath.read_text(encoding="utf-8", errors="replace")
                out.write(content)
            except Exception as e:
                out.write(f"[Error reading file: {e}]\n")
            out.write("\n\n")

    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"Wrote {len(files)} files to {output_file} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
